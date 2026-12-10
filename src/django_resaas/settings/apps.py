from django.apps import AppConfig


class SettingsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"

    name = "django_resaas.settings"
    label = "settings"

    verbose_name = "Settings"

    def ready(self):
        # the views of this app register their routes when the app is loaded
        # (like the workflow app): the package is imported module by module
        import importlib
        import pkgutil

        views = importlib.import_module("django_resaas.settings.views")
        for _, module_name, _ in pkgutil.iter_modules(views.__path__):
            importlib.import_module(f"django_resaas.settings.views.{module_name}")
