"""Recommendation service for personalized parking suggestions."""

from typing import List, Dict, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from app.models.booking import Booking
from app.models.listing import ParkingListing
from app.models.user import User
from app.models.rating import Rating


async def get_user_preferences(session: AsyncSession, user_id: int) -> Dict:
    """
    Analyze user's booking history to build preference profile.
    Returns dict with:
    - avg_price_paid: average price from past bookings
    - avg_distance_preferred: average walking distance from past bookings
    - amenity_preferences: dict with counts of each amenity chosen
    - price_sensitivity: low/medium/high based on variance
    """
    # Fetch user's past bookings with listing details
    result = await session.execute(
        select(Booking)
        .where(Booking.buyer_id == user_id)
        .order_by(Booking.booked_at.desc())
        .limit(20)  # Last 20 bookings
    )
    bookings = result.scalars().all()

    if not bookings:
        # Default preferences for new users
        return {
            "avg_price_paid": 0,
            "avg_distance_preferred": 0.5,  # Default prefer close
            "amenity_preferences": {
                "covered": 0,
                "ev": 0,
                "security": 0
            },
            "price_sensitivity": "medium",
            "booking_count": 0
        }

    # Gather stats
    prices = []
    distances = []
    amenity_counts = {"covered": 0, "ev": 0, "security": 0}

    for booking in bookings:
        # Get listing details
        listing_result = await session.execute(
            select(ParkingListing).where(ParkingListing.id == booking.listing_id)
        )
        listing = listing_result.scalar_one_or_none()

        if listing:
            if listing.suggested_price:
                prices.append(listing.suggested_price)

            # Count amenity usage
            amenities = listing.amenities or {}
            if amenities.get("covered"):
                amenity_counts["covered"] += 1
            if amenities.get("ev"):
                amenity_counts["ev"] += 1
            if amenities.get("security"):
                amenity_counts["security"] += 1

    # Calculate averages
    avg_price = sum(prices) / len(prices) if prices else 20.0

    # Calculate price sensitivity based on variance
    if len(prices) > 1:
        variance = sum((p - avg_price) ** 2 for p in prices) / len(prices)
        if variance < 25:  # Low variance
            price_sensitivity = "low"  # User sticks to similar prices
        elif variance < 100:
            price_sensitivity = "medium"
        else:
            price_sensitivity = "high"  # User is flexible with price
    else:
        price_sensitivity = "medium"

    return {
        "avg_price_paid": round(avg_price, 2),
        "avg_distance_preferred": 0.5,  # Default, can be enhanced with actual distance tracking
        "amenity_preferences": amenity_counts,
        "price_sensitivity": price_sensitivity,
        "booking_count": len(bookings)
    }


async def get_listing_score(
    session: AsyncSession,
    listing: ParkingListing,
    user_preferences: Dict,
    distance_to_event: float
) -> float:
    """
    Score a listing based on user preferences.
    Higher score = better match for user.
    Score factors:
    - Price match (30%)
    - Distance preference (25%)
    - Amenity match (25%)
    - Leaser rating (20%)
    """
    score = 0.0

    # 1. Price score (30 points max)
    avg_price = user_preferences["avg_price_paid"]
    if avg_price > 0 and listing.suggested_price:
        price_diff = abs(listing.suggested_price - avg_price)
        if price_diff <= 5:
            price_score = 30
        elif price_diff <= 10:
            price_score = 20
        elif price_diff <= 20:
            price_score = 10
        else:
            price_score = 5
    else:
        price_score = 15  # Neutral score if no data
    score += price_score

    # 2. Distance score (25 points max)
    # Prefer closer spots
    if distance_to_event <= 0.3:
        distance_score = 25
    elif distance_to_event <= 0.6:
        distance_score = 20
    elif distance_to_event <= 1.0:
        distance_score = 15
    elif distance_to_event <= 1.5:
        distance_score = 10
    else:
        distance_score = 5
    score += distance_score

    # 3. Amenity match score (25 points max)
    amenity_prefs = user_preferences["amenity_preferences"]
    total_amenity_bookings = sum(amenity_prefs.values())

    if total_amenity_bookings > 0:
        listing_amenities = listing.amenities or {}
        amenity_score = 0

        # Weight each amenity by how often user booked it
        if listing_amenities.get("covered") and amenity_prefs["covered"] > 0:
            amenity_score += (amenity_prefs["covered"] / total_amenity_bookings) * 15
        if listing_amenities.get("ev") and amenity_prefs["ev"] > 0:
            amenity_score += (amenity_prefs["ev"] / total_amenity_bookings) * 15
        if listing_amenities.get("security") and amenity_prefs["security"] > 0:
            amenity_score += (amenity_prefs["security"] / total_amenity_bookings) * 15

        score += min(amenity_score, 25)  # Cap at 25
    else:
        score += 12.5  # Neutral score for new users

    # 4. Leaser rating score (20 points max)
    leaser_result = await session.execute(
        select(User).where(User.id == listing.leaser_id)
    )
    leaser = leaser_result.scalar_one_or_none()

    if leaser and leaser.rating_count > 0:
        # rating_avg is 1-5 stars, normalize to 0-20 points
        rating_score = (leaser.rating_avg / 5.0) * 20
        score += rating_score
    else:
        score += 10  # Neutral score for unrated leasers

    return round(score, 2)


async def get_recommendations_for_user(
    session: AsyncSession,
    user_id: int,
    event_id: int,
    available_listings: List[Dict],
    limit: int = 5
) -> List[Dict]:
    """
    Rank available listings by recommendation score for a specific user and event.

    Args:
        session: Database session
        user_id: Buyer user ID
        event_id: Event ID
        available_listings: List of listing dicts with distance info (from listings endpoint)
        limit: Max number of recommendations to return

    Returns:
        List of listings sorted by recommendation score (highest first)
    """
    # Get user preferences
    user_prefs = await get_user_preferences(session, user_id)

    # Score each listing
    scored_listings = []
    for listing_data in available_listings:
        listing_id = listing_data.get("id")
        distance = listing_data.get("walking_distance_miles", 1.0)

        # Fetch full listing object
        listing_result = await session.execute(
            select(ParkingListing).where(ParkingListing.id == listing_id)
        )
        listing = listing_result.scalar_one_or_none()

        if listing:
            score = await get_listing_score(session, listing, user_prefs, distance)
            listing_data["recommendation_score"] = score
            scored_listings.append(listing_data)

    # Sort by score descending
    scored_listings.sort(key=lambda x: x.get("recommendation_score", 0), reverse=True)

    return scored_listings[:limit]
