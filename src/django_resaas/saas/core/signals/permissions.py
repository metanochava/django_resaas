from django_resaas.db import models
# ==========================================================
# IMPORTS
# ==========================================================
from django.apps import apps
from django.conf import settings
from django.contrib.auth.models import Permission
from django_resaas.saas.models.group import Group
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import FieldDoesNotExist
from django.db.models.signals import post_migrate, post_save
from django.dispatch import receiver

from django_resaas.saas.core.base.field_access import get_field_permissions

# 🔹 Models do sistema
from django_resaas.useraccess.models.person import Person
from django_resaas.organizations.models.entity_type import EntityType
from django_resaas.organizations.models.entity import Entity
from django_resaas.settings.models.theme import Theme
from django_resaas.settings.models.typography import Typography
from django_resaas.settings.models.layout_setting import LayoutSetting
from django_resaas.settings.models.animation_setting import AnimationSetting
from django_resaas.useraccess.models.user import User


# ==========================================================
# POST MIGRATE - CRIAÇÃO DE PERMISSÕES
# ==========================================================


MODULE_PERMISSIONS = {
    "django_resaas": [
        # sensitive User security operations (see UserAPIView.viewTemporaryPassword
        # / regenerateTemporaryPassword) - granted explicitly, never implied by
        # view_user/change_user
        {
            "codename": "view_temporary_password",
            "name": "Can view a user's temporary password",
        },
        {
            "codename": "regenerate_temporary_password",
            "name": "Can regenerate a user's temporary password",
        },
        {
            "codename": "view_django_resaas_dashboard",
            "name": "Can view Django RESAAS dashboard",
        },
        {
            "codename": "view_core_dashboard",
            "name": "Can view Access Control dashboard",
        },
        # Form Engine (saas/core/forms): publishing a version of a form, and
        # keeping the platform / entity type layers (Root - see profiles.py)
        {
            "codename": "publish_formdefinition",
            "name": "Can publish a form definition",
        },
        {
            "codename": "manage_platform_formdefinition",
            "name": "Can keep the platform and entity type forms",
        },
    ],


    "notifications": [
        {
            "codename": "view_notifications_dashboard",
            "name": "Can view Notifications dashboard",
        },
    ],
}


def ensure_module_permissions(app_label, permissions):
    """Creates (idempotently) a module's own permissions that are not model
    CRUD - e.g. `view_<module>_dashboard` - on one of the module's models.
    Public: a module calls it from its AppConfig (post_migrate) with
    [{"codename", "name"}, ...]. An app that is not installed is skipped."""

    try:
        app_config = apps.get_app_config(app_label)
    except LookupError:
        return

    Model = next(iter(app_config.get_models()), None)
    if not Model:
        return

    content_type = ContentType.objects.get_for_model(Model)

    for item in permissions:
        Permission.objects.update_or_create(
            codename=item["codename"],
            content_type=content_type,
            defaults={"name": item["name"]},
        )


def create_module_permissions():
    """The core's own module permissions (MODULE_PERMISSIONS). Modules create
    theirs with ensure_module_permissions()."""

    for app_label, permissions in MODULE_PERMISSIONS.items():
        ensure_module_permissions(app_label, permissions)


