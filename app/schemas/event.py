"""Event Pydantic schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class EventCreate(BaseModel):
    """Schema for creating an event."""

    name: str = Field(..., min_length=1, max_length=255)
    venue_address: str = Field(..., min_length=1, max_length=500)
    lat: Optional[float] = None
    lng: Optional[float] = None
    date: datetime
    radius_miles: float = Field(default=1.0, ge=0.1, le=50)


class EventUpdate(BaseModel):
    """Schema for updating an event."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    venue_address: Optional[str] = Field(None, min_length=1, max_length=500)
    lat: Optional[float] = None
    lng: Optional[float] = None
    date: Optional[datetime] = None
    radius_miles: Optional[float] = Field(None, ge=0.1, le=50)


class EventResponse(BaseModel):
    """Schema for event API response."""

    id: int
    name: str
    venue_address: str
    lat: Optional[float]
    lng: Optional[float]
    date: datetime
    radius_miles: float
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
