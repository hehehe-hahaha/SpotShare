"""Notification routes for leaser event participation."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_session
from app.models.event import Event
from app.models.listing import ParkingListing
from app.models.notification import Notification
from app.models.user import User
from app.schemas.notification import NotificationAction, NotificationResponse, NotificationWithEventResponse
from app.dependencies.auth import require_leaser
from app.services.event_notification import get_listings_for_leaser_within_radius

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("/me", response_model=list[NotificationWithEventResponse])
async def get_my_notifications(
    current_user: User = Depends(require_leaser),
    session: AsyncSession = Depends(get_session),
):
    """Get current leaser's pending notifications."""
    result = await session.execute(
        select(Notification, Event)
        .join(Event, Notification.event_id == Event.id)
        .where(
            Notification.leaser_id == current_user.id,
            Notification.status == "pending",
        )
    )
    rows = result.all()
    notifications_with_event = []
    for notification, event in rows:
        # Get distance from leaser's nearest listing
        listings_with_dist = await get_listings_for_leaser_within_radius(
            session, event, current_user.id
        )
        dist = min(d for _, d in listings_with_dist) if listings_with_dist else None

        notifications_with_event.append(
            NotificationWithEventResponse(
                id=notification.id,
                leaser_id=notification.leaser_id,
                event_id=notification.event_id,
                status=notification.status,
                created_at=notification.created_at,
                event_name=event.name,
                event_date=event.date,
                venue_address=event.venue_address,
                distance_miles=round(dist, 2) if dist is not None else None,
            )
        )
    return notifications_with_event


@router.patch("/{notification_id}", response_model=NotificationResponse)
async def respond_to_notification(
    notification_id: int,
    body: NotificationAction,
    current_user: User = Depends(require_leaser),
    session: AsyncSession = Depends(get_session),
):
    """Accept or decline event participation (leaser only)."""
    result = await session.execute(
        select(Notification, Event)
        .join(Event, Notification.event_id == Event.id)
        .where(
            Notification.id == notification_id,
            Notification.leaser_id == current_user.id,
            Notification.status == "pending",
        )
    )
    row = result.one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="Notification not found")

    notification, event = row

    if body.action == "accept":
        notification.status = "accepted"
        # Add event_id to active_events for all listings within radius
        listings_with_dist = await get_listings_for_leaser_within_radius(
            session, event, current_user.id
        )
        for listing, _ in listings_with_dist:
            active = list(listing.active_events) if listing.active_events else []
            if event.id not in active:
                active.append(event.id)
                listing.active_events = active
    else:
        notification.status = "declined"

    await session.commit()
    await session.refresh(notification)
    return notification
