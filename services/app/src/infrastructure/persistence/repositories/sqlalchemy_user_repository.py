from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database_layer.models.user_model import UserModel
from src.application.ports.user_repository import UserRepository
from src.domain.entities.user import User


class SQLAlchemyUserRepository(UserRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, user_id: int) -> User | None:
        stmt = select(UserModel).where(UserModel.id == user_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_entity(model)

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(UserModel).where(UserModel.email == email)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_entity(model)

    async def get_by_google_sub(self, google_sub: str) -> User | None:
        stmt = select(UserModel).where(UserModel.google_sub == google_sub)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_entity(model)

    async def create(self, user: User) -> User:
        model = UserModel(
            google_sub=user.google_sub,
            email=user.email,
            full_name=user.full_name,
            avatar_url=user.avatar_url,
        )

        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)

        return self._to_entity(model)

    async def list(self) -> list[User]:
        stmt = select(UserModel).order_by(UserModel.full_name.asc())
        result = await self.session.execute(stmt)

        return [
            self._to_entity(model)
            for model in result.scalars().all()
        ]

    def _to_entity(self, model: UserModel) -> User:
        return User(
            id=model.id,
            google_sub=model.google_sub,
            email=model.email,
            full_name=model.full_name,
            avatar_url=model.avatar_url,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )