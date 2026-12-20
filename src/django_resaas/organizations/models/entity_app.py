import uuid

from django_resaas.db import models

from django_resaas.saas.models.app import App
from django_resaas.organizations.models.entity import Entity

class EntityApp(models.TimeModel):
    entity = models.ForeignKey(Entity, on_delete=models.CASCADE)
    app = models.ForeignKey(App, on_delete=models.CASCADE)

    class Meta:
        unique_together = ("entity", "app")
        permissions = ()
    class RESAAS:
        label_field = "entity.name"

    def __str__(self):
        return f'{self.entity.name} | {self.app.name}'