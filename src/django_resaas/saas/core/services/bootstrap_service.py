from django_resaas.saas.models.group import Group
from django.db import transaction

from django_resaas.organizations.models.entity_type import EntityType
from django_resaas.organizations.models.entity import Entity
from django_resaas.organizations.models.branch import Branch
from django_resaas.organizations.models.entity_user import EntityUser
from django_resaas.organizations.models.branch_user import BranchUser
from django_resaas.organizations.models.branch_user_group import BranchUserGroup
from django_resaas.organizations.models.entity_group import EntityGroup
from django_resaas.organizations.models.branch_group import BranchGroup
from django_resaas.saas.models.app import App
from django_resaas.organizations.models.entity_type_app import EntityTypeApp
from django_resaas.organizations.models.entity_app import EntityApp




# the framework's own apps, always activated for a new EntityType
FRAMEWORK_MODULES = ("django_resaas", "notifications", "organizations", "useraccess", "documents", "reports", "menu")


def default_modules():
    """App names activated for a new EntityType: the framework's own apps
    (the installed ones) plus the application's settings.RESAAS_DEFAULT_MODULES
    (e.g. ["hr"]). The framework never names a business module itself.

    Returns the AppConfig.name (the MY_APPS entry, e.g. "django_resaas.saas"),
    which is what the App catalogue stores and what BaseAPIView's module guard
    looks up (via the view's app_label -> name). For business modules
    name == label, so only the framework's own apps (saas, notifications),
    whose label differs from their dotted name, are affected."""
    from django.apps import apps
    from django.conf import settings

    by_label = {config.label: config.name for config in apps.get_app_configs()}
    names = [by_label[label] for label in FRAMEWORK_MODULES if label in by_label]
    for entry in getattr(settings, "RESAAS_DEFAULT_MODULES", []) or []:
        # an application may list a module by its label or its dotted name;
        # store the catalogue name either way
        name = by_label.get(entry, entry)
        if name not in names:
            names.append(name)
    return names


class BootstrapService:

    @classmethod
    @transaction.atomic
    def run(cls, entity_type, entity, branch, user, group, stdout=None, style=None):

        tipo = cls.create_entity_type(entity_type, stdout, style)
        entity = cls.create_entity(tipo, entity, user, stdout, style)
        branch = cls.create_branch(entity, branch, user, stdout, style)
        group = cls.create_group(user, entity, branch, group, stdout, style)

        return {
            "entity_type": tipo,
            "entity": entity,
            "branch": branch,
            "group": group,
        }

    # ------------------------
    # EntityType
    # ------------------------
    @staticmethod
    def create_entity_type(name, stdout=None, style=None):
        tipo, _ = EntityType.objects.get_or_create(
            name=name,
            state = 'Active'
        )

        if stdout and style:
            stdout.write(style.SUCCESS(f"✔ {'EntityType:':20} {tipo.name}"))

        return tipo

    # ------------------------
    # Entity + EntityUser
    # ------------------------
    @staticmethod
    def create_entity(entity_type, name, user, stdout=None, style=None):
        entity, _ = Entity.objects.get_or_create(
            name=name,
            entity_type=entity_type,
            state = 'Active'
        )

        entity.admins.add(user)

        EntityUser.objects.get_or_create(
            user=user,
            entity=entity,
            state = 'Active'
        )

        for name in default_modules():
            app, _ = App.objects.get_or_create(
                name=name,
                defaults={"state": "Active"},
            )
            if app.state != "Active":
                app.state = "Active"
                app.save(update_fields=["state"])

            entity_type_app, _ = EntityTypeApp.objects.get_or_create(
                app=app,
                entity_type=entity_type,
                state = 'Active'
            )

            entity_app, _ = EntityApp.objects.get_or_create(
                app=app,
                entity=entity,
                defaults={"state": "Active"},
            )
            if entity_app.state != "Active":
                entity_app.state = "Active"
                entity_app.save(update_fields=["state"])

            if stdout and style:
                stdout.write(style.WARNING(f"✔ {'App:':20} {app.name}"))

        if stdout and style:
            stdout.write(style.SUCCESS(f"✔ {'Entity:':20} {entity.name}"))

        return entity

    # ------------------------
    # Branch + BranchUser
    # ------------------------
    @staticmethod
    def create_branch(entity, name, user, stdout=None, style=None):
        branch, _ = Branch.objects.get_or_create(
            name=name,
            entity=entity
        )

        BranchUser.objects.get_or_create(
            user=user,
            branch=branch
        )

        if stdout and style:
            stdout.write(style.SUCCESS(f"✔ {'Branch:':20} {branch.name}"))

        return branch

    # ------------------------
    # Group + BranchUserGroup
    # ------------------------
    @staticmethod
    def create_group(user,entity, branch, group, stdout=None, style=None):

        requested_group, _ = Group.objects.get_or_create(name=group)

        # ligar group à branch
        BranchGroup.objects.get_or_create(
            branch=branch,
            group=requested_group,
            state = 'Active'
        )

        # ligar group ao tenant (entity)
        EntityGroup.objects.get_or_create(
            entity=entity,
            group=requested_group,
            state = 'Active'
        )

        # user.groups.add(group)

        BranchUserGroup.objects.get_or_create(
            user=user,
            branch=branch,
            group=requested_group,
            state = 'Active'
        )

        guest_group, _ = Group.objects.get_or_create(name="Guest")

        # ligar group à branch
        BranchGroup.objects.get_or_create(
            branch=branch,
            group=guest_group,
            state = 'Active'
        )

        # ligar group ao tenant (entity)
        EntityGroup.objects.get_or_create(
            entity=entity,
            group=guest_group,
            state = 'Active'
        )

        # user.groups.add(group)


        BranchUserGroup.objects.get_or_create(
            user=user,
            branch=branch,
            group=guest_group,
            state = 'Active'
        )

        if stdout and style:
            stdout.write(style.SUCCESS(f"✔ {'Groups:':20} Guest and Admin"))
            stdout.write(style.SUCCESS(f"✔ {'EntityGroup':20} OK"))
            stdout.write(style.SUCCESS(f"✔ {'BranchGroup':20} OK"))

        return requested_group
