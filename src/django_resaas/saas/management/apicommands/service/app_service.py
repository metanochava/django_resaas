import os
import re
import shutil
from pathlib import Path
from django.conf import settings
from django.core.management.base import CommandError
from django_resaas.saas.core.utils import clean_name, clean_class_name, clean_file_name
from django_resaas.organizations.models.entity_type import EntityType
from django_resaas.organizations.models.entity import Entity
from django_resaas.saas.models.app import App
from django_resaas.organizations.models.entity_type_app import EntityTypeApp
from django_resaas.organizations.models.entity_app import EntityApp
from django.contrib.auth.models import Permission
from django_resaas.saas.models.group import Group
from django.contrib.contenttypes.models import ContentType


class AppScaffoldService:

    TEMPLATE_BACK = {
        "models": ["__init__.py"],
        "serializers": ["__init__.py"],
        "views": ["__init__.py"],
        "services": ["__init__.py"],
        "migrations": ["__init__.py"],
        "lang": ["ptpt.py", "enus.py"],
    }

    TEMPLATE_FRONT = {
        # ".": ["main.js"],
    }

    # =========================
    # PUBLIC
    # =========================
    @classmethod
    def create_back(cls, name: str):

        name = cls.clean(name)
        name = name.lower()

        cls._alocate_app(name)

        base = Path(settings.BASE_DIR)
        module_path = base / name

        if module_path.exists():
            raise CommandError(f"Module '{name}' already exists")

        if name == 'django_resaas' or name == 'notifications':
            raise CommandError(f"Module '{name}' already exists")

        module_path.mkdir()

        # pastas
        for folder, files in cls.TEMPLATE_BACK.items():
            p = module_path / folder
            p.mkdir(parents=True)

            for f in files:
                (p / f).touch()

        p = module_path / 'templates' / name
        p.mkdir(parents=True)

        (module_path / "__init__.py").write_text(f"""default_app_config = "{clean_file_name(name)}.apps.{clean_class_name(name)}Config"\n 
        """)

        cls._create_apps(name, module_path)
        cls._create_urls(module_path)
        cls._create_sidebar(name, module_path)
        cls._create_admin(name, module_path)
        cls._add_to_settings(name)


        
        return str(module_path)


    @classmethod
    def delete_front(cls, name: str):

        name = cls.clean(name).lower()

        base = Path(settings.BASE_DIR)
        module_path = base.parent / 'front' / 'src' / 'pages' / name

        # =====================================
        # 1. VALIDAR EXISTÊNCIA
        # =====================================
        if not module_path.exists():
            raise CommandError(f"Module '{name}' does not exist")

        # =====================================
        # 2. REMOVER PASTA
        # =====================================
        shutil.rmtree(module_path)

        # =====================================
        # 3. REMOVER ROUTES
        # =====================================
        cls._remove_route(name)

        return str(module_path)


    # =========================
    @classmethod
    def create_front(cls, name: str):

        name = cls.clean(name)
        name = name.lower()

        base = Path(settings.BASE_DIR)
        module_path = base.parent / 'front' / 'src' / 'pages' / name

        if module_path.exists():
            return

        module_path.mkdir()

        # pastas
        for folder, files in cls.TEMPLATE_FRONT.items():
            p = module_path / folder
            p.mkdir(parents=True)

            for f in files:
                (p / f).touch()

        (module_path / "routes.js").write_text(f"""\n 
export let {name}Routes = [

]
        """)

        cls._add_route(name)

        return str(module_path)

    @staticmethod
    def clean(value):
        return re.sub(r"[^a-zA-Z0-9_]", "", value)

    # =========================

    @staticmethod
    def _create_apps(name, path):
        (path / "apps.py").write_text(f"""
import pkgutil
import importlib
from django.apps import AppConfig

class {name.title()}Config(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = '{clean_file_name(name)}'
    def ready(self):
        import {clean_file_name(name)}.views

        for _, module_name, _ in pkgutil.iter_modules({clean_file_name(name)}.views.__path__):
            importlib.import_module(f"{clean_file_name(name)}.views.{{module_name}}")
""")

    @staticmethod
    def _create_urls(path):
        (path / "urls.py").write_text("""
from django.urls import path, include
from rest_framework import routers

router = routers.DefaultRouter()

urlpatterns = [
    path("", include(router.urls)),
]
""")

    @staticmethod
    def _create_admin(name, path):
        (path / "admin.py").write_text(f"""
from django_resaas.saas.core.base.admin import BaseAdmin, all_fields
from django.contrib import admin

admin.site.site_title = '{clean_name(name)}'
admin.site.index_title = '{clean_name(name)}'

""")

    @staticmethod
    def _alocate_app(name):
        entity_type, _ = EntityType.objects.get_or_create(
            name='SaaS',
            state = 'Active'
        )

        entity, _ = Entity.objects.get_or_create(
            entity_type=entity_type
        )
        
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
        # the Admin profile gets every permission of the module
        from django_resaas.saas.core.services import admin_profile_service

        admin_profile_service.grant_app(app.name)

        
        ct, _ = ContentType.objects.get_or_create(
            app_label=name,
            model="sidebar",
        )

        admin_group, _ = Group.objects.get_or_create(name="Root")
        perm, _ = Permission.objects.get_or_create(
            codename=f"view_{clean_file_name(name)}_dashboard",
            content_type=ct,
            defaults={"name": f"Can view {clean_file_name(name)} dashboard"},
        )

        admin_group.permissions.add(perm)


    @staticmethod
    def _create_sidebar(name, path):
        (path / "sidebar.py").write_text(f"""
MENU = "{clean_class_name(name)}"
ICON = "menu"
SUBMENUS = [
    {{
        "menu": "Dashboard",
        "icon": "dashboard",
        "role": "view_{clean_file_name(name)}_dashboard",
        "route": "view_{clean_file_name(name)}_dashboard",
    }},
]
""")

    # =========================
    # settings MY_APPS
    # =========================




    @staticmethod
    def _add_to_settings(app_name: str):

        module_path = Path(*settings.SETTINGS_MODULE.split(".")).with_suffix(".py")
        settings_file = Path(settings.BASE_DIR) / module_path

        text = settings_file.read_text(encoding="utf-8")

        pattern = r"MY_APPS\s*=\s*\[[\s\S]*?\]"
        match = re.search(pattern, text)

        if not match:
            raise CommandError("MY_APPS not found")

        block = match.group(0)

        # evitar duplicar
        if re.search(rf"['\"]{re.escape(app_name)}['\"]", block):
            return

        # adiciona antes do ]
        new_block = re.sub(
            r"\]",
            f"    '{app_name}',\n]",
            block
        )

        settings_file.write_text(text.replace(block, new_block), encoding="utf-8")


    @staticmethod
    def _add_route(app_name: str):

        base = Path(settings.BASE_DIR)
        router_file = base.parent / 'front' / 'src' / 'router' / 'routes.js'

        if not router_file.exists():
            raise CommandError(f"File not found: {router_file}")

        text = router_file.read_text(encoding="utf-8")
        # 🔥 names
        app_name = app_name.lower()
        route_var = f"{app_name}Routes"

        # =====================================
        # 1. ADD IMPORT
        # =====================================

        import_line = f"import {{ {route_var} }} from './../pages/{app_name}/routes'"

        if import_line not in text:
            # inserir depois dos imports existentes
            text = re.sub(
                r"(import .*?\n)+",
                lambda m: m.group(0) + import_line + "\n",
                text,
                count=1
            )

        # =====================================
        # 2. ADD ROUTE SPREAD
        # =====================================

        pattern = r"children:\s*\[(.*?)\]"
        match = re.search(pattern, text, re.S)

        if not match:
            raise CommandError("children routes not found")

        block = match.group(1)

        # evitar duplicação
        if f"...{route_var}" in block:
            router_file.write_text(text, encoding="utf-8")
            return

        # adicionar antes do fechamento
        new_block = block.rstrip() + f",\n        ...{route_var}\n      "

        new_text = text.replace(block, new_block)

        router_file.write_text(new_text, encoding="utf-8")


    @staticmethod
    def _remove_route(app_name: str):

        base = Path(settings.BASE_DIR)
        router_file = base.parent / 'front' / 'src' / 'router' / 'routes.js'

        if not router_file.exists():
            raise CommandError(f"File not found: {router_file}")

        text = router_file.read_text(encoding="utf-8")

        # 🔥 names
        app_name = app_name.lower()
        route_var = f"{app_name}Routes"

        # =====================================
        # 1. REMOVER IMPORT
        # =====================================

        import_pattern = rf"\n?import\s+\{{\s*{route_var}\s*\}}\s+from\s+['\"].*?{app_name}/routes['\"]\n?"

        text = re.sub(import_pattern, "\n", text)

        # =====================================
        # 2. REMOVER SPREAD (...routes)
        # =====================================

        spread_pattern = rf",?\s*\.\.\.{route_var}\s*,?"

        text = re.sub(spread_pattern, "", text)

        # =====================================
        # 3. LIMPAR VÍRGULAS DUPLAS
        # =====================================

        text = re.sub(r",\s*,", ",", text)

        # =====================================
        # 4. LIMPAR LINHAS VAZIAS EXCESSIVAS
        # =====================================

        text = re.sub(r"\n\s*\n\s*\n", "\n\n", text)

        router_file.write_text(text, encoding="utf-8")

        
    @staticmethod
    def _remove_from_settings(app_name: str):

        module_path = Path(*settings.SETTINGS_MODULE.split(".")).with_suffix(".py")
        settings_file = Path(settings.BASE_DIR) / module_path

        text = settings_file.read_text(encoding="utf-8")

        pattern = r"MY_APPS\s*=\s*\[[\s\S]*?\]"
        match = re.search(pattern, text)

        if not match:
            return

        block = match.group(0)
        app_escaped = re.escape(app_name)

        # remove linha do app (qualquer posição)
        new_block = re.sub(
            rf"""
            ^[ \t]*['"]{app_escaped}['"][ \t]*,?[ \t]*(?:\#.*)?\r?\n?
            """,
            "",
            block,
            flags=re.MULTILINE | re.VERBOSE
        )

        # limpa vírgula antes do ]
        new_block = re.sub(r"\s*\]", "\n]", new_block)

        settings_file.write_text(text.replace(block, new_block), encoding="utf-8")
