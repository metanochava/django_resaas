# django_resaas.Entity and django_resaas.Branch are proxies of the concrete models
# in the organizations app (same tables). Foreign keys that name the old labels
# keep working; no table is created for the proxies.
from django_resaas.saas.models.entity import Entity as ConcreteEntity
from django_resaas.saas.models.branch import Branch as ConcreteBranch


class Entity(ConcreteEntity):
    class Meta:
        proxy = True
        app_label = "django_resaas"
        default_permissions = ()
        permissions = ()


class Branch(ConcreteBranch):
    class Meta:
        proxy = True
        app_label = "django_resaas"
        default_permissions = ()
        permissions = ()
