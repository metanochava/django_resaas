
from django_resaas.db import models
class EntityTypeApp(models.TimeModel):
    entity_type = models.ForeignKey("organizations.EntityType", on_delete=models.CASCADE)
    app = models.ForeignKey("django_resaas.App", on_delete=models.CASCADE)

    class Meta:
        unique_together = ("entity_type", "app")
        permissions = (
            
        )

    class RESAAS:
        label_field = "entity_type.name"
        # route="view_entity"
        
    def __str__(self):
        return str(self.entity_type.name) + "  |  " + str(self.app.name)

