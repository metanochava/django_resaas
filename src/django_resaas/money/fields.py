"""Money fields for RESAAS, provided by django-money (`djmoney`).

RESAAS re-exports the library's `MoneyField` and `Money` so applications import
them from one place (`django_resaas.db.models.MoneyField`). The storage is the
library's: the amount in `<name>` and the ISO 4217 code in `<name>_currency`.
"""

from djmoney.models.fields import MoneyField
from djmoney.money import Money

__all__ = ["Money", "MoneyField"]
