from src.application.dto.ticket_dto import TicketOutput
from src.application.ports.ticket_respository import TicketRepository
from src.domain.enums.ticket_priority import TicketPriority
from src.domain.enums.ticket_status import TicketStatus


class ListTicketsUseCase:
    def __init__(self, ticket_repository: TicketRepository) -> None:
        self.ticket_repository = ticket_repository

    async def execute(
        self,
        status: TicketStatus | None = None,
        priority: TicketPriority | None = None,
        assignee_id: int | None = None,
        author_id: int | None = None,
        search: str | None = None,
    ) -> list[TicketOutput]:
        tickets = await self.ticket_repository.list(
            status=status,
            priority=priority,
            assignee_id=assignee_id,
            author_id=author_id,
            search=search,
        )

        return [
            TicketOutput(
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
            for ticket in tickets
        ]