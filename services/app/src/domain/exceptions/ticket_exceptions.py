from src.domain.exceptions.base import AppError


class TicketNotFoundError(AppError):
    status_code = 404

    def __init__(self, ticket_id: int) -> None:
        super().__init__(f"Ticket with id {ticket_id} was not found.")


class TicketForbiddenError(AppError):
    status_code = 403
    message = "You are not allowed to perform this action on this ticket."