"""Admin app config that makes every app visible in /admin/.

Replaces 'django.contrib.admin' in INSTALLED_APPS. Django's admin only lists
the models that were registered; once every app's admin module has loaded
(the admin's ready() does that), this registers the models that have no
admin of their own with the shared BaseAdmin, so each app shows up.

Never registered here: framework internals and secret-bearing models (two-
factor secrets, SSO codes, sessions). Models that already have an admin keep
it.
"""

from django.apps import apps
from django.contrib import admin
from django.contrib.admin.apps import AdminConfig

from django_resaas.saas.core.base.admin import BaseAdmin

EXCLUDED = {
    ("admin", "LogEntry"),
    ("contenttypes", "ContentType"),
    ("sessions", "Session"),
    ("authtoken", "Token"),
    ("useraccess", "UserTwoFactor"),
    # Django's auth Group is removed on purpose (saas/admin.py); RESAAS uses its own Group
    ("auth", "Group"),
}


def register_missing_models():
    for model in apps.get_models():
        meta = model._meta
        if meta.proxy or meta.abstract or model in admin.site._registry:
            continue
        if (meta.app_label, model.__name__) in EXCLUDED:
            continue
        admin.site.register(model, BaseAdmin)


class ResaasAdminConfig(AdminConfig):
    def ready(self):
        super().ready()
        register_missing_models()
