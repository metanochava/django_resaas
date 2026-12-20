"""MoneyField and Money, provided by django-money and re-exported by django_resaas.money."""

from decimal import Decimal

import pytest
from djmoney.contrib.django_rest_framework import MoneyField as DRFMoneyField
from djmoney.models.fields import MoneyField as LibraryMoneyField
from djmoney.money import Money
from moneyed.classes import CurrencyDoesNotExist
from rest_framework.serializers import ModelSerializer

from dev.demo.models import Product
from django_resaas.db import models
from django_resaas.money.fields import MoneyField


def test_money_is_the_library_money_with_its_currency():
    value = Money("10.50", "USD")
    assert value.amount == Decimal("10.50")
    assert value.currency.code == "USD"
    assert value == Money("10.50", "USD")
    assert value != Money("10.50", "EUR")


def test_money_field_is_reachable_from_the_facade_and_is_the_library_field():
    assert MoneyField is LibraryMoneyField
    assert models.MoneyField is LibraryMoneyField


def test_assigning_money_sets_amount_and_currency_columns():
    product = Product(list_price=Money("99.90", "USD"))
    assert product.list_price_currency == "USD"
    assert product.list_price == Money("99.90", "USD")


def test_assigning_a_number_keeps_the_currency():
    product = Product(list_price_currency="EUR", list_price=5)
    assert product.list_price == Money(5, "EUR")


def test_default_currency_applies_when_nothing_is_given():
    product = Product()
    assert product.list_price_currency == "MZN"


def test_unknown_currency_code_is_rejected_by_the_library():
    # the currency column is not editable, so Field.clean() does not check it;
    # py-moneyed rejects the unknown code when the Money is built
    with pytest.raises(CurrencyDoesNotExist):
        Money("1", "ZZZ")


def test_none_clears_the_amount():
    product = Product(list_price=None)
    assert product.list_price is None


def test_prep_value_is_the_plain_amount_for_the_database():
    field = Product._meta.get_field("list_price")
    prepared = field.get_prep_value(Money("3.25", "USD"))
    assert prepared == Decimal("3.25")
    assert type(prepared) is Decimal


def test_migration_path_and_precision_are_the_library_field():
    name, path, args, kwargs = Product._meta.get_field("list_price").deconstruct()
    assert path == "djmoney.models.fields.MoneyField"
    assert kwargs["max_digits"] == 12
    assert kwargs["decimal_places"] == 2


def test_serializer_maps_money_to_the_library_drf_field():
    # registered by django_resaas.money.apps.MoneyConfig.ready()
    assert ModelSerializer.serializer_field_mapping[LibraryMoneyField] is DRFMoneyField
