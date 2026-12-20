

from django_resaas.db import models

class App(models.TimeModel):
    name = models.CharField(max_length=100, null=True)
    # what the module is for, shown on the Modules page (list_app)
    description = models.TextField(null=True, blank=True)
    class Meta:
        permissions = ()

    class RESAAS:
        label_field = "name"
        crud = True
        routes={
            'list': "list_app",
            'view': "view_app",
            'add': "add_app",
            'change': "change_app"
        }

    def __str__(self):
        return self.name
