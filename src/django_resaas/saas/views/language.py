# =========================
# Python standard library
# =========================
from django_resaas.saas.core.base.access import ActionPermissionMixin, ExplicitAccessMixin


# =========================
# Django REST Framework
# =========================
import csv
import io
import json

from django.db import transaction
from rest_framework import filters
from rest_framework import status
from rest_framework import viewsets
from django_resaas.saas.core.decorators.action import resaas_action
from rest_framework.response import Response


# =========================
# Local application
# =========================
from django_resaas.saas.models.language import Language
from django_resaas.saas.core.utils.translate import build_translations, get_translations, invalidate_translations
from django_resaas.saas.models.translation import Translation
from django_resaas.saas.serializers.language import LanguageSerializer

from django_resaas.views import BaseAPIView

class LanguageAPIView(ActionPermissionMixin, ExplicitAccessMixin, viewsets.ModelViewSet):
    # PUBLIC (explicit, READ only): needed by the login screen before there is a session
    public_actions = ('list', 'retrieve', 'translations', 'keys')

    # Languages are global: every write needs the permission in the signed
    # context (ActionPermissionMixin, fail closed) - deleting one cascades to
    # its Translation rows for every tenant.
    action_permissions = {
        "create": "add_language",
        "update": "change_language",
        "partial_update": "change_language",
        "destroy": "delete_language",
        # importing a file writes Translation rows of the language
        "import_translations": "change_translation",
    }

    search_fields = ["id", "name"]
    filter_backends = (filters.SearchFilter,)
    serializer_class = LanguageSerializer
    queryset = Language.objects.all()
    lookup_field = "id"
    pagination_class = None

    def get_queryset(self):
        return self.queryset.order_by("name")

    def retrieve(self, request, *args, **kwargs):
        language = self.get_object()
        serializer = self.get_serializer(language)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(
            instance,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        response = serializer.data
        response["alert_success"] = (
            f"%-{response['name']}-% updated successfully"
        )

        return Response(response, status=status.HTTP_200_OK)

    def create(self, request, *args, **kwargs):
        data = request.data.copy()
        data["admin"] = request.user.id

        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        response = serializer.data
        response["alert_success"] = (
            f"%-{response['name']}-% created successfully"
        )

        return Response(response, status=status.HTTP_201_CREATED)

    @resaas_action(detail=True, methods=["GET"])
    def translations(self, request, *args, **kwargs):
        # the same dictionary Translate.tdc uses (one builder, one cache)
        language = self.get_object()
        traducoes, _ = get_translations(language.id, language.code)

        return Response(traducoes, status=status.HTTP_200_OK)

    @resaas_action(detail=True, methods=["GET"], permission="view_language")
    def keys(self, request, *args, **kwargs):
        """Every key of the language: its effective text, and where it comes from
        ("database" = a Translation row, "module" = the app's lang module)."""
        language = self.get_object()
        effective = build_translations(language.id, language.code)
        from_modules = build_translations(None, language.code)
        rows = {
            row["chave"]: row
            for row in Translation.objects.filter(language=language).values("id", "chave", "translation")
        }
        keys = []
        for key in sorted(effective, key=str.casefold):
            row = rows.get(key)
            keys.append({
                "key": key,
                "translation": effective[key],
                "source": "database" if row else "module",
                "translation_id": str(row["id"]) if row else None,
                "in_module": key in from_modules,
            })
        return Response({"language": language.code, "keys": keys}, status=status.HTTP_200_OK)

    @resaas_action(detail=True, methods=["POST"], permission="change_translation")
    def import_translations(self, request, *args, **kwargs):
        """Upload a JSON object {key: text} or a CSV with the header key,translation.
        Existing rows of the language are updated, new keys are created."""
        language = self.get_object()
        upload = request.FILES.get("file")
        if upload is None:
            return Response({"error": {"message": "send the file in the 'file' field"}}, status=status.HTTP_400_BAD_REQUEST)
        if upload.size > IMPORT_MAX_BYTES:
            return Response({"error": {"message": "the file is larger than 2 MB"}}, status=status.HTTP_400_BAD_REQUEST)

        try:
            text = upload.read().decode("utf-8-sig")
        except UnicodeDecodeError:
            return Response({"error": {"message": "the file must be UTF-8"}}, status=status.HTTP_400_BAD_REQUEST)

        try:
            pairs = parse_translation_file(text, upload.name)
        except ValueError as exc:
            return Response({"error": {"message": str(exc)}}, status=status.HTTP_400_BAD_REQUEST)

        created = updated = skipped = 0
        with transaction.atomic():
            for key, value in pairs:
                if not key:
                    skipped += 1
                    continue
                _, was_created = Translation.objects.update_or_create(
                    language=language, chave=key, defaults={"translation": value},
                )
                if was_created:
                    created += 1
                else:
                    updated += 1
        invalidate_translations(language.code)
        return Response(
            {"created": created, "updated": updated, "skipped": skipped},
            status=status.HTTP_200_OK,
        )


IMPORT_MAX_BYTES = 2 * 1024 * 1024


def parse_translation_file(text, filename):
    """(key, translation) pairs from a JSON object or a CSV with key,translation."""
    if filename.lower().endswith(".json") or text.lstrip().startswith("{"):
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSON: {exc.msg}")
        if not isinstance(data, dict):
            raise ValueError("the JSON must be an object {key: text}")
        return [(str(k).strip(), "" if v is None else str(v)) for k, v in data.items()]
    reader = csv.reader(io.StringIO(text))
    header = next(reader, None)
    if not header or [h.strip().lower() for h in header[:2]] != ["key", "translation"]:
        raise ValueError("the CSV header must be: key,translation")
    return [(row[0].strip(), row[1] if len(row) > 1 else "") for row in reader if row]
