"""Schema / relations security (Phase 2): credential models are never listed or
described, the schema of a model needs a permission in the current context
(the native superuser passes), and the group picker lists only the current
Entity's groups."""
import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from rest_framework_simplejwt.tokens import AccessToken

from django_resaas.organizations.models.entity import Entity
from django_resaas.organizations.models.entity_group import EntityGroup
from django_resaas.organizations.models.entity_user import EntityUser
from django_resaas.organizations.models.entity_type import EntityType
from django_resaas.saas.core.tenant.context import ResaasContextService

pytestmark = pytest.mark.django_db

RELATIONS = "/api/django_resaas/relations/"
BRANCH_SCHEMA = "/api/django_resaas/resaasapps/organizations/branch/schema/"
CREDENTIAL_SCHEMA = "/api/django_resaas/resaasapps/sessions/session/schema/"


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


def _client(user, entity_id=None):
    # The API is JWT-only (no session auth in production): send a Bearer token.
    client = Client(HTTP_HOST="testserver")
    headers = {
        "HTTP_ACCEPT": "application/json",
        "HTTP_AUTHORIZATION": f"Bearer {AccessToken.for_user(user)}",
    }
    if entity_id:
        issued = ResaasContextService.issue(user, entity_id)
        headers["HTTP_X_RESAAS_CONTEXT"] = issued["token"] if isinstance(issued, dict) else issued
    return client, headers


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


@pytest.fixture
def groups(entities):
    from django_resaas.saas.models.group import Group

    alpha, beta = entities
    alpha_group = Group.objects.create(name="sec-alpha-group")
    beta_group = Group.objects.create(name="sec-beta-group")
    EntityGroup.objects.create(entity=alpha, group=alpha_group)
    EntityGroup.objects.create(entity=beta, group=beta_group)
    return alpha_group, beta_group


@pytest.mark.parametrize("model", ["sessions.Session", "authtoken.Token", "useraccess.UserTwoFactor"])
def test_credential_models_are_never_listed(model, entities):
    superuser = _user("sec_root_relations", superuser=True)
    client, headers = _client(superuser, entities[0].id)

    response = client.get(RELATIONS, {"model": model}, **headers)

    assert response.status_code == 404


def test_credential_model_schema_is_never_described(entities):
    superuser = _user("sec_root_schema", superuser=True)
    client, headers = _client(superuser)

    response = client.get(CREDENTIAL_SCHEMA, **headers)

    assert response.status_code in (400, 404)


def test_group_picker_lists_only_current_entity_groups(entities, groups):
    alpha, _ = entities
    alpha_group, beta_group = groups
    superuser = _user("sec_root_groups", superuser=True)
    client, headers = _client(superuser, alpha.id)

    response = client.get(RELATIONS, {"model": "django_resaas.Group"}, **headers)

    assert response.status_code == 200
    ids = {row["id"] for row in response.json()}
    assert str(alpha_group.id) in ids
    assert str(beta_group.id) not in ids


def test_group_picker_without_context_lists_nothing(groups):
    superuser = _user("sec_root_nocontext", superuser=True)
    client, headers = _client(superuser)

    response = client.get(RELATIONS, {"model": "django_resaas.Group"}, **headers)

    assert response.status_code == 200
    assert response.json() == []


def test_schema_needs_permission_for_plain_user(entities):
    plain = _user("sec_plain_schema")
    client, headers = _client(plain)

    response = client.get(BRANCH_SCHEMA, **headers)

    assert response.status_code == 403


def test_schema_is_open_to_superuser_without_context(entities):
    superuser = _user("sec_root_branch", superuser=True)
    client, headers = _client(superuser)

    response = client.get(BRANCH_SCHEMA, **headers)

    assert response.status_code == 200


def test_schema_allowed_with_permission_in_context(entities):
    from django.contrib.contenttypes.models import ContentType
    from django.contrib.auth.models import Permission
    from django_resaas.organizations.models.branch import Branch
    from django_resaas.organizations.models.branch_user import BranchUser
    from django_resaas.organizations.models.branch_user_group import BranchUserGroup
    from django_resaas.saas.models.group import Group

    alpha, _ = entities
    branch = Branch.objects.create(name="sec-branch", entity=alpha)
    perm, _ = Permission.objects.get_or_create(
        codename="view_branch",
        content_type=ContentType.objects.get_for_model(Branch),
        defaults={"name": "view branch"},
    )
    group = Group.objects.create(name="sec-viewers")
    group.permissions.add(perm)
    EntityGroup.objects.create(entity=alpha, group=group)

    user = _user("sec_viewer")
    EntityUser.objects.create(entity=alpha, user=user)
    BranchUser.objects.create(branch=branch, user=user)
    BranchUserGroup.objects.create(branch=branch, user=user, group=group, state="Active")

    issued = ResaasContextService.issue(user, alpha.id, branch_id=branch.id, group_id=group.id)
    token = issued["token"] if isinstance(issued, dict) else issued
    client = Client(HTTP_HOST="testserver")
    headers = {
        "HTTP_ACCEPT": "application/json",
        "HTTP_AUTHORIZATION": f"Bearer {AccessToken.for_user(user)}",
        "HTTP_X_RESAAS_CONTEXT": token,
    }

    response = client.get(BRANCH_SCHEMA, **headers)

    assert response.status_code == 200


def test_person_cannot_link_user_of_another_entity(entities):
    from django_resaas.useraccess.serializers.person import PersonSerializer
    from rest_framework import serializers as drf_serializers

    alpha, beta = entities
    member = _user("sec_member_alpha")
    outsider = _user("sec_outsider_beta")
    EntityUser.objects.create(entity=alpha, user=member)
    EntityUser.objects.create(entity=beta, user=outsider)

    class _Request:
        def __init__(self, user, entity_id):
            self.user = user
            self.entity_id = entity_id

    serializer = PersonSerializer(context={"request": _Request(member, alpha.id)})

    with pytest.raises(drf_serializers.ValidationError):
        serializer.validate({"user": outsider})

    assert serializer.validate({"user": member}) == {"user": member}
