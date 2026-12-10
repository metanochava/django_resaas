import importlib
import pkgutil

from django.apps import AppConfig


class MenuConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"

    # the menu app: navigation menus (Menu, MenuItem, MenuModule, MenuItemModule)
    # and mobile tabs (EntityTypeMobileTab, EntityMobileTab). Tables: menu_*
    name = "django_resaas.menu"
    label = "menu"

    verbose_name = "Menu"

    def ready(self):
        # the views of this app register their routes when the app is loaded
        views = importlib.import_module("django_resaas.menu.views")
        for _, module_name, _ in pkgutil.iter_modules(views.__path__):
            importlib.import_module(f"django_resaas.menu.views.{module_name}")
