from src.application.use_cases.attachmnts.delete_attacment_use_case import DeleteAttachmentUseCase
from src.application.use_cases.attachmnts.download_attachment_use_case import DownloadAttachmentUseCase
from src.application.use_cases.attachmnts.list_ticket_attachments_use_case import ListTicketAttachmentsUseCase
from src.application.use_cases.attachmnts.upload_attachment_use_case import UploadAttachmentUseCase
from src.application.use_cases.notifications.get_unread_count_use_case import (
    GetUnreadCountUseCase,
)
from src.application.use_cases.notifications.list_notifications_use_case import (
    ListNotificationsUseCase,
)
from src.application.use_cases.notifications.mark_all_notifications_as_read_use_case import (
    MarkAllNotificationsAsReadUseCase,
)
from src.application.use_cases.notifications.mark_notification_as_read_use_case import (
    MarkNotificationAsReadUseCase,
)
from src.application.use_cases.tickets.add_ticket_comment_use_case import AddTicketCommentUseCase
from src.application.use_cases.tickets.create_ticket_use_case import (
    CreateTicketUseCase,
)
from src.application.use_cases.tickets.list_ticket_comments_use_case import ListTicketCommentsUseCase
from src.application.use_cases.tickets.list_tickets_use_case import (
    ListTicketsUseCase,
)
from src.application.use_cases.tickets.reassing_ticket_use_case import ReassignTicketUseCase

from src.application.use_cases.tickets.update_ticket_status_use_case import (
    UpdateTicketStatusUseCase,
)
from src.application.use_cases.users.get_current_use_case import (
    GetCurrentUserUseCase,
)
from src.application.use_cases.users.list_users_use_case import (
    ListUsersUseCase,
)
from tests.fakes import (
    FakeAttachmentRepository,
    FakeCommentRepository,
    FakeNotificationPublisher,
    FakeNotificationRepository,
    FakeStorageService,
    FakeTicketRepository,
    FakeUnitOfWork,
    FakeUserRepository,
)


class TestContainer:
    def __init__(self) -> None:
        self.unit_of_work_instance = FakeUnitOfWork()
        self.user_repository_instance = FakeUserRepository()
        self.ticket_repository_instance = FakeTicketRepository()
        self.comment_repository_instance = FakeCommentRepository()
        self.attachment_repository_instance = FakeAttachmentRepository()
        self.notification_repository_instance = FakeNotificationRepository()
        self.notification_publisher_instance = FakeNotificationPublisher()
        self.storage_service_instance = FakeStorageService()

    def unit_of_work(self) -> FakeUnitOfWork:
        return self.unit_of_work_instance

    def user_repository(self) -> FakeUserRepository:
        return self.user_repository_instance

    def ticket_repository(self) -> FakeTicketRepository:
        return self.ticket_repository_instance

    def comment_repository(self) -> FakeCommentRepository:
        return self.comment_repository_instance

    def attachment_repository(self) -> FakeAttachmentRepository:
        return self.attachment_repository_instance

    def notification_repository(self) -> FakeNotificationRepository:
        return self.notification_repository_instance

    def notification_publisher(self) -> FakeNotificationPublisher:
        return self.notification_publisher_instance

    def storage_service(self) -> FakeStorageService:
        return self.storage_service_instance

    def get_current_user_use_case(self) -> GetCurrentUserUseCase:
        return GetCurrentUserUseCase(
            user_repository=self.user_repository(),
        )

    def list_users_use_case(self) -> ListUsersUseCase:
        return ListUsersUseCase(
            user_repository=self.user_repository(),
        )

    def create_ticket_use_case(self) -> CreateTicketUseCase:
        return CreateTicketUseCase(
            ticket_repository=self.ticket_repository(),
            user_repository=self.user_repository(),
            unit_of_work=self.unit_of_work(),
        )

    def list_tickets_use_case(self) -> ListTicketsUseCase:
        return ListTicketsUseCase(
            ticket_repository=self.ticket_repository(),
        )

    def update_ticket_status_use_case(self) -> UpdateTicketStatusUseCase:
        return UpdateTicketStatusUseCase(
            ticket_repository=self.ticket_repository(),
            notification_repository=self.notification_repository(),
            notification_publisher=self.notification_publisher(),
            unit_of_work=self.unit_of_work(),
        )

    def reassign_ticket_use_case(self) -> ReassignTicketUseCase:
        return ReassignTicketUseCase(
            ticket_repository=self.ticket_repository(),
            user_repository=self.user_repository(),
            notification_repository=self.notification_repository(),
            notification_publisher=self.notification_publisher(),
            unit_of_work=self.unit_of_work(),
        )

    def list_ticket_comments_use_case(self) -> ListTicketCommentsUseCase:
        return ListTicketCommentsUseCase(
            comment_repository=self.comment_repository(),
            ticket_repository=self.ticket_repository(),
        )

    def add_ticket_comment_use_case(self) -> AddTicketCommentUseCase:
        return AddTicketCommentUseCase(
            comment_repository=self.comment_repository(),
            ticket_repository=self.ticket_repository(),
            user_repository=self.user_repository(),
            notification_repository=self.notification_repository(),
            notification_publisher=self.notification_publisher(),
            unit_of_work=self.unit_of_work(),
        )

    def list_ticket_attachments_use_case(
            self,
    ) -> ListTicketAttachmentsUseCase:
        return ListTicketAttachmentsUseCase(
            attachment_repository=self.attachment_repository(),
            ticket_repository=self.ticket_repository(),
        )

    def upload_attachment_use_case(self) -> UploadAttachmentUseCase:
        return UploadAttachmentUseCase(
            attachment_repository=self.attachment_repository(),
            ticket_repository=self.ticket_repository(),
            user_repository=self.user_repository(),
            storage_service=self.storage_service(),
            unit_of_work=self.unit_of_work(),
            max_attachment_size_mb=10,
        )

    def download_attachment_use_case(self) -> DownloadAttachmentUseCase:
        return DownloadAttachmentUseCase(
            attachment_repository=self.attachment_repository(),
            storage_service=self.storage_service(),
        )

    def delete_attachment_use_case(self) -> DeleteAttachmentUseCase:
        return DeleteAttachmentUseCase(
            attachment_repository=self.attachment_repository(),
            storage_service=self.storage_service(),
            unit_of_work=self.unit_of_work(),
        )

    def list_notifications_use_case(self) -> ListNotificationsUseCase:
        return ListNotificationsUseCase(
            notification_repository=self.notification_repository(),
        )

    def get_unread_count_use_case(self) -> GetUnreadCountUseCase:
        return GetUnreadCountUseCase(
            notification_repository=self.notification_repository(),
        )

    def mark_notification_as_read_use_case(
            self,
    ) -> MarkNotificationAsReadUseCase:
        return MarkNotificationAsReadUseCase(
            notification_repository=self.notification_repository(),
            unit_of_work=self.unit_of_work(),
        )

    def mark_all_notifications_as_read_use_case(
            self,
    ) -> MarkAllNotificationsAsReadUseCase:
        return MarkAllNotificationsAsReadUseCase(
            notification_repository=self.notification_repository(),
            unit_of_work=self.unit_of_work(),
        )