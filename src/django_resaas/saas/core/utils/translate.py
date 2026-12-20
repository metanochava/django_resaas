import importlib
import logging
import re

from django.apps import apps
from django.conf import settings
from django.core.cache import cache
from django.core.exceptions import ValidationError

logger = logging.getLogger(__name__)

TRANSLATION_CACHE_TIMEOUT = 3600

# English is the key of every translation: a text missing for these is not a gap
_ENGLISH_CODES = {"en", "enus"}

# placeholders written as {name} in keys and translations
_PLACEHOLDER = re.compile(r"\{(\w+)\}")

# each missing key / placeholder is logged once per process, bounded
_LOG_ONCE_LIMIT = 5000
_logged_once = set()


def normalize_code(code):
    """'pt-pt' and 'ptpt' are the same language for the lang modules and the cache."""
    return str(code).lower().replace("-", "")


def translation_cache_key(language_code):
    return f"translation:{normalize_code(language_code)}"


def _log_once(level, key, message, *args):
    if key in _logged_once or len(_logged_once) >= _LOG_ONCE_LIMIT:
        return
    _logged_once.add(key)
    logger.log(level, message, *args)


def _resolve_language(value):
    """(language_id, code) for a Language id or code (the L header sends the id,
    services/api.js). None when the value is empty. Unknown values keep the raw
    value as code and no id, so the lang modules are still tried."""
    if not value:
        return None
    value = str(value).strip()
    cache_key = f"translation:lang-code:{value}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    from django_resaas.saas.models.language import Language

    language_id, code = None, None
    try:
        row = Language.objects.filter(code__iexact=value).values_list("id", "code").first()
        if row is None:
            try:
                row = Language.objects.filter(id=value).values_list("id", "code").first()
            except (ValueError, ValidationError):  # not an id of this model's type
                row = None
        if row is not None:
            language_id, code = row
    except Exception:
        logger.exception("Could not resolve the language %r", value)

    resolved = (language_id, code or value)
    try:
        cache.set(cache_key, resolved, TRANSLATION_CACHE_TIMEOUT)
    except Exception:
        logger.exception("Could not cache the language %r", value)
    return resolved


def build_translations(language_id, language_code):
    """The one dictionary of a language: Translation rows first, then each
    app's lang module (module entries win). Used by Translate.tdc and by the
    translations endpoint, so both always agree."""
    from django_resaas.saas.models.translation import Translation

    traducoes = {}

    if language_id is not None:
        try:
            traducoes.update(
                Translation.objects.filter(language_id=language_id)
                .values_list("chave", "translation")
            )
        except Exception:
            logger.exception("Could not load the Translation rows of language %s", language_id)

    module_code = normalize_code(language_code)
    for app in apps.get_app_configs():
        module_name = f"{app.name}.lang.{module_code}"
        try:
            module = importlib.import_module(module_name)
        except ModuleNotFoundError:
            continue
        if hasattr(module, "key_value"):
            traducoes.update(module.key_value)

    return traducoes


def _fold(traducoes):
    # same rule as the frontend's tdc(): case and surrounding spaces do not make
    # another key ("Latest vital signs" = "Latest Vital Signs")
    return {str(k).lower().strip(): v for k, v in traducoes.items()}


def get_translations(language_id, language_code):
    """The cached dictionary (and its case-folded copy) of a language."""
    cache_key = translation_cache_key(language_code)
    folded_key = f"{cache_key}:folded"

    traducoes = cache.get(cache_key)
    if traducoes is not None:
        folded = cache.get(folded_key)
        if folded is None:
            folded = _fold(traducoes)
        return traducoes, folded

    traducoes = build_translations(language_id, language_code)
    folded = _fold(traducoes)
    try:
        cache.set(cache_key, traducoes, TRANSLATION_CACHE_TIMEOUT)
        cache.set(folded_key, folded, TRANSLATION_CACHE_TIMEOUT)
    except Exception:
        logger.exception("Could not cache the translations of %s", language_code)
    return traducoes, folded


def invalidate_translations(language_code):
    """Drop the cached dictionary of a language. Called when its Translation rows,
    its Language row or its lang modules change."""
    cache_key = translation_cache_key(language_code)
    try:
        cache.delete(cache_key)
        cache.delete(f"{cache_key}:folded")
    except Exception:
        logger.exception("Could not invalidate the translations of %s", language_code)


def forget_language(language_id, language_code):
    """Drop the cached id/code resolution of a Language row."""
    keys = [f"translation:lang-code:{language_id}"] if language_id else []
    if language_code:
        keys.append(f"translation:lang-code:{language_code}")
    try:
        cache.delete_many(keys)
    except Exception:
        logger.exception("Could not forget the language %s", language_code)


def _lookup(traducoes, folded, text, language_code):
    if text is None:
        return None

    value = traducoes.get(text)
    if value:
        return value

    value = folded.get(str(text).lower().strip())
    if value:
        return value

    if normalize_code(language_code) not in _ENGLISH_CODES:
        _log_once(
            logging.INFO,
            ("missing", normalize_code(language_code), text),
            "Translation missing in %s: %r",
            language_code,
            text,
        )
    return text


def _fill(text, params):
    """Replace {name} with params['name']. A placeholder without a value is kept
    as written and logged once: it is a call-site mistake."""
    if not params or not isinstance(text, str):
        return text

    def replace(match):
        name = match.group(1)
        if name in params:
            return str(params[name])
        _log_once(
            logging.WARNING,
            ("placeholder", text, name),
            "Placeholder {%s} has no value in %r",
            name,
            text,
        )
        return match.group(0)

    return _PLACEHOLDER.sub(replace, text)


class Translate:
    """
    Translation of a text for the language of the request or of a code.

    Dictionary: Translation rows (database) over the lang modules of each app,
    cached per language. Text not found is returned as written.
    """

    @staticmethod
    def tdc(request_or_lang, text, **params):
        """
        Translate `text` for the language of the request, or of a language code.

        - request: its L header (a Language id, or a code such as 'pt-pt')
        - str: a language code ('pt-pt') or Language id
        - anything else: the LANGUAGE_CODE of the settings

        Named parameters fill {name} placeholders:
        Translate.tdc(request, "Hello {name}", name=user.first_name)
        """
        resolved = None

        if hasattr(request_or_lang, "headers"):
            resolved = _resolve_language(request_or_lang.headers.get("L"))
        elif isinstance(request_or_lang, str):
            resolved = _resolve_language(request_or_lang)

        if not resolved:
            resolved = _resolve_language(getattr(settings, "LANGUAGE_CODE", "en")) or (None, "en")

        language_id, language_code = resolved

        traducoes, folded = get_translations(language_id, language_code)
        translated = _lookup(traducoes, folded, text, language_code)
        return _fill(translated, params)
