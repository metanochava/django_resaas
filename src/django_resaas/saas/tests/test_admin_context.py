"""Admin context (Phase 3): ROOT global selection and ADMIN Entity association."""
import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError

from django_resaas.organizations.models.entity import Entity
from django_resaas.organizations.models.entity_type import EntityType
from django_resaas.organizations.models.entity_user import EntityUser
from django_resaas.saas.core.administration import context as admin_ctx

pytestmark = pytest.mark.django_db


class _Request:
    def __init__(self, user):
        self.user = user
        self.session = {}


def _user(username, superuser=False):
    user = get_user_model().objects.create_user(
        username=username,
        email=f"{username}@example.com",
        password="x-Pass-123",
    )
    if superuser:
        user.is_superuser = True
        user.save(update_fields=["is_superuser"])
    return user


@pytest.fixture
def saas_type():
    entity_type, _ = EntityType.objects.get_or_create(name="SaaS", defaults={"state": "Active"})
    Entity.objects.filter(entity_type=entity_type).delete()
    return entity_type


@pytest.fixture
def entities(saas_type):
    return (
        Entity.objects.create(name="Alpha", entity_type=saas_type),
        Entity.objects.create(name="Beta", entity_type=saas_type),
    )


def test_superuser_is_root_and_can_select_any_entity(entities):
    alpha, beta = entities
    root = _user("root_ctx", superuser=True)
    req = _Request(root)

    assert admin_ctx.resolve_profile(root) == admin_ctx.PROFILE_ROOT
    assert set(admin_ctx.admin_entities(root)) >= {alpha, beta}

    admin_ctx.set_selected_entity(req, beta.id)
    assert admin_ctx.current_entity(req) == beta

    admin_ctx.set_selected_entity(req, alpha.id)
    assert admin_ctx.current_entity(req) == alpha


def test_root_without_selection_has_no_entity_context(entities):
    root = _user("root_none", superuser=True)
    assert admin_ctx.current_entity(_Request(root)) is None


def test_entity_admin_is_admin_limited_to_own_entity(entities):
    alpha, beta = entities
    user = _user("admin_ctx")
    alpha.admins.add(user)
    req = _Request(user)

    assert admin_ctx.resolve_profile(user) == admin_ctx.PROFILE_ADMIN
    assert list(admin_ctx.admin_entities(user)) == [alpha]
    assert admin_ctx.current_entity(req) == alpha


def test_admin_cannot_select_another_entity(entities):
    alpha, beta = entities
    user = _user("admin_block")
    alpha.admins.add(user)
    req = _Request(user)

    with pytest.raises((PermissionDenied, ValidationError)):
        admin_ctx.set_selected_entity(req, beta.id)


def test_admin_session_tampering_is_ignored(entities):
    alpha, beta = entities
    user = _user("admin_tamper")
    alpha.admins.add(user)
    req = _Request(user)
    req.session[admin_ctx.SESSION_KEY] = str(beta.id)

    assert admin_ctx.current_entity(req) == alpha


def test_member_via_entityuser_is_admin_of_that_entity(entities):
    alpha, beta = entities
    user = _user("member_ctx")
    EntityUser.objects.create(entity=alpha, user=user)

    assert admin_ctx.resolve_profile(user) == admin_ctx.PROFILE_ADMIN
    assert list(admin_ctx.admin_entities(user)) == [alpha]


def test_user_without_association_has_no_admin_profile(entities):
    user = _user("nobody_ctx")
    assert admin_ctx.resolve_profile(user) is None
    assert not admin_ctx.admin_entities(user).exists()
    with pytest.raises(PermissionDenied):
        admin_ctx.current_entity(_Request(user))
