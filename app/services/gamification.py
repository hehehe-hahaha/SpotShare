"""Gamification service for awarding badges to users."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.badge import UserBadge
from app.models.booking import Booking
from app.models.rating import Rating
from app.models.listing import ParkingListing
from app.models.user import User


# Badge definitions
BADGES = {
    # Leaser badges
    "first_listing": {
        "name": "First Spot Listed",
        "description": "Listed your first parking spot",
        "icon": "🅿️",
    },
    "5_bookings": {
        "name": "Rising Star",
        "description": "Received 5 bookings",
        "icon": "⭐",
    },
    "20_bookings": {
        "name": "Super Host",
        "description": "Received 20 bookings",
        "icon": "🌟",
    },
    "top_rated": {
        "name": "Top Rated",
        "description": "Achieved 4.5+ average rating with at least 10 reviews",
        "icon": "👑",
    },
    # Buyer badges
    "first_booking": {
        "name": "First Parking",
        "description": "Made your first parking booking",
        "icon": "🚗",
    },
    "frequent_parker": {
        "name": "Frequent Parker",
        "description": "Completed 10 bookings",
        "icon": "🎫",
    },
    "helpful_reviewer": {
        "name": "Helpful Reviewer",
        "description": "Left 5 helpful reviews",
        "icon": "✍️",
    },
}


async def has_badge(session: AsyncSession, user_id: int, badge_type: str) -> bool:
    """Check if user already has a specific badge."""
    result = await session.execute(
        select(UserBadge).where(
            UserBadge.user_id == user_id,
            UserBadge.badge_type == badge_type,
        )
    )
    return result.scalar_one_or_none() is not None


async def award_badge(session: AsyncSession, user_id: int, badge_type: str) -> bool:
    """
    Award a badge to a user if they don't already have it.
    Returns True if badge was awarded, False if user already had it.
    """
    if badge_type not in BADGES:
        return False

    # Check if user already has this badge
    if await has_badge(session, user_id, badge_type):
        return False

    # Award the badge
    badge_info = BADGES[badge_type]
    badge = UserBadge(
        user_id=user_id,
        badge_type=badge_type,
        badge_name=badge_info["name"],
        badge_description=badge_info["description"],
        badge_icon=badge_info["icon"],
    )
    session.add(badge)
    await session.commit()
    print(f"🏆 Badge awarded to user {user_id}: {badge_info['name']}")
    return True


async def check_and_award_leaser_badges(session: AsyncSession, user_id: int):
    """Check and award applicable badges to a leaser."""
    # Check for First Listing badge
    listing_count_result = await session.execute(
        select(func.count(ParkingListing.id)).where(ParkingListing.leaser_id == user_id)
    )
    listing_count = listing_count_result.scalar()

    if listing_count >= 1:
        await award_badge(session, user_id, "first_listing")

    # Check for booking-based badges
    booking_count_result = await session.execute(
        select(func.count(Booking.id)).where(
            Booking.leaser_id == user_id,
            Booking.status == "confirmed",
        )
    )
    booking_count = booking_count_result.scalar()

    if booking_count >= 5:
        await award_badge(session, user_id, "5_bookings")

    if booking_count >= 20:
        await award_badge(session, user_id, "20_bookings")

    # Check for Top Rated badge
    user_result = await session.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()

    if user and user.rating_avg >= 4.5 and user.rating_count >= 10:
        await award_badge(session, user_id, "top_rated")


async def check_and_award_buyer_badges(session: AsyncSession, user_id: int):
    """Check and award applicable badges to a buyer."""
    # Check for booking-based badges
    booking_count_result = await session.execute(
        select(func.count(Booking.id)).where(
            Booking.buyer_id == user_id,
            Booking.status == "confirmed",
        )
    )
    booking_count = booking_count_result.scalar()

    if booking_count >= 1:
        await award_badge(session, user_id, "first_booking")

    if booking_count >= 10:
        await award_badge(session, user_id, "frequent_parker")

    # Check for Helpful Reviewer badge
    rating_count_result = await session.execute(
        select(func.count(Rating.id)).where(Rating.from_user_id == user_id)
    )
    rating_count = rating_count_result.scalar()

    if rating_count >= 5:
        await award_badge(session, user_id, "helpful_reviewer")


async def get_user_badges(session: AsyncSession, user_id: int) -> list[dict]:
    """Get all badges earned by a user."""
    result = await session.execute(
        select(UserBadge)
        .where(UserBadge.user_id == user_id)
        .order_by(UserBadge.earned_at.desc())
    )
    badges = result.scalars().all()

    return [
        {
            "id": badge.id,
            "badge_type": badge.badge_type,
            "badge_name": badge.badge_name,
            "badge_description": badge.badge_description,
            "badge_icon": badge.badge_icon,
            "earned_at": badge.earned_at,
        }
        for badge in badges
    ]
