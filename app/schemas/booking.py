"""Booking Pydantic schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class BookingCreate(BaseModel):
    """Schema for creating a booking."""

    listing_id: int
    event_id: int


class BookingResponse(BaseModel):
    """Schema for booking API response."""

    id: int
    buyer_id: int
    leaser_id: int
    listing_id: int
    event_id: int
    status: str
    booked_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BookingWithDetailsResponse(BaseModel):
    """Booking with listing, event, and counterparty details for display."""

    id: int
    buyer_id: int
    leaser_id: int
    listing_id: int
    event_id: int
    status: str
    booked_at: datetime
    # Enriched fields
    listing_address: Optional[str] = None
    event_name: Optional[str] = None
    event_date: Optional[datetime] = None
    venue_address: Optional[str] = None
    walking_distance_miles: Optional[float] = None
    suggested_price: Optional[float] = None
    amenities: Optional[dict] = None
    leaser_name: Optional[str] = None
    buyer_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
