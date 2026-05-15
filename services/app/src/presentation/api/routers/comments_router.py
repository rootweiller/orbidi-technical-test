from fastapi import APIRouter, Depends, status

from src.container import Container
from src.presentation.api.deps import CurrentUser, get_current_user, get_app_container
from src.presentation.schemas.user_schema import UserResponse

router = APIRouter()


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
)
async def get_me(
        current_user: CurrentUser = Depends(get_current_user),
        container: Container = Depends(get_app_container),
) -> UserResponse:
    use_case = container.get_current_user_use_case()

    user = await use_case.execute(current_user.id)

    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        avatar_url=user.avatar_url,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.get(
    "",
    response_model=list[UserResponse],
    status_code=status.HTTP_200_OK,
)
async def list_users(
        container: Container = Depends(get_app_container),
) -> list[UserResponse]:
    use_case = container.list_users_use_case()

    users = await use_case.execute()

    return [
        UserResponse(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            avatar_url=user.avatar_url,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )
        for user in users
    ]