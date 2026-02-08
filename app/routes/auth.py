"""Authentication routes for OAuth login and user management."""

from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from fastapi.responses import RedirectResponse, HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.schemas.auth import Token
from app.schemas.user import UserRoleUpdate, User as UserSchema
from app.services.auth import AuthService
from app.dependencies.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.get("/google/login")
async def google_login():
    """
    Initiate Google OAuth login flow.
    
    Redirects the user to Google's OAuth consent screen.
    
    Returns:
        Redirect to Google OAuth URL
    """
    oauth_url = AuthService.get_google_oauth_url()
    return RedirectResponse(url=oauth_url)


@router.get("/google/callback")
async def google_callback(
    request: Request,
    code: str | None = Query(None, description="Authorization code from Google"),
    error: str | None = Query(None, description="Error from Google OAuth"),
    session: AsyncSession = Depends(get_session)
):
    """
    Handle Google OAuth callback.
    
    Exchanges the authorization code for an access token, retrieves user info,
    and creates/updates the user in the database. Returns a JWT token.
    
    Args:
        code: Authorization code from Google
        error: Error from Google (if user denied or OAuth failed)
        session: Database session
        
    Returns:
        Redirect to frontend with JWT token in URL fragment
        
    Raises:
        HTTPException: If OAuth flow fails
    """
    # Handle Google OAuth errors (user denied, invalid request, etc.)
    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Google OAuth error: {error}. Please try signing in again."
        )
    
    # Handle missing code (direct visit or improper redirect)
    if not code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing authorization code. Please start the login flow by visiting /auth/google/login first."
        )
    
    try:
        # Exchange code for access token
        token_data = await AuthService.exchange_google_code_for_token(code)
        access_token = token_data.get("access_token")
        
        if not access_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get access token from Google"
            )
        
        # Get user info from Google
        user_info = await AuthService.get_google_user_info(access_token)
        
        # Extract user details
        oauth_id = user_info.get("id")
        email = user_info.get("email")
        name = user_info.get("name", email.split("@")[0])
        
        if not oauth_id or not email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get user info from Google"
            )
        
        # Get or create user in database
        user = await AuthService.get_or_create_user(
            session=session,
            oauth_provider="google",
            oauth_id=oauth_id,
            email=email,
            name=name
        )
        
        # Create JWT token
        jwt_token = AuthService.create_access_token(data={"sub": str(user.id)})
        
        # Redirect to frontend with token in URL fragment (for OAuth callback)
        from app.config.settings import get_settings
        settings = get_settings()
        frontend_url = settings.FRONTEND_URL.rstrip("/")
        needs_role = "true" if user.role is None else "false"
        redirect_url = f"{frontend_url}/auth/callback#token={jwt_token}&needs_role={needs_role}"
        
        return RedirectResponse(url=redirect_url)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"OAuth authentication failed: {str(e)}"
        )


@router.get("/success", response_class=HTMLResponse)
async def auth_success(
    token: str = Query(..., description="JWT token"),
    needs_role: str = Query("false", description="Whether user needs to select role")
):
    """
    Success page shown after OAuth login.
    Displays the JWT token for testing until the frontend is built.
    """
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Login Successful - SpotShare</title>
        <style>
            body {{ font-family: system-ui, sans-serif; max-width: 600px; margin: 2rem auto; padding: 2rem; background: #1a1a1a; color: #eee; }}
            h1 {{ color: #4ade80; }}
            .token {{ background: #333; padding: 1rem; border-radius: 8px; word-break: break-all; font-size: 0.85rem; margin: 1rem 0; }}
            .copy-btn {{ background: #4ade80; color: #1a1a1a; border: none; padding: 0.5rem 1rem; border-radius: 6px; cursor: pointer; font-weight: bold; }}
            .copy-btn:hover {{ background: #22c55e; }}
            .info {{ background: #2a2a2a; padding: 1rem; border-radius: 8px; margin: 1rem 0; font-size: 0.9rem; }}
            code {{ background: #444; padding: 0.2rem 0.4rem; border-radius: 4px; }}
        </style>
    </head>
    <body>
        <h1>✅ Login Successful!</h1>
        <p>You're authenticated. Here's your token for API testing:</p>
        <div class="token" id="token">{token}</div>
        <button class="copy-btn" onclick="navigator.clipboard.writeText(document.getElementById('token').textContent); this.textContent='Copied!'">Copy Token</button>
        <div class="info">
            <p><strong>needs_role:</strong> {needs_role}</p>
            <p>Use this token in the <code>Authorization: Bearer YOUR_TOKEN</code> header to access protected endpoints.</p>
            <p>Example: <code>curl -H "Authorization: Bearer YOUR_TOKEN" http://localhost:8000/auth/me</code></p>
        </div>
    </body>
    </html>
    """
    return html


@router.get("/me", response_model=UserSchema)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """
    Get current authenticated user's information.
    
    Requires valid JWT token in Authorization header.
    
    Args:
        current_user: Current authenticated user from JWT
        
    Returns:
        Current user's profile information
    """
    return current_user


@router.patch("/me/role", response_model=UserSchema)
async def update_user_role(
    role_update: UserRoleUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    """
    Update the current user's role (buyer or leaser).
    
    This endpoint is typically called after first login to set the user's role.
    Users can also switch roles later if needed.
    
    Args:
        role_update: New role selection
        current_user: Current authenticated user
        session: Database session
        
    Returns:
        Updated user information
    """
    # Update user role
    current_user.role = role_update.role
    
    # Commit changes
    await session.commit()
    await session.refresh(current_user)
    
    return current_user


@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """
    Logout endpoint (client-side token removal).
    
    Since we're using stateless JWT tokens, the actual logout happens on the client side
    by removing the token from storage. This endpoint is provided for consistency and
    can be extended to implement token blacklisting if needed.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Success message
    """
    return {"message": "Successfully logged out. Please remove token from client storage."}
