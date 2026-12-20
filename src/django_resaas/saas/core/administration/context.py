"""Django Admin context for ReSaaS (Phase 3 of the admin integration).

Reuses the existing authorization rule of ResaasContextService.validate_entity
(superuser; Entity.admins; active EntityUser). Nothing here grants access by
itself and nothing here is wired to the Django Admin yet.

- ROOT: global profile (superuser). May select any Entity, stored in the
  Django session and validated on every read. The selection never restricts
  ROOT's global privileges.
- ADMIN: an Entity admin or active member. The Entity comes from real
  associations, never from a browser-supplied entity_id; a session value is
  only accepted when it is one of those associations.
"""
from django.core.exceptions import PermissionDenied, ValidationError
from rest_framework.exceptions import PermissionDenied as DRFPermissionDenied
from rest_framework.exceptions import ValidationError as DRFValidationError

from django_resaas.organizations.models.entity import Entity
from django_resaas.organizations.models.entity_user import EntityUser
from django_resaas.saas.core.tenant.context import ResaasContextService

SESSION_KEY = "resaas_admin_entity_id"

PROFILE_ROOT = "ROOT"
PROFILE_ADMIN = "ADMIN"


def resolve_profile(user):
    """ROOT for superusers, ADMIN for Entity admins or members, else None."""
    if not user or not user.is_authenticated:
        return None
    if user.is_superuser:
        return PROFILE_ROOT
    if Entity.objects.filter(admins=user).exists() or EntityUser.objects.filter(
        user=user, deleted_at__isnull=True
    ).exists():
        return PROFILE_ADMIN
    return None


def admin_entities(user):
    """Entities this user may select in the admin (ROOT: all)."""
    profile = resolve_profile(user)
    if profile == PROFILE_ROOT:
        return Entity.objects.all().order_by("name")
    if profile == PROFILE_ADMIN:
        ids = set(Entity.objects.filter(admins=user).values_list("id", flat=True))
        ids |= set(
            EntityUser.objects.filter(user=user, deleted_at__isnull=True)
            .values_list("entity_id", flat=True)
        )
        return Entity.objects.filter(id__in=ids).order_by("name")
    return Entity.objects.none()


def _validate_entity(user, entity_id):
    """ResaasContextService raises DRF exceptions; the admin uses Django's."""
    try:
        return ResaasContextService.validate_entity(user, entity_id)
    except DRFPermissionDenied as exc:
        raise PermissionDenied(str(exc)) from exc
    except DRFValidationError as exc:
        raise ValidationError(exc.detail) from exc


def set_selected_entity(request, entity_id):
    """Validate and store the Entity chosen in the admin session."""
    entity = _validate_entity(request.user, entity_id)
    request.session[SESSION_KEY] = str(entity.id)
    return entity


def clear_selected_entity(request):
    request.session.pop(SESSION_KEY, None)


def current_entity(request):
    """The Entity of the admin context, or None. Re-validated on every call."""
    user = request.user
    profile = resolve_profile(user)
    if profile is None:
        raise PermissionDenied("No ReSaaS admin profile for this user.")

    session_id = request.session.get(SESSION_KEY)

    if profile == PROFILE_ROOT:
        if not session_id:
            return None
        try:
            return _validate_entity(user, session_id)
        except (ValidationError, PermissionDenied):
            request.session.pop(SESSION_KEY, None)
            return None

    # ADMIN: the session value only counts if it is one of the user's associations
    allowed = admin_entities(user)
    if session_id and allowed.filter(id=session_id).exists():
        return allowed.get(id=session_id)
    return allowed.first()
