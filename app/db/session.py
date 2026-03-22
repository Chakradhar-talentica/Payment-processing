"""
Database session configuration and connection management.
"""
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base

from app.core.config import settings


# Async engine for FastAPI
async_engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    future=True
)

# Async session factory
AsyncSessionLocal = async_sessionmaker(
    async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

# Base class for models
Base = declarative_base()


# Sync engine and session for Alembic (created lazily when needed)
_sync_engine = None
_SyncSessionLocal = None


def get_sync_engine():
    """Get sync engine for migrations (created lazily)."""
    global _sync_engine
    if _sync_engine is None:
        from sqlalchemy import create_engine
        _sync_engine = create_engine(
            settings.DATABASE_URL_SYNC,
            echo=settings.DEBUG
        )
    return _sync_engine


def get_sync_session():
    """Get sync session for migrations."""
    global _SyncSessionLocal
    if _SyncSessionLocal is None:
        from sqlalchemy.orm import sessionmaker
        _SyncSessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=get_sync_engine()
        )
    return _SyncSessionLocal


# Properties for backward compatibility
@property
def sync_engine():
    return get_sync_engine()


@property
def SyncSessionLocal():
    return get_sync_session()


async def get_async_session() -> AsyncSession:
    """
    Dependency that provides an async database session.
    
    Yields:
        AsyncSession: Database session for async operations
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """Initialize database tables."""
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def close_db():
    """Close database connections."""
    await async_engine.dispose()

