import uuid

from django.conf import settings
from django_resaas.db import models

from django_resaas.saas.core.base.plain_refs import plain_id_reference


class UserTemporaryPassword(models.Model):
    """
    The TEMPORARY password of a user, while it is still temporary.

    User.password always holds the normal Django hash. This row exists only to
    let an authorised administrator read the temporary password back, and only
    until the user replaces it: it is HARD-deleted (not soft-deleted) the moment
    a definitive password is set, so nothing recoverable remains. A definitive
    password has no row here and can never be recovered.

    `encrypted` is Fernet ciphertext (core/utils/secret_box.py) - never the
    plaintext - and is emptied as soon as the password expires: after expiry it
    is never revealed again, an administrator can only issue a new one.
    The row's existence is what "must change password" means.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    user = models.OneToOneField(
        "useraccess.User",
        on_delete=models.CASCADE,
        related_name="temporary_password",
    )

    # the Entity in whose context it was issued (null: shell/commands) - lets
    # an administrator of THAT entity manage a user who has no membership yet
    # plain id (no FK): organizations depends on useraccess, so a FK would be a cycle
    entity_id = models.UUIDField(null=True, blank=True, db_index=True)
    entity = plain_id_reference("entity_id", "django_resaas.organizations.models.entity", "Entity")

    encrypted = models.TextField(null=True, blank=True)
    expires_at = models.DateTimeField()

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "User temporary password"
        verbose_name_plural = "User temporary passwords"
        permissions = ()

    def __str__(self):
        return f"temporary password of {self.user_id}"
