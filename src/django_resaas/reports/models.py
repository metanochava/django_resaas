# The models of this app. Their code stays in django_resaas.saas.models (import
# paths are unchanged); this module makes the app a Django models app, so its
# content types and permissions are created.
from django_resaas.reports.models.printer import Printer  # noqa: F401
