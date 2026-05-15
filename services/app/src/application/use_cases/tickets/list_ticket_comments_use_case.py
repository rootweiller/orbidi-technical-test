from src.application.dto.comment_dto import CommentOutput
from src.application.ports.comment_repository import CommentRepository
from src.application.ports.ticket_respository import TicketRepository

from src.domain.exceptions.ticket_exceptions import TicketNotFoundError


class ListTicketCommentsUseCase:
    def __init__(
            self,
            comment_repository: CommentRepository,
            ticket_repository: TicketRepository,
    ) -> None:
        self.comment_repository = comment_repository
        self.ticket_repository = ticket_repository

    async def execute(self, ticket_id: int) -> list[CommentOutput]:
        ticket = await self.ticket_repository.get_by_id(ticket_id)

        if ticket is None:
            raise TicketNotFoundError(ticket_id)

        comments = await self.comment_repository.list_by_ticket_id(ticket_id)

        return [
            CommentOutput(
                id=comment.id or 0,
                ticket_id=comment.ticket_id,
                author_id=comment.author_id,
                body=comment.body,
                created_at=comment.created_at,
            )
            for comment in comments
        ]