from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class PercentageField(models.DecimalField):
    """Decimal value between 0 and 100 (inclusive)."""

    description = "Percentage (0-100)"

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("max_digits", 5)
        kwargs.setdefault("decimal_places", 2)
        super().__init__(*args, **kwargs)
        self.validators.extend([MinValueValidator(0), MaxValueValidator(100)])
