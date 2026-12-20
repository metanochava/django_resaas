"""Specialised fields (ColorField, PercentageField, PhoneNumberField, MoneyField) on the demo Product."""

import pytest
from django.core.exceptions import ValidationError
from django.db import models as django_models

from dev.demo.models import Product
from django_resaas.db import models
from django_resaas.fields import ColorField, PercentageField, PhoneNumberField


def test_facade_exposes_specialised_fields():
    assert models.ColorField is ColorField
    assert models.PercentageField is PercentageField
    assert models.PhoneNumberField is PhoneNumberField
    assert models.MoneyField is not None


def test_percentage_is_a_decimal_field():
    assert issubclass(PercentageField, django_models.DecimalField)
    assert models.PercentageField is PercentageField


@pytest.mark.parametrize(
    "value",
    [
        "#2196F3", "#abc", "#abcd", "#2196F380", "red", "RebeccaPurple", "transparent", "currentColor",
        "rgb(33 150 243)", "rgba(0,0,0,.5)", "hsl(210deg 90% 50% / 0.8)", "oklch(70% 0.1 200)",
        "color(display-p3 1 0 0)", "var(--brand)",
        "linear-gradient(90deg, #fff 0%, #2196F3 100%)", "radial-gradient(circle at top, red, blue)",
        "repeating-linear-gradient(45deg, red 0 10px, blue 10px 20px)",
        "conic-gradient(from 90deg, red, yellow, green)",
    ],
)
def test_color_accepts_hex(value):
    ColorField().clean(value, None)


@pytest.mark.parametrize(
    "value",
    ["2196F3", "#2196F", "#GGGGGG", "notacolor", "rgb(", "linear-gradient(red", "url(x)", "red; background:url(x)"],
)
def test_color_rejects_non_hex(value):
    with pytest.raises(ValidationError):
        ColorField().clean(value, None)


@pytest.mark.parametrize("value", ["0", "50.5", "100"])
def test_percentage_accepts_range(value):
    PercentageField().clean(value, None)


@pytest.mark.parametrize("value", ["-1", "100.01"])
def test_percentage_rejects_out_of_range(value):
    with pytest.raises(ValidationError):
        PercentageField().clean(value, None)


@pytest.mark.parametrize("raw", ["+258 84 123 4567", "+258-84-123-4567", "+(258) 841234567"])
def test_phone_is_normalised_then_validated(raw):
    assert PhoneNumberField().clean(raw, None) == raw.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")


@pytest.mark.parametrize("value", ["84123", "+0123456", "+12"])
def test_phone_rejects_invalid(value):
    with pytest.raises(ValidationError):
        PhoneNumberField().clean(value, None)


def test_phone_without_country_code_gets_the_default_one():
    # 9-digit national numbers and the trunk-zero form take the default country code (258)
    assert PhoneNumberField().clean("841234567", None) == "+258841234567"
    assert PhoneNumberField().clean("084 123 4567", None) == "+258841234567"


def test_product_declares_the_new_columns():
    names = {f.name for f in Product._meta.get_fields()}
    assert {"color", "list_price", "list_price_currency", "discount", "supplier_phone"} <= names
    assert Product._meta.get_field("color").default == "#2196F3"


def _schema_entries():
    from django_resaas.saas.management.apicommands.view.app_schema import _schema_fields

    return {entry["name"]: entry for entry in _schema_fields(Product)}


def test_schema_metadata_identifies_specialised_types():
    entries = _schema_entries()
    assert entries["color"]["type"] == "color"
    assert entries["list_price"]["type"] == "money"
    assert entries["discount"]["type"] == "percentage"
    assert entries["supplier_phone"]["type"] == "phone"
    # plain Django fields keep their existing types
    assert entries["name"]["type"] == "CharField"
    assert entries["price"]["type"] == "DecimalField"


def test_schema_percentage_carries_range_and_money_carries_currency_column():
    entries = _schema_entries()
    assert entries["discount"]["min"] == 0
    assert entries["discount"]["max"] == 100
    assert entries["list_price"]["ui"]["isMoney"] is True
    assert entries["list_price"]["ui"]["currencyField"] == "list_price_currency"
    assert entries["list_price"]["ui"]["defaultCurrency"] == "MZN"
    # the currency column is listed read-only, like other non-editable columns (e.g. id)
    assert entries["list_price_currency"]["read_only"] is True


def test_formatted_phone_passes_validation_and_is_stored_normalised():
    from django_resaas.fields.phone import validate_phone

    raw = "+258 84 123 4567"
    validate_phone(raw)
    assert PhoneNumberField().get_prep_value(raw) == "+258841234567"


# The same table is asserted by the frontend (quasar_resaas utils/phone.spec.js):
# both sides must store the same value for the same typed text.
PHONE_PARITY = [
    ("+258 84 123 4567", "+258841234567"),
    ("84 123 4567", "+258841234567"),
    ("084 123 4567", "+258841234567"),
    ("258841234567", "+258841234567"),
    ("00258841234567", "+258841234567"),
    ("+351 912 345 678", "+351912345678"),
    ("+1 (202) 555-0100", "+12025550100"),
    ("84123", "84123"),
]


@pytest.mark.parametrize("typed, stored", PHONE_PARITY)
def test_phone_normalisation_matches_the_frontend(typed, stored):
    from django_resaas.fields.phone import normalize_phone

    assert normalize_phone(typed) == stored


