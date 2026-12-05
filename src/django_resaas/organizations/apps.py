from django.apps import AppConfig


class OrganizationsConfig(AppConfig):
    # Entity and Branch are defined in django_resaas.saas.models (their import
    # paths did not change); their table names are kept (db_table)
    default_auto_field = "django.db.models.BigAutoField"

    name = "django_resaas.organizations"
    label = "organizations"

    verbose_name = "Organizations"

    def ready(self):
        # the views of this app register their routes when the app is loaded
        # (like the workflow app): the package is imported module by module
        import importlib
        import pkgutil

        views = importlib.import_module("django_resaas.organizations.views")
        for _, module_name, _ in pkgutil.iter_modules(views.__path__):
            importlib.import_module(f"django_resaas.organizations.views.{module_name}")
