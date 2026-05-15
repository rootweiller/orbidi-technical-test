from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database_layer.base import Base
from database_layer.enums.ticket_priority_enum import TicketPriorityEnum
from database_layer.enums.ticket_status_enum import TicketStatusEnum


class TicketModel(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    title: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )
    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    author_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    assignee_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    status: Mapped[TicketStatusEnum] = mapped_column(
        Enum(
            TicketStatusEnum,
            name="ticket_status",
            native_enum=False,
            validate_strings=True,
        ),
        nullable=False,
        default=TicketStatusEnum.OPEN,
        index=True,
    )
    priority: Mapped[TicketPriorityEnum] = mapped_column(
        Enum(
            TicketPriorityEnum,
            name="ticket_priority",
            native_enum=False,
            validate_strings=True,
        ),
        nullable=False,
        default=TicketPriorityEnum.MEDIUM,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    author = relationship(
        "UserModel",
        foreign_keys=[author_id],
        back_populates="authored_tickets",
    )
    assignee = relationship(
        "UserModel",
        foreign_keys=[assignee_id],
        back_populates="assigned_tickets",
    )

    comments = relationship(
        "TicketCommentModel",
        back_populates="ticket",
        cascade="all, delete-orphan",
        order_by="TicketCommentModel.created_at.asc()",
    )

    attachments = relationship(
        "TicketAttachmentModel",
        back_populates="ticket",
        cascade="all, delete-orphan",
    )

    notifications = relationship(
        "NotificationModel",
        back_populates="ticket",
        cascade="all, delete-orphan",
    )