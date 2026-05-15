from datetime import datetime, timezone

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from database_layer.enums.notification_type_enum import NotificationTypeEnum
from database_layer.models.notification_model import NotificationModel
from src.application.ports.notification_repository import NotificationRepository
from src.domain.entities.notification import Notification
from src.domain.enums.notification_type import NotificationType


class SQLAlchemyNotificationRepository(NotificationRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, notification: Notification) -> Notification:
        model = NotificationModel(
            user_id=notification.user_id,
            ticket_id=notification.ticket_id,
            type=NotificationTypeEnum(notification.type.value),
            title=notification.title,
            message=notification.message,
            read_at=notification.read_at,
        )

        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)

        return self._to_entity(model)

    async def list_by_user_id(self, user_id: int) -> list[Notification]:
        stmt = (
            select(NotificationModel)
            .where(NotificationModel.user_id == user_id)
            .order_by(NotificationModel.created_at.desc())
        )

        result = await self.session.execute(stmt)

        return [
            self._to_entity(model)
            for model in result.scalars().all()
        ]

    async def count_unread_by_user_id(self, user_id: int) -> int:
        stmt = select(func.count(NotificationModel.id)).where(
            NotificationModel.user_id == user_id,
            NotificationModel.read_at.is_(None),
            )

        result = await self.session.execute(stmt)

        return int(result.scalar_one() or 0)

    async def mark_as_read(
            self,
            notification_id: int,
            user_id: int,
    ) -> Notification | None:
        stmt = select(NotificationModel).where(
            NotificationModel.id == notification_id,
            NotificationModel.user_id == user_id,
            )

        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        if model is None:
            return None

        model.read_at = datetime.now(timezone.utc)

        await self.session.flush()
        await self.session.refresh(model)

        return self._to_entity(model)

    async def mark_all_as_read_by_user_id(self, user_id: int) -> None:
        stmt = (
            update(NotificationModel)
            .where(
                NotificationModel.user_id == user_id,
                NotificationModel.read_at.is_(None),
                )
            .values(read_at=datetime.now(timezone.utc))
        )

        await self.session.execute(stmt)

    def _to_entity(self, model: NotificationModel) -> Notification:
        return Notification(
            id=model.id,
            user_id=model.user_id,
            ticket_id=model.ticket_id,
            type=NotificationType(model.type.value),
            title=model.title,
            message=model.message,
            read_at=model.read_at,
            created_at=model.created_at,
        )