"""User Pydantic schemas for request/response validation."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from enum import Enum


class UserRole(str, Enum):
    """User role enumeration."""
    BUYER = "buyer"
    LEASER = "leaser"


class UserBase(BaseModel):
    """Base user schema with common fields."""
    
    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr


class UserCreate(BaseModel):
    """Schema for user creation (OAuth registration)."""
    
    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    oauth_provider: str = Field(..., min_length=1, max_length=50)
    oauth_id: str = Field(..., min_length=1, max_length=255)


class UserRoleUpdate(BaseModel):
    """Schema for updating user role (buyer/leaser selection)."""
    
    role: UserRole


class UserInDB(UserBase):
    """User schema with all database fields (internal use)."""
    
    id: int
    role: Optional[UserRole]
    oauth_provider: str
    oauth_id: str
    rating_avg: float
    rating_count: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class User(BaseModel):
    """User schema for API responses."""
    
    id: int
    name: str
    email: EmailStr
    role: Optional[UserRole]
    rating_avg: float
    rating_count: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class UserPublicProfile(BaseModel):
    """Public user profile schema (for displaying leaser info to buyers)."""
    
    id: int
    name: str
    rating_avg: float
    rating_count: int
    
    model_config = ConfigDict(from_attributes=True)
