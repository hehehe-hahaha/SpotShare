"""Notification Pydantic schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class NotificationResponse(BaseModel):
    """Schema for notification API response."""

    id: int
    leaser_id: int
    event_id: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class NotificationWithEventResponse(NotificationResponse):
    """Notification with event details for leaser dashboard."""

    event_name: Optional[str] = None
    event_date: Optional[datetime] = None
    venue_address: Optional[str] = None
    distance_miles: Optional[float] = None


class NotificationAction(BaseModel):
    """Schema for accept/decline action."""

    action: str = Field(..., pattern="^(accept|decline)$")
