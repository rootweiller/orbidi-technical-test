from google.auth.transport import requests
from google.oauth2 import id_token

from src.application.ports.google_auth_client import (
    GoogleAuthClient,
    GoogleUserInfo,
)
from src.domain.exceptions.auth_exceptions import InvalidGoogleTokenError


class GoogleOAuthClient(GoogleAuthClient):
    def __init__(self, google_client_id: str) -> None:
        self.google_client_id = google_client_id

    async def verify_id_token(self, token: str) -> GoogleUserInfo:
        try:
            payload = id_token.verify_oauth2_token(
                token,
                requests.Request(),
                self.google_client_id,
            )
        except ValueError as exc:
            raise InvalidGoogleTokenError() from exc

        google_sub = payload.get("sub")
        email = payload.get("email")
        full_name = payload.get("name")
        avatar_url = payload.get("picture")

        if not google_sub or not email:
            raise InvalidGoogleTokenError()

        return GoogleUserInfo(
            google_sub=google_sub,
            email=email,
            full_name=full_name or email,
            avatar_url=avatar_url,
        )