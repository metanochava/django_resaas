from django.apps import AppConfig


class DocumentsConfig(AppConfig):
    # the models of this app are defined in django_resaas.saas.models (their
    # import paths did not change); their table names are kept (db_table)
    default_auto_field = "django.db.models.BigAutoField"

    name = "django_resaas.documents"
    label = "documents"

    verbose_name = "Documents"

    def ready(self):
        # the views of this app register their routes when the app is loaded
        # (like the workflow app): the package is imported module by module
        import importlib
        import pkgutil

        views = importlib.import_module("django_resaas.documents.views")
        for _, module_name, _ in pkgutil.iter_modules(views.__path__):
            importlib.import_module(f"django_resaas.documents.views.{module_name}")
