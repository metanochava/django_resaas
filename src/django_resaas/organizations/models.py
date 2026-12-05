# The models of this app. Their code stays in django_resaas.saas.models; this
# module makes the app a Django models app, so its content types are created.
from django_resaas.organizations.models.entity import Entity  # noqa: F401
from django_resaas.organizations.models.branch import Branch  # noqa: F401
