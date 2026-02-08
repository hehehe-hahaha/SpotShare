"""SpotShare API - Main application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config.settings import get_settings
from app.routes import health, auth, listings, events, notifications, bookings, ratings, badges
from app.routes import test_users
from app.database import connect_to_database, close_database_connection, create_tables, run_migrations
# Import models to register them with SQLAlchemy
from app.models import User, ParkingListing, Event, Notification, Booking, Rating, UserBadge
from app.services.notification_scheduler import setup_scheduler

# Load settings
settings = get_settings()

# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description="SpotShare - AI-powered event parking marketplace connecting people needing parking with those willing to lease their spots",
    version="0.1.0",
    debug=settings.DEBUG,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(auth.router)
app.include_router(listings.router)
app.include_router(events.router)
app.include_router(notifications.router)
app.include_router(bookings.router)
app.include_router(ratings.router)
app.include_router(badges.router)
app.include_router(test_users.router)


# Application events
# Global scheduler reference for shutdown
_scheduler = None


@app.on_event("startup")
async def startup_event():
    """Initialize application on startup."""
    global _scheduler
    print(f"🚀 {settings.APP_NAME} starting up...")
    print(f"📍 Running in {'DEBUG' if settings.DEBUG else 'PRODUCTION'} mode")
    await connect_to_database()
    await create_tables()
    await run_migrations()
    _scheduler = setup_scheduler()
    print("📬 Notification scheduler started (runs daily at 9:00 AM UTC)")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown."""
    global _scheduler
    if _scheduler:
        _scheduler.shutdown()
        _scheduler = None
    await close_database_connection()
    print(f"👋 {settings.APP_NAME} shutting down...")
