"""Public model namespace for RESAAS applications.

``from django_resaas.db import models`` gives the RESAAS base models, the
specialised fields and every public name of ``django.db.models``. Django names
are re-exported, never re-implemented, so ``models.CharField is
django.db.models.CharField``.

The RESAAS base models are resolved lazily: this module is imported by admin
and other modules while Django is still loading apps, and defining a model
class is only allowed after that. The existing import path
``django_resaas.saas.core.base.models`` keeps working.
"""

import importlib

from django.db import models as _django_models

from django_resaas.fields import ColorField, MoneyField, PercentageField, PhoneNumberField

_LAZY = {
    "BaseModel": "django_resaas.saas.core.base.models",
    "TimeModel": "django_resaas.saas.core.base.models",
    "SoftBaseModel": "django_resaas.saas.core.base.models",
}

__all__ = (
    ["BaseModel", "TimeModel", "SoftBaseModel", "ColorField", "MoneyField", "PercentageField", "PhoneNumberField"]
    + list(getattr(_django_models, "__all__", ()))
)


def __getattr__(name):
    if name in _LAZY:
        return getattr(importlib.import_module(_LAZY[name]), name)
    try:
        return getattr(_django_models, name)
    except AttributeError:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}") from None


def __dir__():
    return sorted(set(globals()) | set(dir(_django_models)) | set(_LAZY))
