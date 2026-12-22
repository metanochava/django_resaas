"""audit_translations --sync: creates the Translation rows of the lang modules, keeps the
rows that were edited (translations page) and overwrites only with --overwrite."""
from io import StringIO

import pytest
from django.core.management import call_command

from django_resaas.saas.models.language import Language
from django_resaas.saas.models.translation import Translation

pytestmark = pytest.mark.django_db


def _languages():
    pt, _ = Language.objects.get_or_create(code="pt-pt", defaults={"name": "Português"})
    en, _ = Language.objects.get_or_create(code="en-us", defaults={"name": "English"})
    return pt, en


def _run(*args):
    out = StringIO()
    try:
        call_command("audit_translations", "--lang", "pt-pt", *args, stdout=out)
    except Exception:  # the report exits non-zero when it lists rows; the sync still ran
        pass
    return out.getvalue()


def test_sync_creates_rows_from_the_lang_modules():
    pt, _ = _languages()

    out = _run("--sync", "--format", "console")

    assert Translation.objects.get(language=pt, chave="Yes").translation == "Sim"
    assert "translation rows: created" in out


def test_sync_keeps_an_edited_row_and_overwrite_replaces_it():
    pt, _ = _languages()
    _run("--sync")
    Translation.objects.filter(language=pt, chave="Yes").update(translation="Sim, claro")

    kept = _run("--sync", "--format", "json")
    assert Translation.objects.get(language=pt, chave="Yes").translation == "Sim, claro"
    assert '"synced_kept"' in kept

    _run("--sync", "--overwrite")
    assert Translation.objects.get(language=pt, chave="Yes").translation == "Sim"


def test_sync_without_the_flag_does_not_write_rows():
    pt, _ = _languages()

    _run()

    assert not Translation.objects.filter(language=pt).exists()
