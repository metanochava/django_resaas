from django_resaas.saas.core.base.serializers import BaseSerializer
from django_resaas.workflow.models import WorkflowDecision


class WorkflowDecisionSerializer(BaseSerializer):
    class Meta:
        model = WorkflowDecision
        fields = "__all__"
