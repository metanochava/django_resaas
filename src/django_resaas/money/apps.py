from django.apps import AppConfig


class MoneyConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"

    name = "django_resaas.money"
    label = "money"

    verbose_name = "Money"

    def ready(self):
        # registers the library's serializer field, so ModelSerializer maps MoneyField
        from djmoney.contrib.django_rest_framework import register_money_field

        register_money_field()
