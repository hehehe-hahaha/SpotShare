"""Authentication dependencies for protected routes."""

from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_session
from app.models.user import User, UserRole
from app.services.auth import AuthService

# HTTP Bearer token scheme
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: AsyncSession = Depends(get_session)
) -> User:
    """
    Dependency to get the current authenticated user from JWT token.
    
    Args:
        credentials: HTTP Bearer token credentials
        session: Database session
        
    Returns:
        Current authenticated user
        
    Raises:
        HTTPException: If token is invalid or user not found
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Extract token from credentials
        token = credentials.credentials
        
        # Decode token
        payload = AuthService.decode_token(token)
        user_id: Optional[int] = payload.get("sub")
        
        if user_id is None:
            raise credentials_exception
            
    except JWTError:
        raise credentials_exception
    
    # Get user from database
    result = await session.execute(
        select(User).where(User.id == int(user_id))
    )
    user = result.scalar_one_or_none()
    
    if user is None:
        raise credentials_exception
    
    return user


async def get_current_user_with_role(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to ensure the current user has selected a role.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Current user with role
        
    Raises:
        HTTPException: If user has not selected a role
    """
    if current_user.role is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Please select a role (buyer or leaser) before accessing this resource"
        )
    
    return current_user


async def require_role(required_role: UserRole):
    """
    Dependency factory to require a specific user role.
    
    Args:
        required_role: The role required to access the endpoint
        
    Returns:
        Dependency function that checks for the required role
    """
    async def role_checker(
        current_user: User = Depends(get_current_user_with_role)
    ) -> User:
        if current_user.role != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"This endpoint requires {required_role.value} role"
            )
        return current_user
    
    return role_checker


# Convenience dependencies for specific roles
async def require_leaser(
    current_user: User = Depends(get_current_user_with_role)
) -> User:
    """Dependency to require leaser role."""
    if current_user.role != UserRole.LEASER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This endpoint requires leaser role"
        )
    return current_user


async def require_buyer(
    current_user: User = Depends(get_current_user_with_role)
) -> User:
    """Dependency to require buyer role."""
    if current_user.role != UserRole.BUYER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This endpoint requires buyer role"
        )
    return current_user
