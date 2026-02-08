"""Event notification service - find listings within event radius."""

import math
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.event import Event
from app.models.listing import ParkingListing
from app.models.notification import Notification


def haversine_miles(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """
    Calculate distance in miles between two points using Haversine formula.
    """
    R = 3959  # Earth's radius in miles
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


async def get_listings_within_radius(
    session: AsyncSession, event: Event
) -> list[tuple[ParkingListing, float]]:
    """
    Find all active listings within event's radius_miles of the venue.
    Returns list of (listing, distance_miles) tuples.
    """
    if event.lat is None or event.lng is None:
        return []

    result = await session.execute(
        select(ParkingListing).where(
            ParkingListing.is_active == True,
            ParkingListing.lat.isnot(None),
            ParkingListing.lng.isnot(None),
        )
    )
    listings = result.scalars().all()
    within_radius = []
    for listing in listings:
        dist = haversine_miles(event.lat, event.lng, listing.lat, listing.lng)
        if dist <= event.radius_miles:
            within_radius.append((listing, dist))
    return within_radius


async def get_unique_leasers_from_listings(
    session: AsyncSession, event: Event
) -> list[int]:
    """
    Get unique leaser IDs who have at least one listing within event radius.
    """
    listings_with_dist = await get_listings_within_radius(session, event)
    leaser_ids = list({listing.leaser_id for listing, _ in listings_with_dist})
    return leaser_ids


async def notification_exists(
    session: AsyncSession, leaser_id: int, event_id: int
) -> bool:
    """Check if an event_invite notification already exists for this leaser+event pair."""
    result = await session.execute(
        select(Notification).where(
            Notification.leaser_id == leaser_id,
            Notification.event_id == event_id,
            Notification.notification_type == "event_invite",
        )
    )
    return result.scalar_one_or_none() is not None


async def get_listings_for_leaser_within_radius(
    session: AsyncSession, event: Event, leaser_id: int
) -> list[tuple[ParkingListing, float]]:
    """
    Get listings belonging to a leaser that are within event radius.
    """
    all_within = await get_listings_within_radius(session, event)
    return [(l, d) for l, d in all_within if l.leaser_id == leaser_id]


async def create_notifications_for_new_listing(
    session: AsyncSession, listing: ParkingListing
) -> int:
    """
    When a new listing is created, find all upcoming events within range
    and create notifications for the leaser.
    Returns the number of notifications created.
    """
    from datetime import datetime, timezone, timedelta
    
    if listing.lat is None or listing.lng is None:
        return 0
    
    # Get all upcoming events (next 3 weeks)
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
        # Check if listing is within event radius
        dist = haversine_miles(event.lat, event.lng, listing.lat, listing.lng)
        if dist <= event.radius_miles:
            # Check if notification already exists
            exists = await notification_exists(session, listing.leaser_id, event.id)
            if not exists:
                notification = Notification(
                    leaser_id=listing.leaser_id,
                    event_id=event.id,
                    status="pending",
                )
                session.add(notification)
                created += 1
    
    return created
