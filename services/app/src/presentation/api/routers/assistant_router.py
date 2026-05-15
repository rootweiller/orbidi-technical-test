from fastapi import APIRouter, Depends, status

from src.application.dto.assistant_dto import AssistantChatInput
from src.container import Container as AppContainer
from src.presentation.api.deps import (
    CurrentUser,
    get_app_container,
    get_current_user,
)
from src.presentation.schemas.assistant_schema import (
    AssistantChatRequest,
    AssistantChatResponse,
    AssistantOperationResponse,
)

router = APIRouter()


@router.post(
    "/chat",
    response_model=AssistantChatResponse,
    status_code=status.HTTP_200_OK,
)
async def chat_with_assistant(
        payload: AssistantChatRequest,
        current_user: CurrentUser = Depends(get_current_user),
        container: AppContainer = Depends(get_app_container),
) -> AssistantChatResponse:
    use_case = container.chat_with_assistant_use_case()

    result = await use_case.execute(
        AssistantChatInput(
            user_id=current_user.id,
            message=payload.message,
        )
    )

    return AssistantChatResponse(
        answer=result.answer,
        operations=[
            AssistantOperationResponse(
                operation=operation.operation,
                status=operation.status,
                details=operation.details,
            )
            for operation in result.operations
        ],
    )