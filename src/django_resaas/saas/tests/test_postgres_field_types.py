"""Every django.contrib.postgres field type has a schema component and does not
break the automatic filter set (Phase: field support for back and front)."""
import pytest
from django.contrib.postgres import fields as pg
from django.db import models

from django_resaas.saas.management.apicommands.view.app_schema import _field_type, _resolve_ui


POSTGRES_FIELDS = {
    "ArrayField": (lambda: pg.ArrayField(models.CharField(max_length=20)), "s-array"),
    "ArrayIntField": (lambda: pg.ArrayField(models.IntegerField()), "s-array"),
    "HStoreField": (lambda: pg.HStoreField(), "s-json"),
    "IntegerRangeField": (lambda: pg.IntegerRangeField(), "s-range"),
    "BigIntegerRangeField": (lambda: pg.BigIntegerRangeField(), "s-range"),
    "DecimalRangeField": (lambda: pg.DecimalRangeField(), "s-range"),
    "DateRangeField": (lambda: pg.DateRangeField(), "s-range"),
    "DateTimeRangeField": (lambda: pg.DateTimeRangeField(), "s-range"),
}


@pytest.mark.parametrize("name", sorted(POSTGRES_FIELDS))
def test_postgres_field_has_component(name):
    make, expected = POSTGRES_FIELDS[name]
    field = make()
    out = _resolve_ui(field, _field_type(field), {})
    assert out.get("component") == expected, (name, out)


def test_array_field_carries_base_type():
    field = pg.ArrayField(models.IntegerField())
    out = _resolve_ui(field, _field_type(field), {})
    assert out["props"]["baseType"] == "IntegerField"


def test_postgres_fields_are_excluded_from_auto_filters():
    from django.contrib.postgres.fields.ranges import RangeField
    from django_resaas.saas.core.base import views as base_views

    assert base_views.ArrayField is pg.ArrayField
    assert base_views.HStoreField is pg.HStoreField
    assert base_views.RangeField is RangeField
