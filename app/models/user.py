"""User database model."""

from datetime import datetime
from sqlalchemy import Column, DateTime, Float, Integer, String, Enum as SQLEnum
from sqlalchemy.sql import func
from app.database import Base
import enum


class UserRole(str, enum.Enum):
    """User role enumeration."""
    BUYER = "buyer"
    LEASER = "leaser"


class User(Base):
    """User model for OAuth authentication and profile management."""
    
    __tablename__ = "users"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Profile information
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    
    # Role (buyer or leaser)
    role = Column(SQLEnum(UserRole), nullable=True)  # Set after first login
    
    # OAuth authentication
    oauth_provider = Column(String(50), nullable=False)  # e.g., "google", "facebook", "apple"
    oauth_id = Column(String(255), nullable=False)  # Provider's user ID
    
    # Rating information
    rating_avg = Column(Float, default=0.0, nullable=False)
    rating_count = Column(Integer, default=0, nullable=False)
    
    # Timestamp
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    
    def __repr__(self):
        """String representation of User."""
        return f"<User(id={self.id}, email='{self.email}', name='{self.name}', role='{self.role}')>"
