import uuid

from django_resaas.db import models
from django.contrib.contenttypes.models import ContentType


class EntityGroup(models.TimeModel):
    entity = models.ForeignKey('organizations.Entity', on_delete=models.CASCADE)
    group = models.ForeignKey('django_resaas.Group', on_delete=models.CASCADE)
    
    class Meta:
        unique_together = ("entity", "group")
        permissions = ()
    class RESAAS:
        label_field = "entity.name"

    def __str__(self):
        return f'{self.entity.name} | {self.group.name}'

