from fastapi import APIRouter, Depends, status

from src.container import Container
from src.application.dto.comment_dto import CreateCommentInput
from src.presentation.api.deps import get_app_container, CurrentUser, get_current_user
from src.presentation.schemas.comment_schema import CommentResponse, CreateCommentRequest

router = APIRouter()


@router.get(
    "/{ticket_id}/comments",
    response_model=list[CommentResponse],
    status_code=status.HTTP_200_OK,
)
async def list_ticket_comments(
        ticket_id: int,
        container: Container = Depends(get_app_container),
) -> list[CommentResponse]:
    use_case = container.list_ticket_comments_use_case()

    comments = await use_case.execute(ticket_id=ticket_id)

    return [
        CommentResponse(
            id=comment.id,
            ticket_id=comment.ticket_id,
            author_id=comment.author_id,
            body=comment.body,
            created_at=comment.created_at,
        )
        for comment in comments
    ]


@router.post(
    "/{ticket_id}/comments",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_ticket_comment(
        ticket_id: int,
        payload: CreateCommentRequest,
        current_user: CurrentUser = Depends(get_current_user),
        container: Container = Depends(get_app_container),
) -> CommentResponse:
    use_case = container.add_ticket_comment_use_case()

    comment = await use_case.execute(
        CreateCommentInput(
            ticket_id=ticket_id,
            author_id=current_user.id,
            body=payload.body,
        )
    )

    return CommentResponse(
        id=comment.id,
        ticket_id=comment.ticket_id,
        author_id=comment.author_id,
        body=comment.body,
        created_at=comment.created_at,
    )