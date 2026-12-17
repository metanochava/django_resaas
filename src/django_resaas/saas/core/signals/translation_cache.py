"""Keep the cached translations in step with the database: a changed Translation
row or Language row drops the cached dictionary of its language."""
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from django_resaas.saas.core.utils.translate import forget_language, invalidate_translations
from django_resaas.saas.models.language import Language
from django_resaas.saas.models.translation import Translation


@receiver(post_save, sender=Translation, dispatch_uid="translation_cache_on_translation_save")
@receiver(post_delete, sender=Translation, dispatch_uid="translation_cache_on_translation_delete")
def translation_changed(sender, instance, **kwargs):
    code = Language.objects.filter(pk=instance.language_id).values_list("code", flat=True).first()
    if code:
        invalidate_translations(code)


@receiver(post_save, sender=Language, dispatch_uid="translation_cache_on_language_save")
@receiver(post_delete, sender=Language, dispatch_uid="translation_cache_on_language_delete")
def language_changed(sender, instance, **kwargs):
    forget_language(instance.pk, instance.code)
    invalidate_translations(instance.code)
