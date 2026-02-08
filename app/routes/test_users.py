"""Test endpoints for User model (Task 1.3 testing)."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_session
from app.models import User, UserRole
from app.schemas import User as UserSchema, UserCreate

router = APIRouter(prefix="/test/users", tags=["Test - Users"])


@router.post("/", response_model=UserSchema)
async def create_test_user(
    user_data: UserCreate,
    session: AsyncSession = Depends(get_session)
):
    """
    Create a test user (for Task 1.3 testing).
    
    Example request body:
    {
        "name": "John Doe",
        "email": "john@example.com",
        "oauth_provider": "google",
        "oauth_id": "google_12345"
    }
    """
    # Check if user with this email already exists
    result = await session.execute(
        select(User).where(User.email == user_data.email)
    )
    existing_user = result.scalar_one_or_none()
    
    if existing_user:
        raise HTTPException(status_code=400, detail="User with this email already exists")
    
    # Create new user
    new_user = User(
        name=user_data.name,
        email=user_data.email,
        oauth_provider=user_data.oauth_provider,
        oauth_id=user_data.oauth_id,
    )
    
    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)
    
    return new_user


@router.get("/", response_model=list[UserSchema])
async def get_all_users(session: AsyncSession = Depends(get_session)):
    """Get all users (for Task 1.3 testing)."""
    result = await session.execute(select(User))
    users = result.scalars().all()
    return users


@router.get("/{user_id}", response_model=UserSchema)
async def get_user_by_id(
    user_id: int,
    session: AsyncSession = Depends(get_session)
):
    """Get a specific user by ID (for Task 1.3 testing)."""
    result = await session.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user


@router.patch("/{user_id}/role", response_model=UserSchema)
async def update_user_role(
    user_id: int,
    role: UserRole,
    session: AsyncSession = Depends(get_session)
):
    """
    Update user role (for Task 1.3 testing - simulates role selection).
    
    Query parameter: role=buyer or role=leaser
    """
    result = await session.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.role = role
    await session.commit()
    await session.refresh(user)
    
    return user


@router.delete("/{user_id}")
async def delete_user(
    user_id: int,
    session: AsyncSession = Depends(get_session)
):
    """Delete a user (for Task 1.3 testing)."""
    result = await session.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    await session.delete(user)
    await session.commit()
    
    return {"message": f"User {user_id} deleted successfully"}
