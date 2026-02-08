"""Rating routes for user feedback and reviews."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func

from app.database import get_session
from app.models.rating import Rating
from app.models.booking import Booking
from app.models.user import User
from app.models.event import Event
from app.schemas.rating import RatingCreate, RatingResponse, RatingWithDetailsResponse
from app.dependencies.auth import get_current_user_with_role

router = APIRouter(prefix="/ratings", tags=["Ratings"])


@router.post("", response_model=RatingResponse)
async def create_rating(
    body: RatingCreate,
    current_user: User = Depends(get_current_user_with_role),
    session: AsyncSession = Depends(get_session),
):
    """
    Submit a rating for a booking.
    - Validates booking exists and user is part of it
    - Prevents duplicate ratings for same booking from same user
    - Updates target user's rating_avg and rating_count
    """
    # Validate booking exists
    booking_result = await session.execute(
        select(Booking).where(Booking.id == body.booking_id)
    )
    booking = booking_result.scalar_one_or_none()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    # Validate current user is part of this booking
    if current_user.id not in [booking.buyer_id, booking.leaser_id]:
        raise HTTPException(status_code=403, detail="You are not part of this booking")

    # Validate to_user_id is the counterparty
    expected_counterparty = booking.leaser_id if current_user.id == booking.buyer_id else booking.buyer_id
    if body.to_user_id != expected_counterparty:
        raise HTTPException(
            status_code=400,
            detail="to_user_id must be the counterparty in the booking"
        )

    # Check if rating already exists for this booking from this user
    existing_result = await session.execute(
        select(Rating).where(
            and_(
                Rating.booking_id == body.booking_id,
                Rating.from_user_id == current_user.id
            )
        )
    )
    if existing_result.scalar_one_or_none():
        raise HTTPException(
            status_code=400,
            detail="You have already rated this booking"
        )

    # Create rating
    rating = Rating(
        from_user_id=current_user.id,
        to_user_id=body.to_user_id,
        booking_id=body.booking_id,
        score=body.score,
        comment=body.comment,
    )
    session.add(rating)
    await session.commit()
    await session.refresh(rating)

    # Update target user's rating_avg and rating_count
    await _update_user_rating(session, body.to_user_id)

    return RatingResponse.model_validate(rating)


@router.get("/user/{user_id}", response_model=list[RatingWithDetailsResponse])
async def get_ratings_for_user(
    user_id: int,
    session: AsyncSession = Depends(get_session),
):
    """
    Get all ratings received by a specific user.
    Returns ratings with reviewer names and event details.
    """
    # Verify user exists
    user_result = await session.execute(select(User).where(User.id == user_id))
    if not user_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="User not found")

    # Fetch ratings
    ratings_result = await session.execute(
        select(Rating)
        .where(Rating.to_user_id == user_id)
        .order_by(Rating.created_at.desc())
    )
    ratings = ratings_result.scalars().all()

    # Enrich with details
    out = []
    for rating in ratings:
        details = await _get_rating_with_details(session, rating)
        if details:
            out.append(RatingWithDetailsResponse(**details))

    return out


@router.get("/booking/{booking_id}", response_model=list[RatingResponse])
async def get_ratings_for_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user_with_role),
    session: AsyncSession = Depends(get_session),
):
    """
    Get all ratings for a specific booking.
    User must be part of the booking to view ratings.
    """
    # Verify booking exists and user is part of it
    booking_result = await session.execute(
        select(Booking).where(Booking.id == booking_id)
    )
    booking = booking_result.scalar_one_or_none()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if current_user.id not in [booking.buyer_id, booking.leaser_id]:
        raise HTTPException(status_code=403, detail="You are not part of this booking")

    # Fetch ratings for this booking
    ratings_result = await session.execute(
        select(Rating)
        .where(Rating.booking_id == booking_id)
        .order_by(Rating.created_at.desc())
    )
    ratings = ratings_result.scalars().all()

    return [RatingResponse.model_validate(r) for r in ratings]


@router.get("/me/given", response_model=list[RatingWithDetailsResponse])
async def get_my_given_ratings(
    current_user: User = Depends(get_current_user_with_role),
    session: AsyncSession = Depends(get_session),
):
    """
    Get all ratings given by the current user.
    """
    ratings_result = await session.execute(
        select(Rating)
        .where(Rating.from_user_id == current_user.id)
        .order_by(Rating.created_at.desc())
    )
    ratings = ratings_result.scalars().all()

    out = []
    for rating in ratings:
        details = await _get_rating_with_details(session, rating)
        if details:
            out.append(RatingWithDetailsResponse(**details))

    return out


@router.get("/me/received", response_model=list[RatingWithDetailsResponse])
async def get_my_received_ratings(
    current_user: User = Depends(get_current_user_with_role),
    session: AsyncSession = Depends(get_session),
):
    """
    Get all ratings received by the current user.
    """
    ratings_result = await session.execute(
        select(Rating)
        .where(Rating.to_user_id == current_user.id)
        .order_by(Rating.created_at.desc())
    )
    ratings = ratings_result.scalars().all()

    out = []
    for rating in ratings:
        details = await _get_rating_with_details(session, rating)
        if details:
            out.append(RatingWithDetailsResponse(**details))

    return out


# Helper functions

async def _get_rating_with_details(session: AsyncSession, rating: Rating) -> dict:
    """Enrich rating with user names and event details."""
    # Fetch users
    users_result = await session.execute(
        select(User).where(User.id.in_([rating.from_user_id, rating.to_user_id]))
    )
    users = {u.id: u for u in users_result.scalars().all()}

    # Fetch booking to get event info
    booking_result = await session.execute(
        select(Booking).where(Booking.id == rating.booking_id)
    )
    booking = booking_result.scalar_one_or_none()

    event_name = None
    if booking:
        event_result = await session.execute(
            select(Event).where(Event.id == booking.event_id)
        )
        event = event_result.scalar_one_or_none()
        if event:
            event_name = event.name

    return {
        "id": rating.id,
        "from_user_id": rating.from_user_id,
        "to_user_id": rating.to_user_id,
        "booking_id": rating.booking_id,
        "score": rating.score,
        "comment": rating.comment,
        "created_at": rating.created_at,
        "from_user_name": users.get(rating.from_user_id).name if rating.from_user_id in users else None,
        "to_user_name": users.get(rating.to_user_id).name if rating.to_user_id in users else None,
        "event_name": event_name,
    }


async def _update_user_rating(session: AsyncSession, user_id: int):
    """Recalculate and update user's average rating and count."""
    # Calculate average rating and count
    result = await session.execute(
        select(
            func.avg(Rating.score).label("avg_score"),
            func.count(Rating.id).label("count")
        ).where(Rating.to_user_id == user_id)
    )
    row = result.one()
    avg_score = float(row.avg_score) if row.avg_score else 0.0
    count = row.count or 0

    # Update user
    user_result = await session.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()
    if user:
        user.rating_avg = round(avg_score, 2)
        user.rating_count = count
        await session.commit()
