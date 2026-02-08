"""Parking listing CRUD routes."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_session
from app.models.user import User
from app.models.listing import ParkingListing
from app.models.event import Event
from app.models.booking import Booking
from app.schemas.listing import ListingCreate, ListingUpdate, ListingResponse, PublicListingResponse
from app.dependencies.auth import get_current_user, require_leaser, require_buyer
from app.services.geocoding import geocode_address
from app.services.event_notification import get_listings_within_radius, create_notifications_for_new_listing
from app.services.recommendation import get_recommendations_for_user
from app.services.gamification import check_and_award_leaser_badges

router = APIRouter(prefix="/listings", tags=["Listings"])


class _LeaserInfo:
    """Fallback when User not found for leaser rating."""

    def __init__(self, rating_avg=0.0, rating_count=0):
        self.rating_avg = rating_avg
        self.rating_count = rating_count


@router.post("", response_model=ListingResponse)
async def create_listing(
    body: ListingCreate,
    current_user: User = Depends(require_leaser),
    session: AsyncSession = Depends(get_session),
):
    """Create a new parking listing (leaser only)."""
    lat, lng = await geocode_address(body.address)
    
    # Validate that geocoding succeeded
    if lat is None or lng is None:
        raise HTTPException(
            status_code=400,
            detail=f"Could not geocode address: '{body.address}'. Please provide a complete address including city and state (e.g., '123 Main St, Austin, TX 78701')."
        )

    listing = ParkingListing(
        leaser_id=current_user.id,
        address=body.address,
        lat=lat,
        lng=lng,
        availability=body.availability,
        amenities=body.amenities,
        active_events=[],
        suggested_price=body.suggested_price,
        is_active=True,
    )
    session.add(listing)
    await session.commit()
    await session.refresh(listing)

    # Check and award badges
    try:
        await check_and_award_leaser_badges(session, current_user.id)
    except Exception as e:
        print(f"Failed to check badges for leaser {current_user.id}: {e}")

    # Create notifications for nearby upcoming events
    try:
        notifications_created = await create_notifications_for_new_listing(session, listing)
        if notifications_created > 0:
            await session.commit()
            print(f"📬 Created {notifications_created} event notification(s) for new listing #{listing.id}")
    except Exception as e:
        print(f"Failed to create event notifications for listing {listing.id}: {e}")

    return listing


@router.get("", response_model=list[PublicListingResponse])
async def get_public_listings(
    event_id: int = Query(..., description="Event ID to search listings for"),
    max_distance: Optional[float] = Query(None, ge=0, description="Max walking distance in miles"),
    max_price: Optional[float] = Query(None, ge=0, description="Max price per day"),
    amenities: Optional[str] = Query(None, description="Comma-separated: covered,ev,security"),
    sort_by: str = Query("distance", pattern="^(price|distance|rating)$"),
    session: AsyncSession = Depends(get_session),
):
    """
    Get listings available for an event (buyer-facing).
    Returns listings within the event's radius (geocoded). Excludes booked spots (Phase 5).
    """
    result = await session.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if event.lat is None or event.lng is None:
        return []

    # Get all listings within event radius (geocoded and within radius_miles)
    listings_with_dist = await get_listings_within_radius(session, event)

    # Filter: Only show listings where leaser accepted this event (event_id in active_events)
    listings_with_dist = [
        (l, d) for l, d in listings_with_dist 
        if l.active_events and event_id in l.active_events
    ]

    # Exclude already-booked spots for this event
    booked_result = await session.execute(
        select(Booking.listing_id).where(
            Booking.event_id == event_id,
            Booking.status == "confirmed",
        )
    )
    booked_listing_ids = {r for r in booked_result.scalars().all()}
    listings_with_dist = [(l, d) for l, d in listings_with_dist if l.id not in booked_listing_ids]

    # Fetch leasers for rating info
    leaser_ids = list({listing.leaser_id for listing, _ in listings_with_dist})
    users_by_id = {}
    if leaser_ids:
        user_result = await session.execute(select(User).where(User.id.in_(leaser_ids)))
        for u in user_result.scalars().all():
            users_by_id[u.id] = u

    results = []
    for listing, dist in listings_with_dist:
        leaser = users_by_id.get(listing.leaser_id) or _LeaserInfo()
        results.append(
            {
                "listing": listing,
                "leaser": leaser,
                "walking_distance_miles": round(dist, 2),
            }
        )

    # Apply filters
    if max_distance is not None:
        results = [r for r in results if r["walking_distance_miles"] <= max_distance]
    if max_price is not None:
        results = [r for r in results if r["listing"].suggested_price <= max_price]
    if amenities:
        required = [a.strip().lower() for a in amenities.split(",") if a.strip()]
        if required:
            results = [
                r
                for r in results
                if all(r["listing"].amenities.get(a) is True for a in required)
            ]

    # Sort
    if sort_by == "price":
        results.sort(key=lambda r: r["listing"].suggested_price)
    elif sort_by == "distance":
        results.sort(key=lambda r: r["walking_distance_miles"])
    else:  # rating
        results.sort(key=lambda r: (r["leaser"].rating_avg or 0), reverse=True)

    return [
        PublicListingResponse(
            id=r["listing"].id,
            leaser_id=r["listing"].leaser_id,
            address=r["listing"].address,
            lat=r["listing"].lat,
            lng=r["listing"].lng,
            suggested_price=r["listing"].suggested_price,
            amenities=r["listing"].amenities or {},
            walking_distance_miles=r["walking_distance_miles"],
            leaser_rating_avg=r["leaser"].rating_avg or 0.0,
            leaser_rating_count=r["leaser"].rating_count or 0,
        )
        for r in results
    ]


@router.get("/me", response_model=list[ListingResponse])
async def get_my_listings(
    current_user: User = Depends(require_leaser),
    session: AsyncSession = Depends(get_session),
):
    """Get current leaser's listings."""
    result = await session.execute(
        select(ParkingListing).where(ParkingListing.leaser_id == current_user.id)
    )
    listings = result.scalars().all()
    return list(listings)


