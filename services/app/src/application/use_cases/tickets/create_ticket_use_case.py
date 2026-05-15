from src.application.dto.ticket_dto import CreateTicketInput, TicketOutput
from src.application.ports.ticket_respository import TicketRepository
from src.application.ports.unit_of_work import UnitOfWork
from src.application.ports.user_repository import UserRepository
from src.domain.entities.ticket import Ticket
from src.domain.enums.ticket_status import TicketStatus
from src.domain.exceptions.user_exceptions import UserNotFoundError


class CreateTicketUseCase:
    def __init__(
        self,
        ticket_repository: TicketRepository,
        user_repository: UserRepository,
        unit_of_work: UnitOfWork,
    ) -> None:
        self.ticket_repository = ticket_repository
        self.user_repository = user_repository
        self.unit_of_work = unit_of_work

    async def execute(self, data: CreateTicketInput) -> TicketOutput:
        author = await self.user_repository.get_by_id(data.author_id)

        if author is None:
            raise UserNotFoundError(data.author_id)

        if data.assignee_id is not None:
            assignee = await self.user_repository.get_by_id(data.assignee_id)

            if assignee is None:
                raise UserNotFoundError(data.assignee_id)

        ticket = Ticket(
            id=None,
            title=data.title,
            description=data.description,
            author_id=data.author_id,
            assignee_id=data.assignee_id,
            status=TicketStatus.OPEN,
            priority=data.priority,
        )

        created_ticket = await self.ticket_repository.create(ticket)
        await self.unit_of_work.commit()

        return TicketOutput(
            id=created_ticket.id or 0,
            title=created_ticket.title,
            description=created_ticket.description,
            author_id=created_ticket.author_id,
            assignee_id=created_ticket.assignee_id,
            status=created_ticket.status,
            priority=created_ticket.priority,
            created_at=created_ticket.created_at,
            updated_at=created_ticket.updated_at,
        )