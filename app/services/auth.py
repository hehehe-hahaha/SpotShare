"""Authentication service for OAuth and JWT management."""

from datetime import datetime, timedelta
from typing import Optional
import httpx
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.config.settings import get_settings
from app.models.user import User
from app.schemas.user import UserCreate

settings = get_settings()


class AuthService:
    """Service for handling OAuth and JWT operations."""

    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """
        Create a JWT access token.
        
        Args:
            data: Dictionary containing the data to encode in the token
            expires_delta: Optional custom expiration time
            
        Returns:
            Encoded JWT token as string
        """
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(
                minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
            )
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(
            to_encode,
            settings.SECRET_KEY,
            algorithm=settings.ALGORITHM
        )
        
        return encoded_jwt

    @staticmethod
    def decode_token(token: str) -> dict:
        """
        Decode and verify a JWT token.
        
        Args:
            token: JWT token string
            
        Returns:
            Decoded token payload
            
        Raises:
            JWTError: If token is invalid or expired
        """
        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM]
            )
            return payload
        except JWTError:
            raise

    @staticmethod
    async def exchange_google_code_for_token(code: str) -> dict:
        """
        Exchange Google OAuth authorization code for access token.
        
        Args:
            code: Authorization code from Google
            
        Returns:
            Dictionary containing access token and user info
            
        Raises:
            Exception: If token exchange fails
        """
        token_url = "https://oauth2.googleapis.com/token"
        
        data = {
            "code": code,
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code",
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(token_url, data=data)
            
            if response.status_code != 200:
                raise Exception(f"Failed to exchange code for token: {response.text}")
            
            return response.json()

    @staticmethod
    async def get_google_user_info(access_token: str) -> dict:
        """
        Get user information from Google using access token.
        
        Args:
            access_token: Google OAuth access token
            
        Returns:
            Dictionary containing user profile information
            
        Raises:
            Exception: If fetching user info fails
        """
        userinfo_url = "https://www.googleapis.com/oauth2/v2/userinfo"
        
        headers = {"Authorization": f"Bearer {access_token}"}
        
        async with httpx.AsyncClient() as client:
            response = await client.get(userinfo_url, headers=headers)
            
            if response.status_code != 200:
                raise Exception(f"Failed to get user info: {response.text}")
            
            return response.json()

    @staticmethod
    async def get_or_create_user(
        session: AsyncSession,
        oauth_provider: str,
        oauth_id: str,
        email: str,
        name: str
    ) -> User:
        """
        Get existing user or create a new one from OAuth data.
        
        Args:
            session: Database session
            oauth_provider: OAuth provider name (e.g., "google")
            oauth_id: User ID from OAuth provider
            email: User email
            name: User name
            
        Returns:
            User object from database
        """
        # Try to find existing user by OAuth ID
        result = await session.execute(
            select(User).where(
                User.oauth_provider == oauth_provider,
                User.oauth_id == oauth_id
            )
        )
        user = result.scalar_one_or_none()
        
        if user:
            return user
        
        # Try to find by email (user might have signed up with different provider)
        result = await session.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()
        
        if user:
            # Update OAuth credentials
            user.oauth_provider = oauth_provider
            user.oauth_id = oauth_id
            await session.commit()
            await session.refresh(user)
            return user
        
        # Create new user
        new_user = User(
            name=name,
            email=email,
            oauth_provider=oauth_provider,
            oauth_id=oauth_id,
        )
        
        session.add(new_user)
        await session.commit()
        await session.refresh(new_user)
        
        return new_user

    @staticmethod
    def get_google_oauth_url(state: str = "") -> str:
        """
        Generate Google OAuth authorization URL.
        
        Args:
            state: Optional state parameter for CSRF protection
            
        Returns:
            Google OAuth URL for user authorization
        """
        base_url = "https://accounts.google.com/o/oauth2/v2/auth"
        
        params = {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "response_type": "code",
            "scope": "openid email profile",
            "access_type": "offline",
            "prompt": "select_account",  # Always show account picker so user can choose different account
            "state": state,
        }
        
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        return f"{base_url}?{query_string}"