@router.get("/{listing_id}", response_model=ListingResponse)
async def get_listing(
    listing_id: int,
    current_user: User = Depends(require_leaser),
    session: AsyncSession = Depends(get_session),
):
    """Get a single listing by ID (own listings only)."""
    result = await session.execute(
        select(ParkingListing).where(
            ParkingListing.id == listing_id,
            ParkingListing.leaser_id == current_user.id,
        )
    )
    listing = result.scalar_one_or_none()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    return listing


@router.put("/{listing_id}", response_model=ListingResponse)
async def update_listing(
    listing_id: int,
    body: ListingUpdate,
    current_user: User = Depends(require_leaser),
    session: AsyncSession = Depends(get_session),
):
    """Update a listing (leaser only, own listings)."""
    result = await session.execute(
        select(ParkingListing).where(
            ParkingListing.id == listing_id,
            ParkingListing.leaser_id == current_user.id,
        )
    )
    listing = result.scalar_one_or_none()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")

    update_data = body.model_dump(exclude_unset=True)

    address_changed = False
    if "address" in update_data:
        lat, lng = await geocode_address(update_data["address"])
        
        # Validate that geocoding succeeded
        if lat is None or lng is None:
            raise HTTPException(
                status_code=400,
                detail=f"Could not geocode address: '{update_data['address']}'. Please provide a complete address including city and state (e.g., '123 Main St, Austin, TX 78701')."
            )
        
        update_data["lat"] = lat
        update_data["lng"] = lng
        address_changed = True

    for key, value in update_data.items():
        setattr(listing, key, value)

    await session.commit()
    await session.refresh(listing)

    # If address changed, check for new nearby events
    if address_changed:
        try:
            notifications_created = await create_notifications_for_new_listing(session, listing)
            if notifications_created > 0:
                await session.commit()
                print(f"📬 Created {notifications_created} event notification(s) for updated listing #{listing.id}")
        except Exception as e:
            print(f"Failed to create event notifications for updated listing {listing.id}: {e}")

    return listing


@router.delete("/{listing_id}")
async def delete_listing(
    listing_id: int,
    soft: bool = True,
    current_user: User = Depends(require_leaser),
    session: AsyncSession = Depends(get_session),
):
    """Soft delete (deactivate) or hard delete a listing."""
    result = await session.execute(
        select(ParkingListing).where(
            ParkingListing.id == listing_id,
            ParkingListing.leaser_id == current_user.id,
        )
    )
    listing = result.scalar_one_or_none()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")

    if soft:
        listing.is_active = False
        await session.commit()
        return {"message": "Listing deactivated"}
    else:
        await session.delete(listing)
        await session.commit()
        return {"message": "Listing deleted"}


@router.get("/recommendations/{event_id}", response_model=list[PublicListingResponse])
async def get_recommendations(
    event_id: int,
    limit: int = Query(5, ge=1, le=20, description="Max number of recommendations"),
    current_user: User = Depends(require_buyer),
    session: AsyncSession = Depends(get_session),
):
    """
    Get personalized recommendations for a buyer based on their booking history.
    Returns top N listings ranked by AI recommendation score.
    """
    # Verify event exists
    result = await session.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    # Get all available listings for this event (use same logic as public listings)
    if event.lat is None or event.lng is None:
        return []

    listings_with_dist = await get_listings_within_radius(session, event)

    # Filter for accepted and non-booked listings
    listings_with_dist = [
        (l, d) for l, d in listings_with_dist
        if l.active_events and event_id in l.active_events
    ]

    booked_result = await session.execute(
        select(Booking.listing_id).where(
            Booking.event_id == event_id,
            Booking.status == "confirmed",
        )
    )
    booked_listing_ids = {r for r in booked_result.scalars().all()}
    listings_with_dist = [(l, d) for l, d in listings_with_dist if l.id not in booked_listing_ids]

    # Fetch leaser info
    leaser_ids = list({listing.leaser_id for listing, _ in listings_with_dist})
    users_by_id = {}
    if leaser_ids:
        user_result = await session.execute(select(User).where(User.id.in_(leaser_ids)))
        for u in user_result.scalars().all():
            users_by_id[u.id] = u

    # Convert to dict format for recommendation engine
    available_listings = []
    for listing, dist in listings_with_dist:
        available_listings.append({
            "id": listing.id,
            "leaser_id": listing.leaser_id,
            "address": listing.address,
            "lat": listing.lat,
            "lng": listing.lng,
            "suggested_price": listing.suggested_price,
            "amenities": listing.amenities or {},
            "walking_distance_miles": round(dist, 2),
        })

    # Get recommendations
    recommendations = await get_recommendations_for_user(
        session, current_user.id, event_id, available_listings, limit
    )

    # Convert to response format
    response = []
    for rec in recommendations:
        leaser = users_by_id.get(rec["leaser_id"]) or _LeaserInfo()
        response.append(
            PublicListingResponse(
                id=rec["id"],
                leaser_id=rec["leaser_id"],
                address=rec["address"],
                lat=rec["lat"],
                lng=rec["lng"],
                suggested_price=rec["suggested_price"],
                amenities=rec["amenities"],
                walking_distance_miles=rec["walking_distance_miles"],
                leaser_rating_avg=leaser.rating_avg or 0.0,
                leaser_rating_count=leaser.rating_count or 0,
            )
        )

    return response
