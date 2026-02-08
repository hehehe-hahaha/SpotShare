"""Notification scheduler - daily job to create notifications for events 2-3 weeks out."""

from datetime import datetime, timezone, timedelta
from sqlalchemy import select
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.database import async_session_maker
from app.models.event import Event
from app.models.notification import Notification
from app.models.user import User
from app.services.event_notification import get_unique_leasers_from_listings, notification_exists, get_listings_for_leaser_within_radius
from app.services.email import send_event_notification_to_leaser


async def run_notification_job():
    """
    Check for upcoming events (1 day to 3 weeks out) and create notifications for nearby leasers.
    Skips if notification already exists for leaser+event pair.
    """
    async with async_session_maker() as session:
        now = datetime.now(timezone.utc)
        one_day = now + timedelta(days=1)
        three_weeks = now + timedelta(days=21)

        result = await session.execute(
            select(Event).where(
                Event.date >= one_day,
                Event.date <= three_weeks,
                Event.lat.isnot(None),
                Event.lng.isnot(None),
            )
        )
        events = result.scalars().all()

        created = 0
        for event in events:
            leaser_ids = await get_unique_leasers_from_listings(session, event)
            for leaser_id in leaser_ids:
                exists = await notification_exists(session, leaser_id, event.id)
                if not exists:
                    notification = Notification(
                        leaser_id=leaser_id,
                        event_id=event.id,
                        status="pending",
                    )
                    session.add(notification)
                    created += 1

                    # Send email notification
                    try:
                        user_result = await session.execute(
                            select(User).where(User.id == leaser_id)
                        )
                        user = user_result.scalar_one_or_none()

                        if user and user.email:
                            # Get one of leaser's listings near event for email context
                            leaser_listings = await get_listings_for_leaser_within_radius(session, event, leaser_id)
                            if leaser_listings:
                                listing, distance = leaser_listings[0]
                                send_event_notification_to_leaser(
                                    leaser_email=user.email,
                                    leaser_name=user.name,
                                    event_name=event.name,
                                    event_date=event.date.strftime("%A, %B %d, %Y") if event.date else "TBD",
                                    event_venue=event.venue_address or "TBD",
                                    listing_address=listing.address,
                                    distance_to_event=round(distance, 2),
                                )
                    except Exception as e:
                        print(f"Failed to send event notification email to leaser {leaser_id}: {e}")

        await session.commit()
        if created > 0:
            print(f"📬 Notification scheduler: created {created} notifications for {len(events)} events")


def setup_scheduler() -> AsyncIOScheduler:
    """Create and start the notification scheduler. Runs daily at 9:00 AM UTC."""
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        run_notification_job,
        CronTrigger(hour=9, minute=0),
        id="daily_notifications",
    )
    # Run once 10 seconds after startup for development/testing
    run_date = datetime.now(timezone.utc) + timedelta(seconds=10)
    scheduler.add_job(run_notification_job, "date", run_date=run_date, id="startup_notifications")
    scheduler.start()
    return scheduler
