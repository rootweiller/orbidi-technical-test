from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database_layer.base import Base


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    google_sub: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )
    full_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )
    avatar_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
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

    authored_tickets = relationship(
        "TicketModel",
        foreign_keys="TicketModel.author_id",
        back_populates="author",
        cascade="all, delete-orphan",
    )

    assigned_tickets = relationship(
        "TicketModel",
        foreign_keys="TicketModel.assignee_id",
        back_populates="assignee",
    )

    comments = relationship(
        "TicketCommentModel",
        back_populates="author",
        cascade="all, delete-orphan",
    )

    attachments = relationship(
        "TicketAttachmentModel",
        back_populates="uploaded_by",
        cascade="all, delete-orphan",
    )

    notifications = relationship(
        "NotificationModel",
        back_populates="user",
        cascade="all, delete-orphan",
    )