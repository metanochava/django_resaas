"""The `django_resaas.models` namespace: RESAAS bases plus re-exported Django fields."""

import pytest
from django.db import models as django_models

from django_resaas.db import models
from django_resaas.saas.core.base import models as base_models


def test_resaas_base_models_are_the_existing_classes():
    assert models.BaseModel is base_models.BaseModel
    assert models.TimeModel is base_models.TimeModel
    assert models.SoftBaseModel is base_models.SoftBaseModel


@pytest.mark.parametrize(
    "name",
    [
        "Model",
        "CharField",
        "TextField",
        "IntegerField",
        "BooleanField",
        "DecimalField",
        "UUIDField",
        "JSONField",
        "ForeignKey",
        "OneToOneField",
        "ManyToManyField",
        "Index",
        "UniqueConstraint",
        "CheckConstraint",
        "Q",
        "F",
        "Prefetch",
        "Manager",
        "QuerySet",
    ],
)
def test_django_names_are_identical_not_copies(name):
    assert getattr(models, name) is getattr(django_models, name)


def test_base_models_stay_abstract_and_keep_django_model_parent():
    for base in (models.BaseModel, models.TimeModel, models.SoftBaseModel):
        assert issubclass(base, django_models.Model)
        assert base._meta.abstract is True


def test_unknown_name_raises_attribute_error():
    with pytest.raises(AttributeError, match="no attribute 'NaoExiste'"):
        models.NaoExiste  # noqa: B018


def test_dir_lists_base_models_and_django_names():
    names = dir(models)
    assert {"BaseModel", "TimeModel", "SoftBaseModel", "CharField", "ForeignKey"} <= set(names)


def test_all_contains_resaas_and_django_names():
    assert "BaseModel" in models.__all__
    assert "CharField" in models.__all__
    star = {}
    exec("from django_resaas.db.models import *", star)
    assert star["CharField"] is django_models.CharField
    assert star["BaseModel"] is base_models.BaseModel
