"""Specialised model fields for RESAAS applications, exported by `django_resaas.models`.

`RESAAS_FIELD_TYPES` maps each specialised field class to its RESAAS metadata
type. The schema builder asks `resaas_field_type()` before falling back to
Django's `get_internal_type()`, so a ColorField is `color`, not `char`.
Subclasses are matched through the MRO.
"""

from django_resaas.money.fields import MoneyField

from django_resaas.fields.color import ColorField
from django_resaas.fields.percentage import PercentageField
from django_resaas.fields.phone import PhoneNumberField

RESAAS_FIELD_TYPES = {
    ColorField: "color",
    MoneyField: "money",
    PercentageField: "percentage",
    PhoneNumberField: "phone",
}


def resaas_field_type(field):
    """RESAAS metadata type for a model field, or None when it is not a specialised field."""
    for klass in type(field).__mro__:
        if klass in RESAAS_FIELD_TYPES:
            return RESAAS_FIELD_TYPES[klass]
    return None


__all__ = ["ColorField", "MoneyField", "PercentageField", "PhoneNumberField", "RESAAS_FIELD_TYPES", "resaas_field_type"]
