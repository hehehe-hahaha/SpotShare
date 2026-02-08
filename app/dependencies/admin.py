"""Admin dependency for protected routes."""

from fastapi import Depends, HTTPException, status
from app.config.settings import get_settings
from app.models.user import User
from app.dependencies.auth import get_current_user


async def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """
    Dependency to ensure the current user is an admin.
    Admin status is determined by email being in ADMIN_EMAILS env var.
    """
    settings = get_settings()
    admin_emails = [e.strip().lower() for e in settings.ADMIN_EMAILS.split(",") if e.strip()]
    if not admin_emails:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Admin access not configured"
        )
    if current_user.email.lower() not in admin_emails:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user
