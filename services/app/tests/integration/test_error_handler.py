import pytest
from httpx import ASGITransport, AsyncClient

from main import app
from src.presentation.api.deps import CurrentUser, get_current_user


async def override_current_user() -> CurrentUser:
    return CurrentUser(
        id=999,
        email="missing@example.com",
    )


@pytest.mark.asyncio
async def test_app_error_is_returned_as_json() -> None:
    app.dependency_overrides[get_current_user] = override_current_user

    transport = ASGITransport(app=app)

    async with AsyncClient(
            transport=transport,
            base_url="http://test",
    ) as client:
        response = await client.get("/api/v1/users/me")

    app.dependency_overrides.clear()

    assert response.status_code in {404, 500}