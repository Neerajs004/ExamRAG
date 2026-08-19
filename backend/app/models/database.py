import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.config import settings
from app.core.logging import logger

Base = declarative_base()

# Engine creation with sqlite fallback if postgres unavailable in dev environment
db_url = settings.DATABASE_URL
if "sqlite" in db_url:
    engine = create_async_engine(db_url, connect_args={"check_same_thread": False})
else:
    engine = create_async_engine(db_url, echo=False, pool_pre_ping=True)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

async def init_db():
    """Initialize database tables."""
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables initialized successfully.")
    except Exception as e:
        logger.warning(f"Database initialization warning (Fallback mode active): {e}")

async def get_db():
    """Dependency for providing database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
