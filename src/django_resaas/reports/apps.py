from django.apps import AppConfig


class ReportsConfig(AppConfig):
    # the models of this app are defined in django_resaas.saas.models (their
    # import paths did not change); their table names are kept (db_table)
    default_auto_field = "django.db.models.BigAutoField"

    name = "django_resaas.reports"
    label = "reports"

    verbose_name = "Reports"

    def ready(self):
        # the views of this app register their routes when the app is loaded
        # (like the workflow app): the package is imported module by module
        import importlib
        import pkgutil

        views = importlib.import_module("django_resaas.reports.views")
        for _, module_name, _ in pkgutil.iter_modules(views.__path__):
            importlib.import_module(f"django_resaas.reports.views.{module_name}")
