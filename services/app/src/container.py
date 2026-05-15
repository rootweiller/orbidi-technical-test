from sqlalchemy.ext.asyncio import AsyncSession

from src.application.ports.storage_service import StorageService
from src.application.use_cases.assistant.chat_with_assitant_use_case import ChatWithAssistantUseCase
from src.application.use_cases.attachmnts.delete_attacment_use_case import DeleteAttachmentUseCase
from src.application.use_cases.attachmnts.download_attachment_use_case import DownloadAttachmentUseCase
from src.application.use_cases.attachmnts.list_ticket_attachments_use_case import ListTicketAttachmentsUseCase
from src.application.use_cases.attachmnts.upload_attachment_use_case import UploadAttachmentUseCase
from src.application.use_cases.auth.login_with_google_use_case import LoginWithGoogleUseCase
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
from src.infrastructure.ai.openai_assistant_client import OpenAITicketAssistantClient
from src.infrastructure.auth.google_auth_client import GoogleOAuthClient
from src.infrastructure.auth.jwt_token_service import JWTTokenService
from src.infrastructure.notifications.local_notification_publisher import (
    LocalNotificationPublisher,
)
from src.application.use_cases.attachmnts.list_ticket_attachments_use_case import (
    ListTicketAttachmentsUseCase,
)
from src.infrastructure.persistence.repositories import SQLAlchemyAttachmentRepository, SQLAlchemyCommentRepository
from src.infrastructure.persistence.repositories.sqlalchemy_notification_repository import (
    SQLAlchemyNotificationRepository,
)
from src.infrastructure.persistence.repositories.sqlalchemy_ticket_repository import (
    SQLAlchemyTicketRepository,
)
from src.infrastructure.persistence.repositories.sqlalchemy_user_repository import (
    SQLAlchemyUserRepository,
)
from src.infrastructure.persistence.unit_of_work import SQLAlchemyUnitOfWork
from src.infrastructure.storage.local_storage_service import LocalStorageService
from src.settings import get_settings


class Container:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.settings = get_settings()

    def google_auth_client(self) -> GoogleOAuthClient:
        return GoogleOAuthClient(
            google_client_id=self.settings.google_client_id,
        )

    def login_with_google_use_case(self) -> LoginWithGoogleUseCase:
        return LoginWithGoogleUseCase(
            google_auth_client=self.google_auth_client(),
            token_service=self.token_service(),
            user_repository=self.user_repository(),
            unit_of_work=self.unit_of_work(),
        )

    def token_service(self) -> JWTTokenService:
        return JWTTokenService(
            secret_key=self.settings.jwt_secret_key,
            algorithm=self.settings.jwt_algorithm,
            expiration_minutes=self.settings.jwt_expiration_minutes,
        )

    def unit_of_work(self) -> SQLAlchemyUnitOfWork:
        return SQLAlchemyUnitOfWork(self.session)

    def user_repository(self) -> SQLAlchemyUserRepository:
        return SQLAlchemyUserRepository(self.session)

    def ticket_repository(self) -> SQLAlchemyTicketRepository:
        return SQLAlchemyTicketRepository(self.session)

    def attachment_repository(self) -> SQLAlchemyAttachmentRepository:
        return SQLAlchemyAttachmentRepository(self.session)

    def comment_repository(self) -> SQLAlchemyCommentRepository:
        return SQLAlchemyCommentRepository(self.session)

    def notification_repository(self) -> SQLAlchemyNotificationRepository:
        return SQLAlchemyNotificationRepository(self.session)

    def storage_service(self) -> LocalStorageService:
        return LocalStorageService(
            base_path=self.settings.local_storage_path,
        )

    def notification_publisher(self) -> LocalNotificationPublisher:
        return LocalNotificationPublisher()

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
            max_attachment_size_mb=self.settings.max_attachment_size_mb,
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

    def ai_assistant_client(self) -> OpenAITicketAssistantClient:
        if self.settings.openai_api_key is None:
            raise RuntimeError("OPENAI_API_KEY is required to use the assistant.")

        return OpenAITicketAssistantClient(
            api_key=self.settings.openai_api_key,
            model=self.settings.openai_model,
            list_tickets_use_case=self.list_tickets_use_case(),
            create_ticket_use_case=self.create_ticket_use_case(),
            update_ticket_status_use_case=self.update_ticket_status_use_case(),
            reassign_ticket_use_case=self.reassign_ticket_use_case(),
            add_ticket_comment_use_case=self.add_ticket_comment_use_case(),
        )


    def chat_with_assistant_use_case(self) -> ChatWithAssistantUseCase:
        return ChatWithAssistantUseCase(
            ai_assistant_client=self.ai_assistant_client(),
        )