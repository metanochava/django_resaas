"""PUT themes/{id}/surfaces/{area}/ (ThemeAPIView.surface): the background of one
visual area, written under the same owner rules as the theme itself."""
from unittest import mock

import pytest
from rest_framework.test import APIClient

from django_resaas.settings.models.theme import Theme
from django_resaas.settings.models.theme_surface import ThemeSurface
from django_resaas.useraccess.models.user import User

pytestmark = pytest.mark.django_db

PERMISSION = "django_resaas.settings.views.theme.isPermited"
THEMES = "/api/django_resaas/themes/"
GLASS = {"background_type": "color", "background_color": "#ffffff", "background_opacity": 0.5, "backdrop_blur": 16}


@pytest.fixture
def template():
    return Theme.objects.create(name="Ocean", primary="#1E3A8A")


def _client(username, superuser=False):
    make = User.objects.create_superuser if superuser else User.objects.create_user
    user = make(username=username, email=f"{username}@surface.test", password="Pass-12345")
    client = APIClient()
    client.force_authenticate(user=user)
    return user, client


def _put(client, theme, area, body):
    return client.put(f"{THEMES}{theme.id}/surfaces/{area}/", body, format="json")


def test_a_template_is_read_only_for_a_plain_user(template):
    _, client = _client("surface-plain")

    with mock.patch(PERMISSION, return_value=False):
        response = _put(client, template, "card", GLASS)

    assert response.status_code == 403
    assert not ThemeSurface.objects.filter(theme=template).exists()


def test_root_creates_then_updates_a_template_surface(template):
    _, root = _client("surface-root", superuser=True)

    created = _put(root, template, "card", GLASS)
    assert created.status_code == 201, created.content
    assert created.json()["backdrop_blur"] == 16

    updated = _put(root, template, "card", {"backdrop_blur": 4})
    assert updated.status_code == 200, updated.content
    surface = ThemeSurface.objects.get(theme=template, area="card")
    assert (surface.backdrop_blur, surface.background_color) == (4, "#ffffff")


def test_the_owner_writes_its_own_copy(template):
    user, client = _client("surface-owner")
    copy_id = client.post(f"{THEMES}{template.id}/customize/", {"scope": "user"}, format="json").json()["id"]
    copy = Theme.objects.get(pk=copy_id)

    response = _put(client, copy, "dialog", GLASS)

    assert response.status_code == 201, response.content
    assert ThemeSurface.objects.get(theme=copy, area="dialog").theme_id == copy.id
    assert not ThemeSurface.objects.filter(theme=template, area="dialog").exists()


def test_someone_else_cannot_write_the_copy(template):
    _, owner = _client("surface-owner-b")
    copy_id = owner.post(f"{THEMES}{template.id}/customize/", {"scope": "user"}, format="json").json()["id"]
    _, stranger = _client("surface-stranger")

    # the copy is invisible to the stranger: the object lookup gives 404 (or 403 if visible)
    response = _put(stranger, Theme.objects.get(pk=copy_id), "card", GLASS)

    assert response.status_code in (403, 404)
    assert not ThemeSurface.objects.filter(theme_id=copy_id).exists()


@pytest.mark.parametrize("body", [
    {"background_color": "red;"},
    {"background_type": "hologram"},
    {"background_opacity": 3},
])
def test_invalid_background_values_are_refused(template, body):
    _, root = _client("surface-bad", superuser=True)

    response = _put(root, template, "card", body)

    assert response.status_code == 400
    assert not ThemeSurface.objects.filter(theme=template).exists()


def test_an_unknown_area_is_not_found(template):
    _, root = _client("surface-area", superuser=True)

    assert _put(root, template, "spaceship", GLASS).status_code == 404
