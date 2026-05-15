from dataclasses import asdict

from fastapi import APIRouter, Depends, Query, status

from src.application.dto.ticket_dto import CreateTicketInput
from src.container import Container as AppContainer
from src.domain.enums.ticket_priority import TicketPriority
from src.domain.enums.ticket_status import TicketStatus
from src.presentation.api.deps import (
    CurrentUser,
    get_app_container,
    get_current_user,
)
from src.presentation.schemas.ticket_schema import (
    CreateTicketRequest,
    TicketResponse,
    UpdateTicketStatusRequest,
)

router = APIRouter()


@router.post(
    "",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_ticket(
        payload: CreateTicketRequest,
        current_user: CurrentUser = Depends(get_current_user),
        container: AppContainer = Depends(get_app_container),
) -> TicketResponse:
    use_case = container.create_ticket_use_case()

    ticket = await use_case.execute(
        CreateTicketInput(
            title=payload.title,
            description=payload.description,
            priority=payload.priority,
            assignee_id=payload.assignee_id,
            author_id=current_user.id,
        )
    )

    return TicketResponse(**asdict(ticket))


@router.get("", response_model=list[TicketResponse])
async def list_tickets(
        status_filter: TicketStatus | None = Query(default=None, alias="status"),
        priority: TicketPriority | None = None,
        assignee_id: int | None = None,
        author_id: int | None = None,
        search: str | None = None,
        container: AppContainer = Depends(get_app_container),
) -> list[TicketResponse]:
    use_case = container.list_tickets_use_case()

    tickets = await use_case.execute(
        status=status_filter,
        priority=priority,
        assignee_id=assignee_id,
        author_id=author_id,
        search=search,
    )

    return [TicketResponse(**asdict(ticket)) for ticket in tickets]


@router.patch("/{ticket_id}/status", status_code=status.HTTP_204_NO_CONTENT)
async def update_ticket_status(
        ticket_id: int,
        payload: UpdateTicketStatusRequest,
        current_user: CurrentUser = Depends(get_current_user),
        container: AppContainer = Depends(get_app_container),
) -> None:
    use_case = container.update_ticket_status_use_case()

    await use_case.execute(
        ticket_id=ticket_id,
        new_status=payload.status,
        actor_id=current_user.id,
    )