"""Parking listing Pydantic schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class AvailabilityRange(BaseModel):
    """Date range for when a listing is available."""

    start: str  # YYYY-MM-DD
    end: str  # YYYY-MM-DD
    event_id: Optional[int] = None


class ListingAmenities(BaseModel):
    """Amenities for a parking listing."""

    covered: bool = False
    ev: bool = False
    security: bool = False


class ListingCreate(BaseModel):
    """Schema for creating a parking listing."""

    address: str = Field(..., min_length=1, max_length=500)
    availability: list[dict] = Field(default_factory=list, description="List of {start, end, event_id?}")
    amenities: dict = Field(default_factory=dict, description="{covered, ev, security}")
    suggested_price: float = Field(..., ge=0)


class ListingUpdate(BaseModel):
    """Schema for updating a parking listing."""

    address: Optional[str] = Field(None, min_length=1, max_length=500)
    availability: Optional[list[dict]] = None
    amenities: Optional[dict] = None
    suggested_price: Optional[float] = Field(None, ge=0)
    is_active: Optional[bool] = None


class ListingResponse(BaseModel):
    """Schema for listing API response."""

    id: int
    leaser_id: int
    address: str
    lat: Optional[float]
    lng: Optional[float]
    availability: list
    amenities: dict
    suggested_price: float
    is_active: bool
    active_events: list = []
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PublicListingResponse(BaseModel):
    """Schema for public/buyer listing search (event-scoped)."""

    id: int
    leaser_id: int
    address: str
    lat: Optional[float]
    lng: Optional[float]
    suggested_price: float
    amenities: dict
    walking_distance_miles: Optional[float] = None
    leaser_rating_avg: float = 0.0
    leaser_rating_count: int = 0

    model_config = ConfigDict(from_attributes=True)
