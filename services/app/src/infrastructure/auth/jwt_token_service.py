from datetime import datetime, timedelta, timezone
from typing import Any

from jose import JWTError, jwt

from src.application.ports.token_service import TokenService
from src.domain.exceptions.auth_exceptions import InvalidAccessTokenError


class JWTTokenService(TokenService):
    def __init__(
        self,
        secret_key: str,
        algorithm: str,
        expiration_minutes: int,
    ) -> None:
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.expiration_minutes = expiration_minutes

    def create_access_token(
            self,
            subject: str,
            claims: dict[str, Any] | None = None,
    ) -> str:
        now = datetime.now(timezone.utc)

        payload: dict[str, Any] = {
            "sub": subject,
            "iat": now,
            "exp": now + timedelta(minutes=self.expiration_minutes),
        }

        if claims:
            payload.update(claims)

        return jwt.encode(
            payload,
            self.secret_key,
            algorithm=self.algorithm,
        )

    def decode_access_token(self, token: str) -> dict[str, Any]:
        try:
            return jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm],
            )
        except JWTError as exc:
            raise InvalidAccessTokenError() from exc