@receiver(post_migrate)
def create_model_permissions(sender, **kwargs):
    """
    Cria permissões automaticamente por model e garante que
    o group root está sempre atualizado.

    ✔ list_<model>
    ✔ pdf_<model>
    ✔ restore_<model>
    ✔ hard_delete_<model>

    ✔ scaffold permissions

    ✔ Seguro para múltiplas execuções (idempotente)
    """

    # ------------------------------------------------------
    # EXECUTA APENAS NO APP PRINCIPAL
    # ------------------------------------------------------
    if kwargs.get("app_config").label != "django_resaas":
        return

    # ------------------------------------------------------
    # 🔥 FIX CRÍTICO: GARANTE CONTEXTO ANTES DE EXECUTAR
    # Evita erro: entity_type_id = NULL
    # ------------------------------------------------------
    if not EntityType.objects.exists():
        return

    # Every content type in one query, read from the database: the content-type
    # cache can hold ids that a rolled-back transaction (tests, failed runs) removed.
    db_content_types = {(ct.app_label, ct.model): ct for ct in ContentType.objects.all()}

    def content_type_of(model):
        key = (model._meta.app_label, model._meta.model_name)
        ct = db_content_types.get(key)
        if ct is None:
            ct, _ = ContentType.objects.get_or_create(app_label=key[0], model=key[1])
            db_content_types[key] = ct
        return ct

    # ------------------------------------------------------
    # APPS PERMITIDAS
    # ------------------------------------------------------

    MY_APPS = (
        getattr(settings, "MY_APPS", [])
        + ["django.contrib.auth"]
    )

    allowed_apps = set()

    for app_name in MY_APPS:

        app_config = None

        # tenta pelo label
        try:
            app_config = apps.get_app_config(
                app_name
            )
        except LookupError:
            pass

        # tenta pelo Python path completo
        if not app_config:
            app_config = next(
                (
                    config
                    for config in apps.get_app_configs()
                    if config.name == app_name
                ),
                None
            )

        if app_config:
            allowed_apps.add(
                app_config.label
            )

    # ------------------------------------------------------
    # GROUP ROOT
    # ------------------------------------------------------
    admin_group, _ = Group.objects.get_or_create(name="Root")

    # (content_type, codename) -> name, in declaration order; the first name
    # declared for a key wins, as get_or_create's defaults did
    wanted = {}

    def want(ct, codename, name):
        wanted.setdefault((ct.pk, codename), (ct, name))

    # ======================================================
    # MODEL EXTRA PERMISSIONS
    # ======================================================
    for model in apps.get_models():

        # 🔹 filtrar apenas apps permitidas
        if model._meta.app_label not in allowed_apps:
            continue

        # a proxy shares the permissions of its concrete model (its own were not created)
        if model._meta.proxy:
            continue

        ct = content_type_of(model)

        for codename, label in [
            ("view", "Can view"),       # Nativo
            ("add", "Can add"),         # Nativo
            ("change", "Can change"),   # Nativo
            ("delete", "Can delete"),   # Nativo

            
            ("list", "Can list"),
            ("pdf", "Can pdf"),
            ("pdf_list", "Can pdf list"),
            ("restore", "Can restore"),
            ("hard_delete", "Can hard delete"),
        ]:
            want(ct, f"{codename}_{model._meta.model_name}", f"{label} {model._meta.verbose_name}")

        # --------------------------------------------------
        # FIELD PERMISSIONS (RESAAS.fields[<name>]["permissions"],
        # see core/base/field_access.py)
        # --------------------------------------------------
        for field_name, perms in get_field_permissions(model).items():
            try:
                field_label = model._meta.get_field(field_name).verbose_name
            except FieldDoesNotExist:
                field_label = field_name.replace("_", " ")

            for operation, label in (("view", "Can view"), ("change", "Can change")):
                want(ct, perms[operation], f"{label} {model._meta.verbose_name} {field_label}")

    # ======================================================
    # SCAFFOLD PERMISSIONS
    # ======================================================
    ct, _ = ContentType.objects.get_or_create(
        app_label="django_resaas",
        model="command",
    )

    for codename, name in [
        ("add_app", "Can add app"),
        ("change_app", "Can change app"),
        ("view_dev", "Can view dev"),
        ("view_scaffold", "Can view scaffold"),
        ("view_crud", "Can view crud"),
        ("add_scaffold", "Can add scaffold"),
        ("change_scaffold", "Can change scaffold"),
        ("delete_scaffold", "Can delete scaffold"),
    ]:
        want(ct, codename, name)

    # ======================================================
    # CREATE THE MISSING ONES (one read, one bulk insert)
    # ======================================================
    # Same result as a get_or_create per permission (existing rows and their
    # names are kept), in a constant number of queries: this runs on every
    # post_migrate and for every test tenant, over every model of MY_APPS.
    def existing():
        rows = Permission.objects.filter(content_type_id__in={key[0] for key in wanted})
        return {(row.content_type_id, row.codename): row for row in rows}

    found = existing()
    missing = [
        Permission(content_type=ct, codename=codename, name=name)
        for (ct_id, codename), (ct, name) in wanted.items()
        if (ct_id, codename) not in found
    ]

    if missing:
        # a concurrent run may have created some meanwhile: skip, then re-read
        Permission.objects.bulk_create(missing, ignore_conflicts=True)
        found = existing()

    created_perms = [found[key] for key in wanted]

    # ======================================================
    # ATUALIZAR GROUP ROOT
    # ======================================================
    admin_group.permissions.add(*created_perms)

    create_module_permissions()

    # Root (the platform owners' group) holds the sensitive User-security
    # permissions from the start; every other group gets them only by an
    # explicit grant.
    admin_group.permissions.add(*Permission.objects.filter(
        codename__in=("view_temporary_password", "regenerate_temporary_password",
                      # the Form Engine's platform / entity type layers and publishing
                      "manage_platform_formdefinition", "publish_formdefinition")
    ))





