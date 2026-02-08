"""Badge database model for gamification."""

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, JSON
from sqlalchemy.sql import func
from app.database import Base


class UserBadge(Base):
    """User badge model for tracking achievements."""

    __tablename__ = "user_badges"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    badge_type = Column(String(50), nullable=False, index=True)
    badge_name = Column(String(100), nullable=False)
    badge_description = Column(String(255), nullable=True)
    badge_icon = Column(String(50), nullable=True)  # Emoji or icon identifier
    badge_metadata = Column(JSON, nullable=True)  # Additional badge-specific data
    earned_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def __repr__(self):
        return f"<UserBadge(id={self.id}, user_id={self.user_id}, badge_type='{self.badge_type}')>"
