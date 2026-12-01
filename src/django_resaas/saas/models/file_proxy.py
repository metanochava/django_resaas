# django_resaas.File is the proxy of documents.File (the concrete model, same
# table). Foreign keys that name 'django_resaas.File' (other apps, e.g. farmacia)
# keep working without a migration in those apps; no table is created for it.
from django_resaas.saas.models.file import File as ConcreteFile


class File(ConcreteFile):
    class Meta:
        proxy = True
        app_label = "django_resaas"
        # the permissions of File are those of documents.File (no duplicates)
        default_permissions = ()
        permissions = ()
