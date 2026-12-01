from django.apps import AppConfig


class OrganizationsConfig(AppConfig):
    # Entity and Branch are defined in django_resaas.saas.models (their import
    # paths did not change); their table names are kept (db_table)
    default_auto_field = "django.db.models.BigAutoField"

    name = "django_resaas.organizations"
    label = "organizations"

    verbose_name = "Organizations"
