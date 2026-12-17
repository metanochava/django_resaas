"""Translate.tdc: the language the frontend sends (a Language id in the L
header) and the key matching rule shared with the frontend's tdc()."""
import pytest
from django.core.cache import cache
from django.test import RequestFactory

from django_resaas.saas.core.utils.translate import Translate
from django_resaas.saas.models.language import Language

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def _clear_cache():
    cache.clear()
    yield
    cache.clear()


def _pt():
    return Language.objects.get_or_create(code="pt-pt", defaults={"name": "Português"})[0]


def test_the_l_header_with_a_language_id_translates():
    request = RequestFactory().get("/", HTTP_L=str(_pt().id))

    assert Translate.tdc(request, "Save") == Translate.tdc("pt-pt", "Save")
    assert Translate.tdc(request, "Save") != "Save"


def test_the_l_header_with_a_code_still_translates():
    _pt()
    request = RequestFactory().get("/", HTTP_L="pt-pt")

    assert Translate.tdc(request, "Save") != "Save"


def test_keys_match_regardless_of_case_like_the_frontend():
    _pt()
    exact = Translate.tdc("pt-pt", "Save")

    assert Translate.tdc("pt-pt", "save") == exact
    assert Translate.tdc("pt-pt", "  SAVE ") == exact


def test_unknown_text_and_language_fall_back_to_the_text():
    request = RequestFactory().get("/", HTTP_L="00000000-0000-0000-0000-000000000000")

    assert Translate.tdc(request, "Nothing like this key") == "Nothing like this key"
    assert Translate.tdc("pt-pt", None) is None


def test_database_translation_rows_are_used_for_a_hyphenated_code():
    # Language.code is stored as "pt-pt"; the lookup must match it
    from django_resaas.saas.models.translation import Translation

    language = _pt()
    Translation.objects.create(language=language, chave="Zzz custom label", translation="Etiqueta própria")

    assert Translate.tdc("pt-pt", "Zzz custom label") == "Etiqueta própria"


def test_a_new_translation_row_is_seen_at_once():
    # the cached dictionary is dropped by the Translation signal: no waiting for the timeout
    from django_resaas.saas.models.translation import Translation

    language = _pt()
    assert Translate.tdc("pt-pt", "Quick label") == "Quick label"

    Translation.objects.create(language=language, chave="Quick label", translation="Etiqueta rápida")

    assert Translate.tdc("pt-pt", "Quick label") == "Etiqueta rápida"


def test_the_translation_cache_lasts_one_hour():
    from django_resaas.saas.core.utils import translate

    assert translate.TRANSLATION_CACHE_TIMEOUT == 3600


def test_the_dictionary_of_the_endpoint_is_the_one_of_translate():
    from django_resaas.saas.core.utils.translate import build_translations

    language = _pt()
    built = build_translations(language.id, language.code)

    assert built["Save"] != "Save"
    assert built["Save"] == Translate.tdc("pt-pt", "Save")


def test_named_parameters_fill_the_placeholders_of_the_translation():
    from django_resaas.saas.models.translation import Translation

    language = _pt()
    Translation.objects.create(language=language, chave="Welcome, {name}!", translation="Bem-vindo, {name}!")

    assert Translate.tdc("pt-pt", "Welcome, {name}!", name="Ana") == "Bem-vindo, Ana!"


def test_a_placeholder_without_a_value_is_kept_as_written():
    assert Translate.tdc("pt-pt", "Hello {who}") == "Hello {who}"


def test_a_missing_translation_is_logged_once(caplog):
    import logging

    _pt()
    with caplog.at_level(logging.INFO, logger="django_resaas.saas.core.utils.translate"):
        Translate.tdc("pt-pt", "Something nobody translated")
        Translate.tdc("pt-pt", "Something nobody translated")

    messages = [r.getMessage() for r in caplog.records if "Something nobody translated" in r.getMessage()]
    assert len(messages) == 1


def test_a_null_translation_row_falls_back_to_the_text():
    from django_resaas.saas.models.translation import Translation

    language = _pt()
    Translation.objects.create(language=language, chave="Blank in db", translation=None)

    assert Translate.tdc("pt-pt", "Blank in db") == "Blank in db"


def test_every_translation_keeps_the_placeholders_of_its_key():
    import importlib
    import re

    from django.apps import apps

    placeholder = re.compile(r"\{(\w+)\}")
    problems = []
    for app in apps.get_app_configs():
        try:
            module = importlib.import_module(f"{app.name}.lang.ptpt")
        except ModuleNotFoundError:
            continue
        for key, value in getattr(module, "key_value", {}).items():
            if set(placeholder.findall(key)) != set(placeholder.findall(str(value or ""))):
                problems.append(key)

    assert problems == []
