from src.application.dto.auth_dto import (
    AuthTokenOutput,
    AuthUserOutput,
    GoogleLoginInput,
)
from src.application.ports.google_auth_client import GoogleAuthClient
from src.application.ports.token_service import TokenService

from src.application.ports.unit_of_work import UnitOfWork
from src.application.ports.user_repository import UserRepository
from src.domain.entities.user import User


class LoginWithGoogleUseCase:
    def __init__(
            self,
            google_auth_client: GoogleAuthClient,
            token_service: TokenService,
            user_repository: UserRepository,
            unit_of_work: UnitOfWork,
    ) -> None:
        self.google_auth_client = google_auth_client
        self.token_service = token_service
        self.user_repository = user_repository
        self.unit_of_work = unit_of_work

    async def execute(self, data: GoogleLoginInput) -> AuthTokenOutput:
        google_user = await self.google_auth_client.verify_id_token(
            data.id_token,
        )

        user = await self.user_repository.get_by_google_sub(
            google_user.google_sub,
        )

        if user is None:
            user = await self.user_repository.create(
                User(
                    id=None,
                    google_sub=google_user.google_sub,
                    email=google_user.email,
                    full_name=google_user.full_name,
                    avatar_url=google_user.avatar_url,
                )
            )
            await self.unit_of_work.commit()

        access_token = self.token_service.create_access_token(
            subject=str(user.id),
            claims={
                "email": user.email,
            },
        )

        return AuthTokenOutput(
            access_token=access_token,
            token_type="bearer",
            user=AuthUserOutput(
                id=user.id or 0,
                email=user.email,
                full_name=user.full_name,
                avatar_url=user.avatar_url,
            ),
        )