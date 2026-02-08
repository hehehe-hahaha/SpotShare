"""Booking routes for buyer reservations and leaser views."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_session
from app.models.booking import Booking
from app.models.listing import ParkingListing
from app.models.event import Event
from app.models.notification import Notification
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingResponse, BookingWithDetailsResponse
from app.dependencies.auth import get_current_user_with_role, require_buyer
from app.models.user import UserRole
from app.services.event_notification import haversine_miles
from app.services.email import send_booking_confirmation_to_buyer, send_booking_notification_to_leaser
from app.services.gamification import check_and_award_buyer_badges, check_and_award_leaser_badges

router = APIRouter(prefix="/bookings", tags=["Bookings"])


async def _get_booking_with_details(
    session, booking: Booking, include_leaser_name: bool = False, include_buyer_name: bool = False
) -> dict:
    """Enrich booking with listing, event, and distance info."""
    listing_result = await session.execute(
        select(ParkingListing).where(ParkingListing.id == booking.listing_id)
    )
    listing = listing_result.scalar_one_or_none()
    event_result = await session.execute(select(Event).where(Event.id == booking.event_id))
    event = event_result.scalar_one_or_none()
    if not listing or not event:
        return None

    dist = None
    if event.lat and event.lng and listing.lat and listing.lng:
        dist = round(haversine_miles(event.lat, event.lng, listing.lat, listing.lng), 2)

    details = {
        "id": booking.id,
        "buyer_id": booking.buyer_id,
        "leaser_id": booking.leaser_id,
        "listing_id": booking.listing_id,
        "event_id": booking.event_id,
        "status": booking.status,
        "booked_at": booking.booked_at,
        "listing_address": listing.address,
        "event_name": event.name,
        "event_date": event.date,
        "venue_address": event.venue_address,
        "walking_distance_miles": dist,
        "suggested_price": listing.suggested_price,
        "amenities": listing.amenities or {},
        "leaser_name": None,
        "buyer_name": None,
    }
    if include_leaser_name or include_buyer_name:
        user_ids = []
        if include_leaser_name:
            user_ids.append(booking.leaser_id)
        if include_buyer_name:
            user_ids.append(booking.buyer_id)
        user_result = await session.execute(select(User).where(User.id.in_(user_ids)))
        for u in user_result.scalars().all():
            if u.id == booking.leaser_id:
                details["leaser_name"] = u.name
            if u.id == booking.buyer_id:
                details["buyer_name"] = u.name
    return details


@router.post("", response_model=BookingWithDetailsResponse)
async def create_booking(
    body: BookingCreate,
    current_user: User = Depends(require_buyer),
    session: AsyncSession = Depends(get_session),
):
    """
    Create a booking (buyer only).
    Checks listing is available and not already booked for that event.
    Returns booking confirmation details.
    """
    # Fetch listing
    result = await session.execute(
        select(ParkingListing).where(
            ParkingListing.id == body.listing_id,
            ParkingListing.is_active == True,
        )
    )
    listing = result.scalar_one_or_none()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")

    # Fetch event
    event_result = await session.execute(select(Event).where(Event.id == body.event_id))
    event = event_result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    # Check listing is in active_events for this event (leaser accepted)
    active = list(listing.active_events) if listing.active_events else []
    if body.event_id not in active:
        raise HTTPException(
            status_code=400,
            detail="Listing is not available for this event (leaser has not accepted)",
        )

    # Check not already booked
    existing = await session.execute(
        select(Booking).where(
            Booking.listing_id == body.listing_id,
            Booking.event_id == body.event_id,
            Booking.status == "confirmed",
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Spot already booked for this event")

    # Create booking
    booking = Booking(
        buyer_id=current_user.id,
        leaser_id=listing.leaser_id,
        listing_id=body.listing_id,
        event_id=body.event_id,
        status="confirmed",
    )
    session.add(booking)
    await session.commit()
    await session.refresh(booking)

    # Create notification for leaser
    notification = Notification(
        leaser_id=listing.leaser_id,
        event_id=body.event_id,
        status="new",
        notification_type="booking",
        booking_id=booking.id,
    )
    session.add(notification)
    await session.commit()

    details = await _get_booking_with_details(session, booking, include_leaser_name=True)

    # Send email notifications
    try:
        # Fetch leaser info
        leaser_result = await session.execute(
            select(User).where(User.id == listing.leaser_id)
        )
        leaser = leaser_result.scalar_one_or_none()

        if leaser and current_user.email:
            # Send confirmation to buyer
            send_booking_confirmation_to_buyer(
                buyer_email=current_user.email,
                buyer_name=current_user.name,
                event_name=event.name,
                event_date=event.date.strftime("%A, %B %d, %Y") if event.date else "TBD",
                listing_address=listing.address,
                leaser_name=leaser.name,
                price=listing.suggested_price or 0,
                walking_distance=details.get("walking_distance_miles"),
            )

            # Send notification to leaser
            send_booking_notification_to_leaser(
                leaser_email=leaser.email,
                leaser_name=leaser.name,
                buyer_name=current_user.name,
                event_name=event.name,
                event_date=event.date.strftime("%A, %B %d, %Y") if event.date else "TBD",
                listing_address=listing.address,
                price=listing.suggested_price or 0,
            )
    except Exception as e:
        # Log error but don't fail the booking
        print(f"Failed to send booking emails: {e}")

    # Check and award badges
    try:
        await check_and_award_buyer_badges(session, current_user.id)
        await check_and_award_leaser_badges(session, listing.leaser_id)
    except Exception as e:
        print(f"Failed to check badges: {e}")

    return BookingWithDetailsResponse(**details)


@router.get("/me", response_model=list[BookingWithDetailsResponse])
async def get_my_bookings(
    current_user: User = Depends(get_current_user_with_role),
    session: AsyncSession = Depends(get_session),
):
    """
    Get current user's bookings.
    - Buyers: their own bookings (where they are the buyer)
    - Leasers: bookings on their listings (with renter/buyer info)
    """
    if current_user.role == UserRole.BUYER:
        result = await session.execute(
            select(Booking).where(
                Booking.buyer_id == current_user.id,
                Booking.status == "confirmed",
            ).order_by(Booking.booked_at.desc())
        )
        include_buyer = False
        include_leaser = True
    else:  # leaser
        result = await session.execute(
            select(Booking).where(
                Booking.leaser_id == current_user.id,
                Booking.status == "confirmed",
            ).order_by(Booking.booked_at.desc())
        )
        include_buyer = True
        include_leaser = False

    bookings = result.scalars().all()
    out = []
    for b in bookings:
        details = await _get_booking_with_details(
            session, b, include_leaser_name=include_leaser, include_buyer_name=include_buyer
        )
        if details:
            out.append(BookingWithDetailsResponse(**details))
    return out
