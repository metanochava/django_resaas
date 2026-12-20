from django_resaas.saas.models.testefield import Testefield
from django_resaas.serializers import BaseSerializer
from django_resaas.views import BaseAPIView, registerView


class TestefieldSerializer(BaseSerializer):
    class Meta:
        model = Testefield
        fields = "__all__"


@registerView("testefields")
class TestefieldAPIView(BaseAPIView):
    """CRUD for the Testefield test model (one field of every input type)."""

    serializer_class = TestefieldSerializer
    queryset = Testefield.objects.all()
    lookup_field = "id"
