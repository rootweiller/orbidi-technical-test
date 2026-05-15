from src.application.dto.ticket_dto import TicketOutput
from src.application.ports.ticket_respository import TicketRepository

from src.domain.exceptions.ticket_exceptions import TicketNotFoundError


class GetTicketDetailUseCase:
    def __init__(self, ticket_repository: TicketRepository) -> None:
        self.ticket_repository = ticket_repository

    async def execute(self, ticket_id: int) -> TicketOutput:
        ticket = await self.ticket_repository.get_by_id(ticket_id)

        if ticket is None:
            raise TicketNotFoundError(ticket_id)

        return TicketOutput(
            id=ticket.id or 0,
            title=ticket.title,
            description=ticket.description,
            author_id=ticket.author_id,
            assignee_id=ticket.assignee_id,
            status=ticket.status,
            priority=ticket.priority,
            created_at=ticket.created_at,
            updated_at=ticket.updated_at,
        )