from django_resaas.db import models

class CorsAllowedOrigin(models.TimeModel):
    origin = models.URLField(unique=True)
    def __str__(self):
        return self.origin
    class RESAAS:
        label_field = "origin"