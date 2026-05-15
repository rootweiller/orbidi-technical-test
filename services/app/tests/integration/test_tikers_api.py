import pytest
from httpx import ASGITransport, AsyncClient

from main import app
from src.presentation.api.deps import CurrentUser, get_current_user


async def override_current_user() -> CurrentUser:
    return CurrentUser(
        id=1,
        email="demo@example.com",
    )


@pytest.mark.asyncio
async def test_create_ticket_requires_valid_payload() -> None:
    app.dependency_overrides[get_current_user] = override_current_user

    transport = ASGITransport(app=app)

    async with AsyncClient(
            transport=transport,
            base_url="http://test",
    ) as client:
        response = await client.post(
            "/api/v1/tickets",
            json={
                "title": "ab",
                "description": "Invalid",
                "priority": "HIGH",
            },
        )

    app.dependency_overrides.clear()

    assert response.status_code == 422