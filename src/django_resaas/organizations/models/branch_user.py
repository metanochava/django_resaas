

from django_resaas.db import models

class BranchUser(models.TimeModel):

    branch = models.ForeignKey('organizations.Branch', on_delete=models.CASCADE)
    user = models.ForeignKey('useraccess.User', on_delete=models.CASCADE)

    class Meta:
        unique_together = ("branch", "user")
        permissions = ()


    class RESAAS:
        label_field = "branch.name"
        # route="view_entity"
        
    def __str__(self):
        return f'{self.branch.name} | {self.user.username}'
