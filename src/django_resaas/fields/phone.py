import re

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

# E.164: '+' followed by 7 to 15 digits, first digit not zero
E164 = re.compile(r"^\+[1-9]\d{6,14}$")


def default_country_code():
    # the platform's default country (Mozambique) unless the project overrides it
    return str(getattr(settings, "PHONE_DEFAULT_COUNTRY_CODE", "258"))


def normalize_phone(value):
    if value is None:
        return value
    number = re.sub(r"[\s().-]", "", str(value))
    if number.startswith("00"):
        return "+" + number[2:]
    if number.startswith("+") or not number.isdigit():
        return number
    code = default_country_code()
    # national format with the trunk zero (084 123 4567) or without it (84 123 4567)
    if number.startswith("0") and len(number) == 10:
        return "+" + code + number[1:]
    if len(number) == 9:
        return "+" + code + number
    # the country code typed without the plus sign (258 84 123 4567)
    if number.startswith(code) and len(number) == len(code) + 9:
        return "+" + number
    return number


def validate_phone(value):
    # validated after normalisation: DRF runs model validators on the raw input,
    # so '+258 84 123 4567' must pass here and be stored as '+258841234567'
    if not E164.match(normalize_phone(value) or ""):
        raise ValidationError("Enter a phone number in international format, e.g. +258841234567.", code="invalid_phone")


class PhoneNumberField(models.CharField):
    """Phone number stored normalised to E.164 ('+' and digits only)."""

    description = "Phone number (E.164)"

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("max_length", 16)
        super().__init__(*args, **kwargs)
        self.validators.append(validate_phone)

    def clean(self, value, model_instance):
        return super().clean(normalize_phone(value), model_instance)

    def get_prep_value(self, value):
        # every save stores the E.164 form, whatever the caller (API, admin, shell) sent
        return super().get_prep_value(normalize_phone(value))
