import logging
import warnings
from django.utils import timezone
from django.shortcuts import get_object_or_404

from django.db.models import Q, ForeignKey, OneToOneField

logger = logging.getLogger(__name__)
from django.db.models import CharField, TextField, EmailField
from django.contrib.postgres.fields import ArrayField, HStoreField, RangeField
from django.core.exceptions import FieldDoesNotExist

from rest_framework.viewsets import ModelViewSet
from rest_framework.exceptions import PermissionDenied
from rest_framework.filters import SearchFilter, OrderingFilter
from django_resaas.saas.core.decorators.action import resaas_action
from rest_framework.response import Response
from rest_framework import status

from django_resaas.saas.core.base.permissions import isPermited
from django_resaas.saas.core.base.field_access import (
    is_path_readable,
    unreadable_fields,
)
from django_resaas.saas.core.base.response_mixin import ResaasResponseMixin
from django_resaas.saas.core.utils.translate import Translate
from django_resaas.saas.core.utils.status_tone import status_tone
from django.utils.html import format_html
from django_resaas.saas.core.utils import ok, fail  # noqa
from django_resaas.saas.core.entitlements.service import has_module
from django_resaas.saas.core.base.registry import VIEW_REGISTRY
from django_resaas.organizations.models.entity_app import EntityApp
from django_resaas.organizations.models.entity import Entity

from .mixins.view.select import SelectMixin
from django_resaas.saas.core.utils import build_select_data
from django_resaas.saas.core.utils.pagination import ResaasPagination
from django_resaas.db import models
from django.db import transaction
from django_resaas.saas.core.events.lifecycle import emit_lifecycle

from django.template.loader import select_template

from django_filters.rest_framework import (
    DjangoFilterBackend,
    FilterSet,
)

from django_resaas.saas.core.utils import (
    make_barcode_b64,
    png_bytes_to_b64,
    PDF
)

from django_resaas.saas.core.tenant.context import (
    ResaasContextService
)

# ============================================================
# VERIFICAR SE UM CAMPO DE PESQUISA É VÁLIDO
# ============================================================

def is_valid_search_field(Model, field_path):

    parts = field_path.split("__")

    current_model = Model

    for index, part in enumerate(parts):

        try:
            field = current_model._meta.get_field(part)

        except FieldDoesNotExist:
            return False

        # último campo
        if index == len(parts) - 1:

            return isinstance(
                field,
                (
                    CharField,
                    TextField,
                    EmailField,
                )
            )

        # ainda existem campos depois deste
        # portanto este precisa ser uma relação
        if not field.is_relation:
            return False

        current_model = field.related_model

        if current_model is None:
            return False

    return False


# ============================================================
# GERAR QUERY DE PESQUISA
# ============================================================

def build_search_query(Model, search, request=None):

    q = Q()

    if not search:
        return q


    # --------------------------------------------------------
    # CONFIGURAÇÃO _resaas DO MODEL
    # --------------------------------------------------------

    resaas = getattr(
        Model,
        "RESAAS",
        None
    )

    search_fields = getattr(
        resaas,
        "search_fields",
        None
    )


    # --------------------------------------------------------
    # SE O MODEL DEFINIU search_fields
    # --------------------------------------------------------

    if search_fields:

        for field in search_fields:

            if not is_valid_search_field(
                Model,
                field
            ):
                continue

            # a field the caller may not read is not searchable either
            # (a match would reveal its value)
            if not is_path_readable(request, Model, field):
                continue

            q |= Q(
                **{
                    f"{field}__icontains": search
                }
            )

        return q


    # --------------------------------------------------------
    # FALLBACK AUTOMÁTICO
    # --------------------------------------------------------

    hidden = unreadable_fields(request, Model)

    for field in Model._meta.get_fields():

        if field.name in hidden:
            continue

        # campos texto do próprio model
        if isinstance(
            field,
            (
                CharField,
                TextField,
                EmailField,
            )
        ):

            q |= Q(
                **{
                    f"{field.name}__icontains": search
                }
            )

    return q

# -----------------------------------
# 🧩 VIEW REGISTRY
# -----------------------------------

