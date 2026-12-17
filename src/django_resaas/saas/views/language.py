# =========================
# Python standard library
# =========================
from django_resaas.saas.core.base.access import ActionPermissionMixin, ExplicitAccessMixin


# =========================
# Django REST Framework
# =========================
from rest_framework import filters
from rest_framework import status
from rest_framework import viewsets
from django_resaas.saas.core.decorators.action import resaas_action
from rest_framework.response import Response


# =========================
# Local application
# =========================
from django_resaas.saas.models.language import Language
from django_resaas.saas.core.utils.translate import get_translations
from django_resaas.saas.serializers.language import LanguageSerializer

from django_resaas.saas.core.base.views import BaseAPIView

class LanguageAPIView(ActionPermissionMixin, ExplicitAccessMixin, viewsets.ModelViewSet):
    # PUBLIC (explicit, READ only): needed by the login screen before there is a session
    public_actions = ('list', 'retrieve', 'translations')

    # Languages are global: every write needs the permission in the signed
    # context (ActionPermissionMixin, fail closed) - deleting one cascades to
    # its Translation rows for every tenant.
    action_permissions = {
        "create": "add_language",
        "update": "change_language",
        "partial_update": "change_language",
        "destroy": "delete_language",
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
