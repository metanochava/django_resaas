"""Public import paths of the RESAAS namespaces point at the existing classes."""

from django_resaas.db import models
from django_resaas.saas.core.base import models as base_models
from django_resaas.saas.core.base import serializers as base_serializers
from django_resaas.serializers import BaseSerializer


def test_serializers_namespace_is_the_base_serializer():
    assert BaseSerializer is base_serializers.BaseSerializer


def test_db_models_namespace_exposes_base_models():
    assert models.BaseModel is base_models.BaseModel


def test_views_namespace_exposes_base_api_view_and_register_view():
    from django_resaas.saas.core.base import views as base_views
    from django_resaas.views import BaseAPIView, registerView

    assert BaseAPIView is base_views.BaseAPIView
    assert registerView is base_views.registerView