# ==========================================================
# USER → PESSOA (AUTO CREATE)
# ==========================================================
@receiver(post_save, sender=User, dispatch_uid="criar_person_user")
def criar_person_automaticamente(sender, instance, created, **kwargs):
    """
    Cria automaticamente um registo Person quando um User é criado.
    """
    if created and not getattr(instance, "_skip_person_autocreate", False):
        Person.objects.get_or_create(
            user=instance,
            defaults={
                "name": instance.first_name or "",
                "surname": instance.last_name or "",
                # None, never "": email is unique and nullable - two "" collide
                "email": instance.email or None,
                "state": "Active"
            }
        )


# ==========================================================
# PESSOA → USER (AUTO CREATE, ONLY ON CREATE)
# ==========================================================
@receiver(post_save, sender=Person, dispatch_uid="criar_user_person")
def criar_user_automaticamente(sender, instance, created, raw=False, **kwargs):
    """
    A NEW Person gets its User (username from the first name only - see
    core/services/person_user_service.py). An UPDATE never creates a User
    or touches a username, even for an old Person without a User; a Person
    that already has one (created by the User -> Person signal above) is
    left alone.
    """
    if not created or raw or instance.user_id:
        return

    from django_resaas.useraccess.services.person_user_service import create_user_for_person

    create_user_for_person(instance)


# ==========================================================
# USER → PESSOA (SYNC)
# ==========================================================
@receiver(post_save, sender=User, dispatch_uid="sync_person_user")
def sync_person(sender, instance, **kwargs):
    if getattr(instance, "_skip_sync", False):
        return

    person = getattr(instance, "person", None)

    if person:
        person._skip_sync = True

        person.name = instance.first_name or ""
        person.surname = instance.last_name or ""
        person.email = instance.email or None  # unique + nullable: "" would collide
        person.state = instance.state or "Active"

        person.save()



@receiver(post_save, sender=Person, dispatch_uid="sync_user_person")
def sync_user(sender, instance, **kwargs):
    if getattr(instance, "_skip_sync", False):
        return

    if instance.user:
        user = instance.user

        user._skip_sync = True

        user.first_name = instance.name or ""
        user.last_name = instance.surname or ""
        user.email = instance.email or None  # unique + nullable: "" would collide
        user.state =   instance.state or "Active"
        user.save()


# ==========================================================
# TIPO ENTIDADE → CONFIGURAÇÕES INICIAIS
# ==========================================================
@receiver(post_save, sender=EntityType)
def criar_thema(sender, instance, created, **kwargs):
    """
    Cria automaticamente configurações iniciais quando
    uma EntityType é criada.
    """
    if created and not instance.theme:

        instance.theme = Theme.objects.create(state="Active", name=instance.name)
        instance.layout_settings = LayoutSetting.objects.create(state="Active", name=instance.name)
        instance.animation_settings = AnimationSetting.objects.create(state="Active", name=instance.name)
        instance.typography = Typography.objects.create(state="Active", name=instance.name)

        instance.save(update_fields=[
            "theme",
            "layout_settings",
            "animation_settings",
            "typography"
        ])