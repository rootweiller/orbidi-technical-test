from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from database_layer.enums.ticket_priority_enum import TicketPriorityEnum
from database_layer.enums.ticket_status_enum import TicketStatusEnum
from database_layer.models.ticket_model import TicketModel

from src.application.ports.ticket_respository import TicketRepository
from src.domain.entities.ticket import Ticket
from src.domain.enums.ticket_priority import TicketPriority
from src.domain.enums.ticket_status import TicketStatus


class SQLAlchemyTicketRepository(TicketRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, ticket: Ticket) -> Ticket:
        model = TicketModel(
            title=ticket.title,
            description=ticket.description,
            author_id=ticket.author_id,
            assignee_id=ticket.assignee_id,
            status=TicketStatusEnum(ticket.status.value),
            priority=TicketPriorityEnum(ticket.priority.value),
        )

        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)

        return self._to_entity(model)

    async def get_by_id(self, ticket_id: int) -> Ticket | None:
        stmt = select(TicketModel).where(TicketModel.id == ticket_id)

        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_entity(model)

    async def save(self, ticket: Ticket) -> Ticket:
        stmt = select(TicketModel).where(TicketModel.id == ticket.id)

        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        if model is None:
            raise ValueError(f"Ticket with id {ticket.id} was not found.")

        model.title = ticket.title
        model.description = ticket.description
        model.author_id = ticket.author_id
        model.assignee_id = ticket.assignee_id
        model.status = TicketStatusEnum(ticket.status.value)
        model.priority = TicketPriorityEnum(ticket.priority.value)

        await self.session.flush()
        await self.session.refresh(model)

        return self._to_entity(model)

    async def list(
            self,
            status: TicketStatus | None = None,
            priority: TicketPriority | None = None,
            assignee_id: int | None = None,
            author_id: int | None = None,
            search: str | None = None,
    ) -> list[Ticket]:
        stmt = select(TicketModel)

        if status is not None:
            stmt = stmt.where(
                TicketModel.status == TicketStatusEnum(status.value),
                )

        if priority is not None:
            stmt = stmt.where(
                TicketModel.priority == TicketPriorityEnum(priority.value),
                )

        if assignee_id is not None:
            stmt = stmt.where(TicketModel.assignee_id == assignee_id)

        if author_id is not None:
            stmt = stmt.where(TicketModel.author_id == author_id)

        if search:
            search_pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    TicketModel.title.ilike(search_pattern),
                    TicketModel.description.ilike(search_pattern),
                ),
            )

        stmt = stmt.order_by(TicketModel.updated_at.desc())

        result = await self.session.execute(stmt)

        return [
            self._to_entity(model)
            for model in result.scalars().all()
        ]

    def _to_entity(self, model: TicketModel) -> Ticket:
        return Ticket(
            id=model.id,
            title=model.title,
            description=model.description,
            author_id=model.author_id,
            assignee_id=model.assignee_id,
            status=TicketStatus(model.status.value),
            priority=TicketPriority(model.priority.value),
            created_at=model.created_at,
            updated_at=model.updated_at,
        )