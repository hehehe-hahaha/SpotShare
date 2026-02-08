"""Health check endpoint."""

from fastapi import APIRouter
from app.config.settings import get_settings

router = APIRouter()
settings = get_settings()


@router.get("/")
async def health_check():
    """
    Health check endpoint.
    
    Returns basic information about the API status to verify
    the server is running correctly.
    
    Returns:
        dict: Health status information
    """
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": "0.1.0"
    }
