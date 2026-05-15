from functools import lru_cache

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
)

from database_layer.session import create_engine, create_session_factory

from src.settings import get_settings


@lru_cache
def get_session_factory() -> async_sessionmaker[AsyncSession]:
    settings = get_settings()

    engine = create_engine(
        database_url=settings.database_url,
        echo=settings.debug,
    )

    return create_session_factory(engine)