def test_phone_schema_uses_s_phone_with_the_default_country(settings):
    from django_resaas.fields.phone import default_country_code
    from django_resaas.saas.management.apicommands.view.app_schema import _field_type
    from django_resaas.useraccess.models import Person

    settings.PHONE_DEFAULT_COUNTRY_CODE = "351"
    assert _field_type(Person._meta.get_field("phone")) == "phone"
    assert default_country_code() == "351"


def test_color_schema_uses_the_colour_field_component():
    from django_resaas.fields import ColorField
    from django_resaas.saas.management.apicommands.view.app_schema import _field_type, _resolve_ui

    field = ColorField(max_length=120)
    out = _resolve_ui(field, _field_type(field), {})
    assert out["component"] == "s-color-field"


def test_every_field_type_has_a_component():
    from django.db import models as dj
    from django_resaas.fields import ColorField, PercentageField, PhoneNumberField
    from django_resaas.money.fields import MoneyField
    from django_resaas.saas.management.apicommands.view.app_schema import _field_type, _resolve_ui

    fields = {
        "BigIntegerField": dj.BigIntegerField(), "SmallIntegerField": dj.SmallIntegerField(),
        "PositiveIntegerField": dj.PositiveIntegerField(), "PositiveSmallIntegerField": dj.PositiveSmallIntegerField(),
        "IntegerField": dj.IntegerField(), "FloatField": dj.FloatField(), "DecimalField": dj.DecimalField(max_digits=5, decimal_places=2),
        "CharField": dj.CharField(max_length=10), "TextField": dj.TextField(),
        "EmailField": dj.EmailField(), "URLField": dj.URLField(), "SlugField": dj.SlugField(),
        "UUIDField": dj.UUIDField(), "GenericIPAddressField": dj.GenericIPAddressField(),
        "PositiveBigIntegerField": dj.PositiveBigIntegerField(), "DurationField": dj.DurationField(),
        "BinaryField": dj.BinaryField(), "FilePathField": dj.FilePathField(path="/tmp"),
        "JSONField": dj.JSONField(), "BooleanField": dj.BooleanField(), "DateField": dj.DateField(),
        "DateTimeField": dj.DateTimeField(), "TimeField": dj.TimeField(),
        "ColorField": ColorField(max_length=120), "PercentageField": PercentageField(),
        "PhoneNumberField": PhoneNumberField(max_length=30), "MoneyField": MoneyField(max_digits=12, decimal_places=2, default_currency="MZN"),
    }
    expected = {
        "EmailField": ("s-input", "email"), "URLField": ("s-input", "url"), "JSONField": ("s-json", None),
        "PercentageField": ("s-percentage", None), "MoneyField": ("s-money", None),
        "PhoneNumberField": ("s-phone", None), "ColorField": ("s-color-field", None),
        "PositiveIntegerField": ("s-input", "number"), "UUIDField": ("s-input", "text"),
    }
    missing = []
    for name, field in fields.items():
        out = _resolve_ui(field, _field_type(field), {})
        component = out.get("component", "")
        if not component:
            missing.append(name)
            continue
        if name in expected:
            want_component, want_type = expected[name]
            assert component == want_component, (name, component)
            if want_type:
                assert out.get("props", {}).get("type") == want_type, (name, out.get("props"))
    assert missing == [], f"field types without a component: {missing}"


def test_testefield_model_has_a_component_for_every_input():
    from django_resaas.saas.management.apicommands.view.app_schema import _field_type, _resolve_ui
    from django_resaas.saas.models import Testefield

    expected = {
        "char_field": "s-input", "text_field": "s-editor", "email_field": "s-input", "url_field": "s-input",
        "slug_field": "s-input", "uuid_field": "s-input", "ip_address_field": "s-input", "file_path_field": "s-input",
        "choice_field": "s-select", "integer_field": "s-input", "big_integer_field": "s-input",
        "small_integer_field": "s-input", "positive_integer_field": "s-input",
        "positive_small_integer_field": "s-input", "positive_big_integer_field": "s-input",
        "float_field": "s-input", "decimal_field": "s-input", "boolean_field": "s-toggle",
        "date_field": "s-date", "time_field": "s-time", "datetime_field": "s-date-time",
        "duration_field": "s-duration", "json_field": "s-json", "binary_field": "s-input",
        "file_field": "s-file", "image_field": "s-file", "color_field": "s-color-field",
        "percentage_field": "s-percentage", "phone_field": "s-phone", "money_field": "s-money",
        "fk_field": "s-select", "o2o_field": "s-select", "m2m_field": "s-multiselect",
    }
    model_fields = {f.name for f in Testefield._meta.get_fields() if getattr(f, "concrete", False) or f.many_to_many}
    model_fields -= {"id", "created_at", "updated_at", "uuid_field_id"}
    assert set(expected) <= model_fields | {"uuid_field"}, set(expected) - model_fields
    for name, component in expected.items():
        field = Testefield._meta.get_field(name)
        # the real payload carries the field's choices (see _schema_fields)
        payload = {"choices": field.choices} if getattr(field, "choices", None) else {}
        out = _resolve_ui(field, _field_type(field), payload)
        assert out.get("component") == component, (name, out.get("component"))
