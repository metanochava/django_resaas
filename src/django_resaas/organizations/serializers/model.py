from rest_framework import serializers

from django.contrib.contenttypes.models import ContentType
from django_resaas.serializers import BaseSerializer

class ModelSerializer(BaseSerializer):
    class Meta:
        model = ContentType
        fields = "__all__"
