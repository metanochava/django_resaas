from django.apps import AppConfig


class UserAccessConfig(AppConfig):
    # User, Group and Permission stay in django_resaas.saas (AUTH_USER_MODEL). This app
    # owns the access records of a user: logins, temporary passwords, the Entities and
    # the Branches the user belongs to. Models are defined in django_resaas.saas.models.
    default_auto_field = "django.db.models.BigAutoField"

    name = "django_resaas.useraccess"
    label = "useraccess"

    verbose_name = "User access"

    def ready(self):
        # the views of this app register their routes when the app is loaded
        # (like the workflow app): the package is imported module by module
        import importlib
        import pkgutil

        views = importlib.import_module("django_resaas.useraccess.views")
        for _, module_name, _ in pkgutil.iter_modules(views.__path__):
            importlib.import_module(f"django_resaas.useraccess.views.{module_name}")
