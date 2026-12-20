from django_resaas.serializers import BaseSerializer
from django_resaas.documents.models.file import File


class FileSerializer(BaseSerializer):
    class Meta:
        model = File
        fields = [
            'id',
            'file',
            'size',
            'model',
            'state',
            'chamador',
            'funcionalidade',

        ]
