"""Rating Pydantic schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class RatingCreate(BaseModel):
    """Schema for creating a rating."""

    booking_id: int
    to_user_id: int
    score: int = Field(..., ge=1, le=5, description="Rating score from 1 to 5 stars")
    comment: Optional[str] = Field(None, max_length=500, description="Optional comment about the experience")


class RatingResponse(BaseModel):
    """Schema for rating API response."""

    id: int
    from_user_id: int
    to_user_id: int
    booking_id: int
    score: int
    comment: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RatingWithDetailsResponse(BaseModel):
    """Rating with user details for display."""

    id: int
    from_user_id: int
    to_user_id: int
    booking_id: int
    score: int
    comment: Optional[str] = None
    created_at: datetime
    # Enriched fields
    from_user_name: Optional[str] = None
    to_user_name: Optional[str] = None
    event_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
