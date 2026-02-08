"""Authentication Pydantic schemas."""

from pydantic import BaseModel


class Token(BaseModel):
    """JWT token response schema."""
    
    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Data extracted from JWT token."""
    
    user_id: int | None = None


class GoogleOAuthCallback(BaseModel):
    """Schema for Google OAuth callback parameters."""
    
    code: str
    state: str | None = None
