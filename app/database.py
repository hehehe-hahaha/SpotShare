"""Database connection management for PostgreSQL."""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.config.settings import get_settings

settings = get_settings()

# Create async engine
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,  # Log SQL queries in debug mode
    future=True
)

# Create async session factory
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Create declarative base for models
Base = declarative_base()


async def get_session() -> AsyncSession:
    """
    Dependency to get async database session.
    
    Yields:
        AsyncSession: Database session
    """
    async with async_session_maker() as session:
        yield session


async def connect_to_database():
    """
    Connect to PostgreSQL on application startup.
    
    Verifies the database connection is successful.
    """
    print("🔌 Connecting to PostgreSQL...")
    
    try:
        # Test connection
        async with engine.begin() as conn:
            await conn.run_sync(lambda _: None)
        print(f"✅ Successfully connected to PostgreSQL database")
    except Exception as e:
        print(f"❌ Failed to connect to PostgreSQL: {e}")
        print("⚠️  Make sure PostgreSQL is running and the DATABASE_URL is correct")
        raise


async def close_database_connection():
    """
    Close PostgreSQL connection on application shutdown.
    
    Properly disposes the engine to free up resources.
    """
    print("🔌 Closing PostgreSQL connection...")
    await engine.dispose()
    print("✅ PostgreSQL connection closed")


async def create_tables():
    """
    Create all database tables.
    
    This should be called after all models are imported.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Database tables created")


async def run_migrations():
    """
    Run schema migrations for existing tables.
    Adds missing columns that were added to models after initial creation.
    """
    migrations = [
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns
                WHERE table_name = 'parking_listings' AND column_name = 'active_events'
            ) THEN
                ALTER TABLE parking_listings
                ADD COLUMN active_events JSONB DEFAULT '[]'::jsonb NOT NULL;
            END IF;
        END $$;
        """,
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns
                WHERE table_name = 'notifications' AND column_name = 'notification_type'
            ) THEN
                ALTER TABLE notifications
                ADD COLUMN notification_type VARCHAR(20) DEFAULT 'event_invite' NOT NULL;
            END IF;
        END $$;
        """,
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns
                WHERE table_name = 'notifications' AND column_name = 'booking_id'
            ) THEN
                ALTER TABLE notifications
                ADD COLUMN booking_id INTEGER REFERENCES bookings(id) ON DELETE CASCADE;
            END IF;
        END $$;
        """,
    ]
    async with engine.begin() as conn:
        for migration_sql in migrations:
            await conn.execute(text(migration_sql))
    print("✅ Database migrations applied")
