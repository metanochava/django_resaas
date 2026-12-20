from django_resaas.useraccess.models.person_contact import PersonContact
from django_resaas.serializers import BaseSerializer


class PersonContactSerializer(BaseSerializer):

    class Meta:
        model = PersonContact
        fields = "__all__"
