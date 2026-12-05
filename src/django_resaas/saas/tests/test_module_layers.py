"""Module layers (core / operational / vertical) for the Modules page.

The layer is presentation metadata: it is added to the resaasapps list and
never changes who can see or activate a module."""
import pytest

from django_resaas.saas.core.module_layers import CORE, OPERATIONAL, VERTICAL, module_layer

SCHEMA = "/api/django_resaas/resaasapps/"


@pytest.mark.parametrize("app_name,layer", [
    ("django_resaas.saas", CORE),
    ("django_resaas.notifications", CORE),
    ("django_resaas.documents", CORE),
    ("django_resaas.reports", CORE),
    ("django_resaas.useraccess", CORE),
    ("hr", CORE),
    ("django_resaas.workflow", CORE),
    ("catalog", OPERATIONAL),
    ("inventory", OPERATIONAL),
    ("sales", OPERATIONAL),
    ("purchases", OPERATIONAL),
    ("crm", OPERATIONAL),
    ("accounting", OPERATIONAL),
    ("saude", VERTICAL),
    ("farmacia", VERTICAL),
    ("academica", VERTICAL),
    ("pedagogica", VERTICAL),
    ("laboratorio", VERTICAL),
    ("hospitality", VERTICAL),
])
def test_known_modules_have_their_layer(app_name, layer):
    assert module_layer(app_name) == layer


def test_unknown_module_defaults_to_operational():
    assert module_layer("some_new_module") == OPERATIONAL


@pytest.mark.django_db
def test_list_carries_layer_for_every_module_and_keeps_existing_keys(bootstrap_tenant, settings):
    settings.DEBUG = False
    client = bootstrap_tenant("module-layers-list")["client"]

    response = client.get(SCHEMA)

    assert response.status_code == 200
    rows = response.json()["apps"]
    assert rows
    for row in rows:
        assert row["layer"] == module_layer(row["name"])
        assert "name" in row and "models" in row
