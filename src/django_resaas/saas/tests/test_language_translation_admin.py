"""The Root language page: the keys of a language with their source (database or
module), the file import (JSON or CSV) and the language filter of the translations.
Languages and translations are global: the import needs change_translation."""
import io

import pytest

from django_resaas.saas.models.language import Language
from django_resaas.saas.models.translation import Translation
from django_resaas.saas.tests.test_permission_api_security import _actor

pytestmark = pytest.mark.django_db


def _language(code):
    return Language.objects.create(name=code, code=code)


def _upload(client, language, content, name):
    upload = io.BytesIO(content.encode("utf-8"))
    upload.name = name
    return client.post(
        f"/api/django_resaas/languages/{language.id}/import_translations/",
        {"file": upload}, format="multipart",
    )


def test_keys_show_the_database_row_and_the_module_text(bootstrap_tenant):
    tenant = bootstrap_tenant("lang-keys")
    language = _language("pt-pt")
    Translation.objects.create(language=language, chave="Health", translation="Saúde")

    response = tenant["client"].get(f"/api/django_resaas/languages/{language.id}/keys/")

    assert response.status_code == 200
    keys = {row["key"]: row for row in response.json()["keys"]}
    assert keys["Health"]["source"] == "database"
    assert keys["Health"]["translation"] == "Saúde"
    assert keys["Yes"]["source"] == "module"
    assert keys["Yes"]["translation"] == "Sim"


def test_import_json_creates_then_updates(bootstrap_tenant):
    tenant = bootstrap_tenant("lang-import-json")
    language = _language("pt-pt")
    content = '{"Yes": "Sim!", "Zzz import key": "Chave importada"}'

    first = _upload(tenant["client"], language, content, "pt.json")
    assert first.status_code == 202  # the platform answers a POST action with 202
    assert first.json() == {"created": 2, "updated": 0, "skipped": 0}

    second = _upload(tenant["client"], language, content, "pt.json")
    assert second.json() == {"created": 0, "updated": 2, "skipped": 0}
    assert Translation.objects.get(language=language, chave="Zzz import key").translation == "Chave importada"


def test_import_csv_with_key_and_translation_header(bootstrap_tenant):
    tenant = bootstrap_tenant("lang-import-csv")
    language = _language("pt-pt")

    response = _upload(tenant["client"], language, "key,translation\nYes,Sim\nZzz csv key,\"Texto, com vírgula\"\n", "pt.csv")

    assert response.status_code == 202
    assert response.json()["created"] == 2
    assert Translation.objects.get(language=language, chave="Zzz csv key").translation == "Texto, com vírgula"


@pytest.mark.parametrize("content,name", [
    ("name,value\nYes,Sim\n", "bad.csv"),
    ("[1, 2]", "bad.json"),
    ("{not json", "bad.json"),
])
def test_import_rejects_a_bad_file_and_writes_nothing(bootstrap_tenant, content, name):
    tenant = bootstrap_tenant(f"lang-bad-{name}-{len(content)}")
    language = _language("pt-pt")

    response = _upload(tenant["client"], language, content, name)

    assert response.status_code == 400
    assert response.json()["error"]["message"]
    assert not Translation.objects.filter(language=language).exists()


def test_import_needs_the_translation_permission(bootstrap_tenant):
    tenant = bootstrap_tenant("lang-import-denied")
    language = _language("pt-pt")
    client = _actor(tenant, "lang-import-reader")

    response = _upload(client, language, '{"Yes": "Sim"}', "pt.json")

    assert response.status_code == 403
    assert not Translation.objects.filter(language=language).exists()


def test_translations_filter_by_language(bootstrap_tenant):
    tenant = bootstrap_tenant("lang-filter")
    pt = _language("pt-pt")
    en = _language("en-us")
    Translation.objects.create(language=pt, chave="Yes", translation="Sim")
    Translation.objects.create(language=en, chave="Yes", translation="Yes")

    response = tenant["client"].get(f"/api/django_resaas/translations/?language={pt.id}")

    assert response.status_code == 200
    data = response.json()
    rows = data.get("results", data) if isinstance(data, dict) else data
    assert [row["translation"] for row in rows] == ["Sim"]