def _app_catalogue_name(app_label):
    """The App-catalogue name (AppConfig.name, i.e. the MY_APPS entry such as
    "django_resaas.saas") for a given app_label. The two differ only for the
    framework's own apps packaged inside django_resaas (saas -> label
    "django_resaas", notifications -> label "notifications"); for every other
    module name == label, so this is a no-op there. Falls back to the label
    unchanged when no AppConfig matches it."""
    from django.apps import apps as django_apps

    for cfg in django_apps.get_app_configs():
        if cfg.label == app_label:
            return cfg.name
    return app_label


def register_view(name=None, module=None):
    def decorator(cls):
        key = name or cls.__name__.lower().replace('apiview', '') + 's'
        module_name = module or cls.__module__.split(".")[0]
        # 🔥 registra no registry
        VIEW_REGISTRY.setdefault(module_name, {})[key] = cls
        # 🔥 AUTOMÁTICO: define module_name na class
        cls.module_name = module_name
        return cls
    return decorator


# register_view is the canonical name. registerView (camelCase) was the
# original one: it stays as a supported alias because applications decorate
# their views with it, so existing @registerView(...) call sites keep working.
registerView = register_view




class DynamicFilterBackend(DjangoFilterBackend):

    def get_filterset_class(self, view, queryset=None):

        if queryset is None:
            return None

        Model = queryset.model

        # ?field=value on a field the caller may not read would reveal it
        hidden = unreadable_fields(getattr(view, "request", None), Model)

        filter_fields = [
            field.name
            for field in Model._meta.fields
            if field.name not in hidden
            and not isinstance(
                field,
                (
                    models.FileField,
                    models.ImageField,
                    # django-filter's auto-generation has no default
                    # lookup for JSONField (it raises, not just skips -
                    # see FilterSet.Meta.unknown_field_behavior) - same
                    # reasoning as File/Image above: this isn't a field
                    # you'd ever want a plain `?field=value` exact-match
                    # query-string filter on anyway.
                    models.JSONField,
                    # binary content: django-filter has no exact-match lookup
                    # for BinaryField either (raises on FilterSet creation).
                    models.BinaryField,
                    # PostgreSQL array / key-value / range fields: no exact-match
                    # lookup in django-filter either (same reasoning as above).
                    ArrayField,
                    HStoreField,
                    RangeField,
                )
            )
        ]

        Meta = type(
            "Meta",
            (),
            {
                "model": Model,
                "fields": filter_fields,
            }
        )

        AutoFilterSet = type(
            f"{Model.__name__}AutoFilterSet",
            (FilterSet,),
            {
                "Meta": Meta
            }
        )

        return AutoFilterSet

class FieldAccessOrderingFilter(OrderingFilter):
    """OrderingFilter that never orders by a field the caller may not read
    (the row order would reveal it) - see core/base/field_access.py."""

    def get_valid_fields(self, queryset, view, context={}):
        valid_fields = super().get_valid_fields(queryset, view, context)
        request = context.get("request") or getattr(view, "request", None)

        return [
            item for item in valid_fields
            if is_path_readable(request, queryset.model, item[0])
        ]


# -----------------------------------
# 🚀 BASE API VIEW
# -----------------------------------

