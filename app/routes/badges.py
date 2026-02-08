"""Badge routes for gamification."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.models.user import User
from app.dependencies.auth import get_current_user_with_role
from app.services.gamification import get_user_badges, check_and_award_leaser_badges, check_and_award_buyer_badges

router = APIRouter(prefix="/badges", tags=["Badges"])


@router.get("/me")
async def get_my_badges(
    current_user: User = Depends(get_current_user_with_role),
    session: AsyncSession = Depends(get_session),
):
    """
    Get all badges earned by the current user.
    Also triggers a check to award any newly qualified badges.
    """
    # Check for new badges
    if current_user.role == "leaser":
        await check_and_award_leaser_badges(session, current_user.id)
    else:
        await check_and_award_buyer_badges(session, current_user.id)

    # Get all badges
    badges = await get_user_badges(session, current_user.id)
    return badges


@router.get("/user/{user_id}")
async def get_user_badges_by_id(
    user_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Get all badges earned by a specific user (public)."""
    badges = await get_user_badges(session, user_id)
    return badges
