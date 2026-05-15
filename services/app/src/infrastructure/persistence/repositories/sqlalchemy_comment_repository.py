from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database_layer.models.ticket_comment_model import TicketCommentModel
from src.application.ports.comment_repository import CommentRepository
from src.domain.entities.comment import Comment


class SQLAlchemyCommentRepository(CommentRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, comment: Comment) -> Comment:
        model = TicketCommentModel(
            ticket_id=comment.ticket_id,
            author_id=comment.author_id,
            body=comment.body,
        )

        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)

        return self._to_entity(model)

    async def list_by_ticket_id(self, ticket_id: int) -> list[Comment]:
        stmt = (
            select(TicketCommentModel)
            .where(TicketCommentModel.ticket_id == ticket_id)
            .order_by(TicketCommentModel.created_at.asc())
        )

        result = await self.session.execute(stmt)

        return [
            self._to_entity(model)
            for model in result.scalars().all()
        ]

    def _to_entity(self, model: TicketCommentModel) -> Comment:
        return Comment(
            id=model.id,
            ticket_id=model.ticket_id,
            author_id=model.author_id,
            body=model.body,
            created_at=model.created_at,
        )