class BaseAPIView(ResaasResponseMixin, SelectMixin, ModelViewSet):
    """
    ViewSet base multi-tenant com controlo automático de permissões.
    """

    pagination_class = ResaasPagination

    filter_backends = [
        DynamicFilterBackend,
        FieldAccessOrderingFilter
    ]

    ordering_fields = "__all__"

    # method : permission
    permission_action_map = {
        'list': 'list',
        'retrieve': 'view',
        'create': 'add',
        'update': 'change',
        'partial_update': 'change',
        'destroy': 'delete',
        'restore': 'restore',
        'hard_delete': 'hard_delete',

        'pdf': 'pdf',
        'pdf_list': 'pdf_list',
    }

    # -----------------------------------
    # 🌐 CROSS-TENANT SCOPE (opt-in por acção)
    # -----------------------------------
    #
    # Por omissão o scope é sempre a Entity + Branch actuais (ver
    # get_queryset). Uma view pode declarar explicitamente que
    # determinadas acções têm permissão para atravessar Branch ou
    # Entity - por exemplo, pesquisa/consulta de um Patient
    # longitudinal. Isto é apenas SCOPE (de onde os dados podem vir);
    # a PERMISSION continua a ser resolvida normalmente em initial() e
    # tem de passar também. Uma acção cross-entity abrange
    # implicitamente todos os Branches dessa Entity.
    cross_branch_actions = []
    cross_entity_actions = []

    def is_cross_branch_action(self):
        action = getattr(self, "action", None)
        return (
            action in self.cross_branch_actions
            or action in self.cross_entity_actions
        )

    def is_cross_entity_action(self):
        action = getattr(self, "action", None)
        return action in self.cross_entity_actions

    # -----------------------------------
    # 🔍 SEARCH
    # -----------------------------------

    def apply_dynamic_search(self, qs):

        search = (
            self.request
            .query_params
            .get("search", "")
            .strip()
        )

        if not search:
            return qs

        Model = qs.model

        q = build_search_query(
            Model,
            search,
            request=self.request
        )

        # Se nenhum campo pesquisável foi encontrado,
        # não devolver todos os registos.
        if not q.children:
            return qs.none()

        return qs.filter(q).distinct()


    # -----------------------------------
    # 🧠 MODEL
    # -----------------------------------

    def get_model(self):
        return self.queryset.model

    def get_method_permission(self):
        custom_map = getattr(self, 'method_permission', {})
        return {**self.permission_action_map, **custom_map}

    # ============================================================
    # 🔐 RESOLVE ACTION PERMISSION
    # ============================================================

    def allows_own_object(self, request):
        """Hook: a view may let the caller act on the record that is their own
        (e.g. their Person) without the module permission. False by default:
        there is no implicit self-access anywhere else."""
        return False

    def get_action_permission(self):

        action_name = getattr(
            self,
            "action",
            None
        )

        if not action_name:
            return None


        # ========================================================
        # RESAAS CUSTOM ACTION
        # ========================================================

        method = getattr(
            self,
            action_name,
            None
        )

        metadata = getattr(
            method,
            "_resaas_action",
            None
        )

        if metadata:

            # O nome da função é o prefixo da permission
            #
            # discharge()
            #     ↓
            # discharge_paciente

            return metadata.get(
                "action",
                action_name
            )


        # ========================================================
        # DEFAULT / LEGACY ACTION
        # ========================================================

        return self.get_method_permission().get(
            action_name
        )

    # -----------------------------------
    # 🔐 PERMISSIONS (COM CACHE)
    # -----------------------------------

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)

        if getattr(request, "tenant_context_error", None):
            # keep the original exception: it carries the stable code (e.g. resaas_context_expired)
            error = request.tenant_context_error
            raise error if isinstance(error, PermissionDenied) else PermissionDenied(str(error))

        if not getattr(request, "tenant_context", None):
            # Superusers (native Django superuser) pass without a ReSaaS context.
            # Anonymous and non-superuser requests keep the 403.
            if request.user.is_authenticated and request.user.is_superuser:
                return
            raise PermissionDenied("RESAAS context is required.")

        ResaasContextService.validate_for_user(request.user, request.tenant_context)

        # -----------------------------------
        # 🔐 CHECK MODULE
        # -----------------------------------
        module = getattr(self, "module_name", None)

        

        if not request.entity_id:
            return fail( request,  f"{request.user}, you are not associated with any entity.",  status=403  )

        if module:
            # `module` is the app_label (the VIEW_REGISTRY key / URL mount, e.g.
            # "django_resaas"). The App catalogue and EntityApp rows store the
            # AppConfig.name (the MY_APPS entry, e.g. "django_resaas.saas"),
            # which differs from the label for the framework's own apps packaged
            # inside django_resaas (saas, notifications). Match either form so
            # the lookup works whether a module was catalogued by its name
            # (production, the canonical form) or by its label; for business
            # modules name == label and the two collapse to one.
            app_name = _app_catalogue_name(module)
            ativo = EntityApp.objects.filter(
                entity__id=request.entity_id,
                app__name__in={app_name, module},
                state="Active"
            ).exists()

            if not ativo:
                return fail(request, f"Module <b>'{app_name}'</b> is not active.", status=403)

            # entitlements: an active module may still be outside what this
            # installation/tenant is entitled to (AND, never OR)
            if not has_module(request, module):
                return fail(request, f"Module <b>'{module}'</b> is not available.", status=403, code="module_not_available")
        else:
            return fail(request, f"Module <b>'{module}'</b> is not defined.", status=403)

        # ========================================================
        # ACTION / MODEL
        # ========================================================

        action = self.action

        model = self.get_model()


        # ========================================================
        # RESOLVE PERMISSION
        # ========================================================

        perm_prefix = self.get_action_permission()

        if not perm_prefix:
            return fail(
                request,
                "Permission is not defined for this action.",
                status=status.HTTP_403_FORBIDDEN
            )


        # ========================================================
        # CODENAME
        # ========================================================

        codename = (
            f"{perm_prefix}_"
            f"{model._meta.model_name}"
        )

        # @resaas_action(permission="...") names the exact codename to
        # reuse (it is what ActionSyncService / the schema publish for the
        # action) - enforce that one, so declaration and enforcement never
        # differ.
        explicit = (getattr(getattr(self, action or "", None), "_resaas_action", None) or {}).get("permission")
        if explicit:
            codename = explicit

        # 🔥 cache de permissões
        if not hasattr(request, "_perm_cache"):
            request._perm_cache = {}

        if codename not in request._perm_cache:
            request._perm_cache[codename] = isPermited(
                request=request,
                role=codename
            )

        if not request._perm_cache[codename] and not self.allows_own_object(request):
            # a missing permission is 403 Forbidden (the caller is known),
            # never a generic 400 Bad Request
            fail(request, "Unauthorized", status=status.HTTP_403_FORBIDDEN)
            

    # -----------------------------------
    # 📊 QUERYSET (SAFE MULTI-TENANT)
    # -----------------------------------

    def get_queryset(self):

        qs = super().get_queryset()

        Model = qs.model


        # ========================================================
        # TENANT
        # ========================================================

        if hasattr(Model, "entity_id") and not self.is_cross_entity_action():
            qs = qs.filter(
                entity_id=self.request.entity_id
            )

        if hasattr(Model, "branch_id") and not self.is_cross_branch_action():
            qs = qs.filter(
                branch_id=self.request.branch_id
            )


        # ========================================================
        # OBJECTS
        # ========================================================

        objects_filter = (
            self.request
            .query_params
            .get("objects", "")
            .strip()
        )


        # TODOS
        if (
            objects_filter == "all"
            and hasattr(Model, "all_objects")
        ):

            qs = Model.all_objects.all()


        # APAGADOS
        elif (
            objects_filter == "deleted"
            and hasattr(Model, "deleted_objects")
        ):

            qs = Model.deleted_objects.all()


        # ========================================================
        # REAPLICAR TENANT
        # ========================================================

        if hasattr(Model, "entity_id") and not self.is_cross_entity_action():
            qs = qs.filter(
                entity_id=self.request.entity_id
            )

        if hasattr(Model, "branch_id") and not self.is_cross_branch_action():
            qs = qs.filter(
                branch_id=self.request.branch_id
            )


        # ========================================================
        # SEARCH
        # ========================================================

        qs = self.apply_dynamic_search(qs)


        return qs

    # -----------------------------------
    # ✍️ CREATE / UPDATE
    # -----------------------------------

    def perform_create(self, serializer):
        data = {
            "created_by": self.request.user,
            "updated_by": self.request.user
        }

        if hasattr(serializer.Meta.model, "entity_id"):
            data["entity_id"] = self.request.entity_id

        if hasattr(serializer.Meta.model, "branch_id"):
            data["branch_id"] = self.request.branch_id

        # Created through the API means Active unless the client chose a state.
        # Done here, not as the model default (TimeModel.state stays 'Inactive'),
        # so shell/admin/import-created rows keep their existing behaviour.
        if hasattr(serializer.Meta.model, "state") and "state" not in serializer.validated_data:
            data["state"] = "Active"

        # the write and its lifecycle event (models with RESAAS.lifecycle_events,
        # core/events/lifecycle.py) in one transaction
        with transaction.atomic():
            instance = serializer.save(**data)
            emit_lifecycle(self.request, instance, "created")

    def perform_update(self, serializer):
        fields = sorted(serializer.validated_data.keys())
        with transaction.atomic():
            instance = serializer.save(updated_by=self.request.user)
            emit_lifecycle(self.request, instance, "updated", {"fields": fields})

    # -----------------------------------
    # 🗑 DELETE (SOFT)
    # -----------------------------------

    def perform_destroy(self, instance):
        with transaction.atomic():
            if hasattr(instance, "deleted_at"):
                instance.deleted_at = timezone.now()
            instance.delete(user=self.request.user)
            emit_lifecycle(self.request, instance, "deleted")

    # -----------------------------------
    # ♻️ RESTORE
    # -----------------------------------

    @resaas_action(
        detail=True,
        methods=["post"],
        url_path="restore"
    )
    def restore(
        self,
        request,
        pk=None
    ):

        Model = self.get_model()

        queryset = Model.all_objects.all()

        if hasattr(Model, "entity_id"):
            queryset = queryset.filter(entity_id=request.entity_id)

        if hasattr(Model, "branch_id"):
            queryset = queryset.filter(branch_id=request.branch_id)

        instance = get_object_or_404(
            queryset,
            pk=pk
        )

        with transaction.atomic():
            instance.restore(
                user=request.user
            )
            emit_lifecycle(request, instance, "restored")

        return ok(
            request,
            "Restored successfully"
        )

    # -----------------------------------
    # 💀 HARD DELETE
    # -----------------------------------

    @resaas_action(
        detail=True,
        methods=["delete"],
        url_path="hard_delete"
    )
    def hard_delete(
        self,
        request,
        pk=None
    ):

        Model = self.get_model()

        queryset = Model.all_objects.all()

        if hasattr(Model, "entity_id"):
            queryset = queryset.filter(entity_id=request.entity_id)

        if hasattr(Model, "branch_id"):
            queryset = queryset.filter(branch_id=request.branch_id)

        instance = get_object_or_404(
            queryset,
            pk=pk
        )

        with transaction.atomic():
            pk = instance.pk
            instance.hard_delete()
            # Django clears pk on delete: put it back so the event still says
            # which record it was (load_instance() then finds nothing - gone)
            instance.pk = pk
            emit_lifecycle(request, instance, "hard_deleted")

        return ok(
            request,
            "Permanently deleted successfully"
        )

    
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        # 🔥 SELECT MODE (NÃO ALTERA NADA DO RESTO)
        if self.is_select_mode():
            return self.get_select_response(queryset)

        # 🔥 comportamento normal (inalterado)
        return super().list(request, *args, **kwargs)




    # -----------------------------------
    # 📄 PDF
    # -----------------------------------


    def get_pdf_template(self):

        model = self.get_model()._meta.model_name
        module = self.module_name

        templates = []

        # Template explicitamente configurado
        if getattr(self, "pdf_template", None):
            templates.append(self.pdf_template)

        # Template automático do módulo
        templates.append(
            f"{module}/{model}.html"
        )

        # Default django_resaas
        templates.append(
            "django_resaas/pdf/details.html"
        )

        return select_template(
            templates
        ).template.name


    def get_pdf_list_template(self):

        model = self.get_model()._meta.model_name
        module = self.module_name

        templates = []

        # pdflist_template: the attribute's name before 0.0.625 (deprecated)
        explicit = getattr(self, "pdf_list_template", None) or getattr(self, "pdflist_template", None)
        if explicit:
            templates.append(
                explicit
            )

        templates.append(
            f"{module}/{model}_list.html"
        )

        templates.append(
            "django_resaas/pdf/list.html"
        )

        return select_template(
            templates
        ).template.name


        
    # -----------------------------------
    # 📄 PDF HELPERS
    # -----------------------------------

    def get_request_entity(self, request):

        entity_id = getattr(
            request,
            "entity_id",
            None
        )

        if not entity_id:
            return None

        try:

            return Entity.objects.get(
                id=entity_id
            )

        except Entity.DoesNotExist:
            return None

    def get_logo_b64(self, entity):

        if not entity:
            return None

        try:

            if (
                entity.logo
                and entity.logo.path
            ):

                with open(
                    entity.logo.path,
                    "rb"
                ) as f:

                    return png_bytes_to_b64(
                        f.read()
                    )

        except (OSError, ValueError):
            logger.warning("Could not read the logo of entity %s", entity.pk, exc_info=True)

        return None



    # Fields never printed on a generic detail PDF: audit/plumbing
    # columns, the pk, tenant scoping (the header/footer already show the
    # entity) and anything that looks like a secret.
    PDF_IGNORE_FIELDS = {
        "id", "created_at", "updated_at", "created_by", "updated_by",
        "deleted_at", "entity", "branch", "state",
    }
    PDF_SECRET_HINTS = ("password", "token", "secret", "otp")

    def get_pdf_fields(self, request, instance):
        """[{"label", "value"}, ...] for details.html - every value is a
        plain string (never a model/object/dict), so the template can
        print any model without knowing its fields."""

        tdc = lambda text: Translate.tdc(request, text)  # noqa: E731
        Model = instance.__class__
        dash = "-"

        def render(field):
            value = getattr(instance, field.name, None)

            if value is None or value == "":
                return dash

            if field.choices:
                display = getattr(instance, f"get_{field.name}_display", None)
                return tdc(str(display())) if display else str(value)

            if isinstance(field, models.BooleanField):
                return tdc("Yes") if value else tdc("No")

            if isinstance(field, models.FileField):
                return str(value.name).rsplit("/", 1)[-1] or dash

            if isinstance(field, models.DateTimeField) and hasattr(value, "strftime"):
                if timezone.is_aware(value):
                    value = timezone.localtime(value)
                return value.strftime("%d/%m/%Y %H:%M")

            if isinstance(field, models.DateField) and hasattr(value, "strftime"):
                return value.strftime("%d/%m/%Y")

            return str(value)

        fields = []
        hidden = unreadable_fields(request, Model)

        for field in Model._meta.fields:
            name = field.name

            if name in self.PDF_IGNORE_FIELDS or name in hidden:
                continue

            if any(hint in name.lower() for hint in self.PDF_SECRET_HINTS):
                continue

            try:
                value = render(field)
            except Exception:
                value = dash

            fields.append({
                "label": tdc(str(field.verbose_name).title()),
                "value": value,
            })

        for field in Model._meta.many_to_many:
            if field.name in hidden:
                continue

            try:
                names = ", ".join(str(o) for o in getattr(instance, field.name).all())
            except Exception:
                names = ""

            fields.append({
                "label": tdc(str(field.verbose_name).title()),
                "value": names or dash,
            })

        return fields

    # -----------------------------------
    # 📄 PDF CONTEXT
    # -----------------------------------
    def get_pdf_context(
        self,
        request,
        instance
    ):

        entity = self.get_request_entity(
            request
        )

        now = timezone.now()

        return {
            "object": instance,

            "entity": entity,

            "logo_b64": self.get_logo_b64(
                entity
            ),

            # the QR code: the record's verification link (core/utils PDF())
            "verify_object": instance,

            "barcode_b64": make_barcode_b64(
                str(instance.pk)
            ),

            "data_emissao": now.date(),

            # =====================================
            # PDF METADATA
            # =====================================

            "pdf_title": str(instance),

            "title": str(self.get_model()._meta.verbose_name).title(),

            "section_title": str(instance),

            "pdf_fields": self.get_pdf_fields(request, instance),

            "pdf_author": (
                entity.name
                if entity
                else "RESAAS"
            ),

            "pdf_subject": (
                f"Documento de {self.get_model()._meta.verbose_name}"
            ),

            "pdf_keywords": (
                f"{self.module_name}, "
                f"{self.get_model()._meta.model_name}, "
                f"RESAAS"
            ),

            "pdf_created": now.isoformat(),

            "pdf_modified": now.isoformat(),

            "pdf_generator": "RESAAS / WeasyPrint",
        }


    def get_pdf_list_context(
        self,
        request,
        queryset
    ):

        entity = self.get_request_entity(
            request
        )

        Model = self.get_model()

        now = timezone.now()

        ignore_fields = {
            "created_at",
            "updated_at",
            "created_by",
            "updated_by",
            "deleted_at",
        }

        hidden = unreadable_fields(request, Model)

        fields = [
            field
            for field in Model._meta.fields
            if field.name not in ignore_fields
            and field.name not in hidden
        ]

        pdf_fields = [
            {
                "name": field.name,
                "label": str(
                    field.verbose_name
                ).title(),
            }
            for field in fields
        ]

        pdf_rows = []

        for instance in queryset:

            row = []

            for field in fields:

                value = getattr(
                    instance,
                    field.name,
                    None
                )

                if field.is_relation:

                    value = (
                        str(value)
                        if value
                        else "-"
                    )

                elif field.name == "state" and value not in (None, ""):

                    # the same colours as the frontend (utils/status.js)
                    display_method = getattr(instance, "get_state_display", None)
                    label = str(display_method()) if display_method else str(value)
                    value = format_html(
                        '<span class="state state-{}">{}</span>',
                        status_tone(value, label),
                        Translate.tdc(request, label),
                    )

                elif field.choices:

                    display_method = getattr(
                        instance,
                        f"get_{field.name}_display",
                        None
                    )

                    if display_method:
                        value = display_method()

                elif value is None:
                    value = "-"

                row.append(value)

            pdf_rows.append(row)

        entity_id = (
            entity.pk
            if entity
            else "report"
        )

        model_label = str(
            Model._meta.verbose_name_plural
        ).title()

        return {
            "objects": queryset,

            "pdf_fields": pdf_fields,
            "pdf_rows": pdf_rows,

            "entity": entity,

            "logo_b64": self.get_logo_b64(
                entity
            ),

            # the QR code: the list's verification link (core/utils PDF()) -
            # who issued it and when

            "barcode_b64": make_barcode_b64(
                str(entity_id)
            ),

            "data_emissao": now.date(),

            # =====================================
            # PDF METADATA
            # =====================================

            "pdf_title": (
                f"Lista de {model_label}"
            ),

            "pdf_author": (
                entity.name
                if entity
                else "RESAAS"
            ),

            "pdf_subject": (
                f"Listagem de {model_label}"
            ),

            "pdf_keywords": (
                f"{self.module_name}, "
                f"{Model._meta.model_name}, "
                f"listagem, RESAAS"
            ),

            "pdf_created": now.isoformat(),

            "pdf_modified": now.isoformat(),

            "pdf_generator": "RESAAS / WeasyPrint",
        }
    @resaas_action(
        detail=True,
        methods=["get"],
        url_path="pdf"
    )
    def pdf(self, request, pk=None, *args, **kwargs):

        instance = self.get_object()

        template = self.get_pdf_template()

        context = self.get_pdf_context(
            request=request,
            instance=instance
        )

        return PDF(
            template,
            request,
            **context
        )


    # -----------------------------------
    # 📄 PDF LIST
    # -----------------------------------

    def _legacy_pdf_hook(self, name):
        hook = getattr(self, name, None)
        if hook is None:
            return None
        warnings.warn(
            f"{type(self).__name__}.{name}() is deprecated: rename it to "
            f"{name.replace('pdflist', 'pdf_list')}().",
            DeprecationWarning,
            stacklevel=2,
        )
        return hook

    @resaas_action(
        detail=False,
        methods=["get"],
        url_path="pdf_list"
    )
    def pdf_list(self, request, *args, **kwargs):
        # The function name is the permission prefix of a @resaas_action:
        # pdf_list_<model>, what the schema publishes and the frontend checks.

        queryset = self.filter_queryset(
            self.get_queryset()
        )

        # A view written before 0.0.625 overrides get_pdflist_template() /
        # get_pdflist_context(): honour it (deprecated) instead of silently
        # rendering the generic list.
        get_template = self._legacy_pdf_hook("get_pdflist_template") or self.get_pdf_list_template
        get_context = self._legacy_pdf_hook("get_pdflist_context") or self.get_pdf_list_context

        template = get_template()

        context = get_context(
            request=request,
            queryset=queryset
        )

        return PDF(
            template,
            request,
            **context
        )

