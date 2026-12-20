import uuid

from django_resaas.db import models

from django_resaas.saas.models.app import App
from django_resaas.organizations.models.entity import Entity
from django.contrib.contenttypes.models import ContentType


class EntityModel(models.TimeModel):
    entity = models.ForeignKey(Entity, on_delete=models.CASCADE)
    model = models.ForeignKey(ContentType, on_delete=models.CASCADE)

    class Meta:
        unique_together = ("entity", "model")
        permissions = ()

    class RESAAS:
        label_field = "entity.name"
        
    def __str__(self):
        return f'{self.entity.name} | {self.model.name}'