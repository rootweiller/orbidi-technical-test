from collections.abc import AsyncGenerator
from dataclasses import dataclass

from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from src.container import Container
from src.domain.exceptions.auth_exceptions import InvalidAccessTokenError
from src.infrastructure.persistence.session import get_session_factory


security = HTTPBearer()


@dataclass(frozen=True, slots=True)
class CurrentUser:
    id: int
    email: str


async def get_app_container() -> AsyncGenerator[Container, None]:
    session_factory = get_session_factory()

    async with session_factory() as session:
        yield Container(session=session)


async def get_current_user(
        credentials: HTTPAuthorizationCredentials = Depends(security),
        container: Container = Depends(get_app_container),
) -> CurrentUser:
    token_service = container.token_service()

    payload = token_service.decode_access_token(credentials.credentials)

    user_id = payload.get("sub")
    email = payload.get("email")

    if not user_id or not email:
        raise InvalidAccessTokenError()

    return CurrentUser(
        id=int(user_id),
        email=str(email),
    )


async def get_app_container() -> AsyncGenerator[Container, None]:
    session_factory = get_session_factory()

    async with session_factory() as session:
        yield Container(session=session)