from fastapi import APIRouter, Depends, status

from src.container import Container as AppContainer
from src.application.dto.auth_dto import GoogleLoginInput
from src.presentation.api.deps import get_app_container
from src.presentation.schemas.auth_schema import AuthTokenResponse, GoogleLoginRequest, AuthUserResponse

router = APIRouter()


@router.post(
    "/google",
    response_model=AuthTokenResponse,
    status_code=status.HTTP_200_OK,
)
async def login_with_google(
        payload: GoogleLoginRequest,
        container: AppContainer = Depends(get_app_container),
) -> AuthTokenResponse:
    use_case = container.login_with_google_use_case()

    result = await use_case.execute(
        GoogleLoginInput(id_token=payload.id_token),
    )

    return AuthTokenResponse(
        access_token=result.access_token,
        token_type=result.token_type,
        user=AuthUserResponse(
            id=result.user.id,
            email=result.user.email,
            full_name=result.user.full_name,
            avatar_url=result.user.avatar_url,
        ),
    )