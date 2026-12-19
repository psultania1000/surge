from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from store_api.config import settings

engine = create_engine(
    settings.database_url,
    pool_size=settings.db_pool_size,
    max_overflow=0,
    pool_timeout=2,
    pool_pre_ping=True,
    connect_args={
        "connect_timeout": settings.db_connect_timeout,
        # PgBouncer can give each transaction a different server connection,
        # so server-side prepared statements are turned off.
        "prepare_threshold": None,
    },
)

SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db() -> Iterator[Session]:
    with SessionLocal() as db:
        yield db
