from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base
import psycopg_pool
from app.config import settings

# Async SQLAlchemy Engine & Session Factory
engine = create_async_engine(
    settings.async_database_url,
    echo=settings.DEBUG,
    pool_size=10,
    max_overflow=20,
    pool_recycle=1800,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)

Base = declarative_base()

async def get_db_session() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

def get_postgres_connection_pool():
    """
    Returns an async psycopg connection pool for LangGraph AsyncPostgresSaver checkpointer.
    """
    conninfo = f"postgresql://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}@{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"
    pool = psycopg_pool.AsyncConnectionPool(
        conninfo=conninfo,
        max_size=20,
        kwargs={"autocommit": True}
    )
    return pool
