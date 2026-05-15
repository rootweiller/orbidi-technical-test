import pytest
from httpx import ASGITransport, AsyncClient

from main import app
from src.presentation.api.deps import (
    CurrentUser,
    get_app_container,
    get_current_user,
)
from tests.test_container import TestContainer


async def override_current_user() -> CurrentUser:
    return CurrentUser(id=1, email="demo@example.com")


@pytest.mark.asyncio
async def test_create_ticket_api_success() -> None:
    test_container = TestContainer()

    user = await test_container.user_repository().create_user_for_test()

    async def override_container():
        yield test_container

    app.dependency_overrides[get_current_user] = override_current_user
    app.dependency_overrides[get_app_container] = override_container

    transport = ASGITransport(app=app)

    async with AsyncClient(
            transport=transport,
            base_url="http://test",
    ) as client:
        response = await client.post(
            "/api/v1/tickets",
            json={
                "title": "Login fails",
                "description": "Google login does not work",
                "priority": "HIGH",
                "assignee_id": None,
            },
        )

    app.dependency_overrides.clear()

    assert response.status_code == 201