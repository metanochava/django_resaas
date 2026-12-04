from django.conf import settings
from django.db import models

from django_resaas.saas.core.base.models import TimeModel


class FormDraft(TimeModel):
    """What a user typed in a form before submitting it (autosave) - temporary
    state, never business data: the submission goes to the domain endpoint.
    One per user, Entity, form and context (e.g. the record being edited)."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="form_drafts")
    entity = models.ForeignKey("organizations.Entity", on_delete=models.CASCADE, related_name="form_drafts")
    key = models.CharField(max_length=120)
    context = models.CharField(max_length=120, blank=True, default="")
    data = models.JSONField(default=dict)

    class Meta:
        verbose_name = "Form draft"
        verbose_name_plural = "Form drafts"
        constraints = [
            models.UniqueConstraint(fields=["user", "entity", "key", "context"], name="resaas_form_draft_unique"),
        ]

    class RESAAS:
        label_field = "key"
        search_fields = ["key"]
        crud = False
