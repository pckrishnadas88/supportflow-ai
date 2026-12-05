
"""
Asynchronous PostgreSQL database connection.

Creates a shared engine and session factory.
"""

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import settings


# Create one shared database engine for the application.
engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    pool_pre_ping=True,
)

# Create independent asynchronous sessions for API requests.
AsyncSessionFactory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db_session():
    """
    Provide a database session.

    The session is automatically closed after the request.
    """

    async with AsyncSessionFactory() as session:
        yield session
