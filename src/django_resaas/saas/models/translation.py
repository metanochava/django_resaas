import uuid
from django_resaas.db import models
from django_resaas.saas.models.language import Language


class Translation(models.TimeModel):
    language = models.ForeignKey(Language, on_delete=models.CASCADE)
    chave = models.TextField(null=True, blank=True)
    translation = models.TextField(null=True, blank=True)

    class Meta:
        permissions = ()

    class RESAAS:
        label_field = "language"
        route="view_translation"

    def __str__(self):
        return self.chave or ''
