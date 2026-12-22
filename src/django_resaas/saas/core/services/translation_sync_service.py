import importlib

from django.apps import apps
from django_resaas.saas.core.utils.translate import invalidate_translations
from django_resaas.saas.models.language import Language
from django_resaas.saas.models.translation import Translation


class TranslationSyncService:
    """
    Sincroniza traduções a partir de módulos app.lang.<language>
    para a base de dados.
    """

    @classmethod
    def sync(cls, stdout=None, style=None):
        languages = Language.objects.all()

        for language in languages:
            lang_code = language.code.lower().replace("-", "")

            if stdout:
                stdout.write(
                    style.MIGRATE_HEADING(
                        f"\n🌍 Syncing language: {language.name} ({lang_code})"
                    )
                )

            for app in apps.get_app_configs():
                module_name = f"{app.name}.lang.{lang_code}"

                try:
                    module = importlib.import_module(module_name)
                except ModuleNotFoundError:
                    continue

                if not hasattr(module, "key_value"):
                    continue

                cls._sync_module(
                    language,
                    module.key_value,
                    app.label,
                    stdout,
                    style
                )

        # the lang modules may have changed: every cached dictionary is stale
        for code in Language.objects.values_list("code", flat=True):
            invalidate_translations(code)

    @classmethod
    def sync_rows(cls, languages, overwrite=False):
        """Create the Translation rows the lang modules define, for the given languages.

        A row that already exists is never changed by default: it may be an edit made on
        the translations page. A row whose text differs is reported as "kept" and only
        takes the module text with overwrite=True. Returns [(action, language code,
        key, app label)] with action created, updated or kept."""
        report = []
        for language in languages:
            lang_code = language.code.lower().replace("-", "")
            for app in apps.get_app_configs():
                try:
                    module = importlib.import_module(f"{app.name}.lang.{lang_code}")
                except ModuleNotFoundError:
                    continue
                if not hasattr(module, "key_value"):
                    continue
                for chave, text in module.key_value.items():
                    row = Translation.objects.filter(language=language, chave=chave).first()
                    if row is None:
                        Translation.objects.create(language=language, chave=chave, translation=text)
                        action = "created"
                    elif row.translation == text:
                        continue
                    elif overwrite:
                        row.translation = text
                        row.save(update_fields=["translation"])
                        action = "updated"
                    else:
                        action = "kept"
                    report.append((action, language.code, chave, app.label))
        for code in Language.objects.values_list("code", flat=True):
            invalidate_translations(code)
        return report

    @staticmethod
    def _sync_module(language, traducoes, app_label, stdout=None, style=None):
        for chave, translation in traducoes.items():
            obj, created = Translation.objects.get_or_create(
                language=language,
                chave=chave,
                defaults={"translation": translation}
            )

            if not created and obj.translation != translation:
                obj.translation = translation
                obj.save(update_fields=["translation"])

                if stdout:
                    stdout.write(
                        style.SUCCESS(
                            f"🔁 Updated [{app_label}]: {chave}"
                        )
                    )
            elif created:
                if stdout:
                    stdout.write(
                        style.SUCCESS(
                            f"✔ Created [{app_label}]: {chave}"
                        )
                    )
            else:
                if stdout:
                    stdout.write(
                        style.WARNING(
                            f"✔ Already exists [{app_label}]: {chave}"
                        )
                    )
