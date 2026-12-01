from django.apps import AppConfig


class DocumentsConfig(AppConfig):
    # the models of this app are defined in django_resaas.saas.models (their
    # import paths did not change); their table names are kept (db_table)
    default_auto_field = "django.db.models.BigAutoField"

    name = "django_resaas.documents"
    label = "documents"

    verbose_name = "Documents"
