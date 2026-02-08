"""Parking listing database model."""

from datetime import datetime
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Boolean
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from app.database import Base


class ParkingListing(Base):
    """Parking listing model for leaser spots."""

    __tablename__ = "parking_listings"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    leaser_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    address = Column(String(500), nullable=False)
    lat = Column(Float, nullable=True)
    lng = Column(Float, nullable=True)

    availability = Column(JSONB, default=list, nullable=False)  # [{"start": "2024-01-15", "end": "2024-01-15", "event_id": null}]
    amenities = Column(JSONB, default=dict, nullable=False)  # {"covered": false, "ev": false, "security": false}
    active_events = Column(JSONB, default=list, nullable=False)  # [event_id, ...] - events leaser accepted
    suggested_price = Column(Float, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def __repr__(self):
        return f"<ParkingListing(id={self.id}, address='{self.address[:30]}...', leaser_id={self.leaser_id})>"
