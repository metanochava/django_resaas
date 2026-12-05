from django_resaas.saas.core.base.views import BaseAPIView, registerView
from django_resaas.workflow.models import WorkflowStep
from django_resaas.workflow.serializers import WorkflowStepSerializer


@registerView("steps", module="workflow")
class WorkflowStepAPIView(BaseAPIView):
    queryset = WorkflowStep.objects.select_related("definition")
    serializer_class = WorkflowStepSerializer
