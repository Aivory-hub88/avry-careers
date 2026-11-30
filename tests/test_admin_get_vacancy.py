"""The admin editor loads one vacancy before editing it."""

from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest

from app.auth import require_admin
from app.models.vacancy import VacancyStatus
from tests.test_vacancies import _make_vacancy, client  # noqa: F401


@pytest.fixture
def as_admin(client):
    client.app.dependency_overrides[require_admin] = lambda: {"account_type": "admin"}
    yield client
    client.app.dependency_overrides.clear()


def test_returns_a_draft_to_an_admin(as_admin):
    vacancy = _make_vacancy(status=VacancyStatus.draft, title="Draft role")
    with patch("app.routes.admin.get_vacancy_by_id", new_callable=AsyncMock, return_value=vacancy):
        response = as_admin.get(f"/api/admin/vacancies/{vacancy.id}")

    assert response.status_code == 200
    assert response.json()["title"] == "Draft role"
    assert response.json()["description"]


def test_unknown_id_is_404(as_admin):
    with patch("app.routes.admin.get_vacancy_by_id", new_callable=AsyncMock, return_value=None):
        assert as_admin.get(f"/api/admin/vacancies/{uuid4()}").status_code == 404


def test_needs_a_signed_in_admin(client):
    with patch("app.routes.admin.get_vacancy_by_id", new_callable=AsyncMock) as lookup:
        response = client.get(f"/api/admin/vacancies/{uuid4()}")

    assert response.status_code in (401, 403)
    lookup.assert_not_awaited()
