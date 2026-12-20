from django_resaas.serializers import BaseSerializer
from django_resaas.documents.models.file import File


class FileGravarSerializer(BaseSerializer):
    class Meta:
        model = File
        fields = "__all__"
