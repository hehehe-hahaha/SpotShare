"""Event CRUD routes."""

from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from app.services.notification_scheduler import run_notification_job
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_session
from app.models.event import Event
from app.models.user import User
from app.schemas.event import EventCreate, EventUpdate, EventResponse
from app.dependencies.auth import get_current_user
from app.dependencies.admin import require_admin
from app.services.geocoding import geocode_address

router = APIRouter(prefix="/events", tags=["Events"])


@router.post("", response_model=EventResponse)
async def create_event(
    body: EventCreate,
    current_user: User = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    """Create a new event (admin only)."""
    lat, lng = body.lat, body.lng
    if lat is None or lng is None:
        lat, lng = await geocode_address(body.venue_address)

    event = Event(
        name=body.name,
        venue_address=body.venue_address,
        lat=lat,
        lng=lng,
        date=body.date,
        radius_miles=body.radius_miles,
    )
    session.add(event)
    await session.commit()
    await session.refresh(event)
    return event


@router.get("", response_model=list[EventResponse])
async def list_upcoming_events(
    include_past: bool = False,
    session: AsyncSession = Depends(get_session),
):
    """List events (public). By default returns upcoming only. Use ?include_past=true to see all."""
    query = select(Event).order_by(Event.date)
    if not include_past:
        now = datetime.now(timezone.utc)
        query = query.where(Event.date >= now)
    result = await session.execute(query)
    events = result.scalars().all()
    return list(events)


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Get a single event by ID."""
    result = await session.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


@router.put("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: int,
    body: EventUpdate,
    current_user: User = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    """Update an event (admin only)."""
    result = await session.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    update_data = body.model_dump(exclude_unset=True)
    if "venue_address" in update_data and (update_data.get("lat") is None and update_data.get("lng") is None):
        lat, lng = await geocode_address(update_data["venue_address"])
        update_data["lat"] = lat
        update_data["lng"] = lng

    for key, value in update_data.items():
        setattr(event, key, value)

    await session.commit()
    await session.refresh(event)
    return event


@router.delete("/{event_id}")
async def delete_event(
    event_id: int,
    current_user: User = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    """Delete an event (admin only)."""
    result = await session.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    await session.delete(event)
    await session.commit()
    return {"message": "Event deleted"}


@router.post("/_run-notification-job")
async def trigger_notification_job(current_user: User = Depends(require_admin)):
    """
    Manually trigger the notification scheduler (admin only).
    Useful for testing without waiting for the daily cron.
    """
    await run_notification_job()
    return {"message": "Notification job completed"}
