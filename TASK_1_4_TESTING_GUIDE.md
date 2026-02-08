# Task 1.4 - OAuth 2.0 Authentication Testing Guide

## Overview
Task 1.4 implements Google OAuth 2.0 authentication with JWT token generation, protected routes, and role selection for the SpotShare API.

## What Was Implemented

### 1. Dependencies Added
- `python-jose[cryptography]` - JWT token creation and validation
- `passlib[bcrypt]` - Password hashing utilities (for future use)
- `httpx` - Async HTTP client for OAuth requests

### 2. New Files Created
- `app/schemas/auth.py` - Authentication schemas (Token, TokenData, GoogleOAuthCallback)
- `app/services/auth.py` - Auth service with OAuth and JWT methods
- `app/dependencies/auth.py` - Auth dependencies for route protection
- `app/routes/auth.py` - Authentication endpoints

### 3. Configuration Updates
- `.env.example` - Added OAuth configuration variables
- `app/config/settings.py` - Added OAuth and JWT settings
- `app/main.py` - Registered auth routes

## Prerequisites

### 1. Set Up Google OAuth Credentials

Before testing, you need to create Google OAuth credentials:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Google+ API:
   - Go to "APIs & Services" > "Library"
   - Search for "Google+ API" and enable it
4. Create OAuth 2.0 credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Choose "Web application"
   - Add authorized redirect URI: `http://localhost:8000/auth/google/callback`
   - Click "Create"
5. Copy the Client ID and Client Secret

### 2. Update Your .env File

Update your `.env` file with the Google OAuth credentials:

```bash
# Add these lines to your .env file
GOOGLE_CLIENT_ID=your-actual-google-client-id-here
GOOGLE_CLIENT_SECRET=your-actual-google-client-secret-here
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback
FRONTEND_URL=http://localhost:3000

# Make sure SECRET_KEY is set to a secure value
SECRET_KEY=your-secure-secret-key-here-generate-with-openssl-rand-hex-32
```

### 3. Ensure PostgreSQL is Running

Make sure your PostgreSQL database is running and accessible:

```bash
# Check if PostgreSQL is running
psql -U postgres -h localhost -c "SELECT version();"

# If not running, start it (macOS with Homebrew)
brew services start postgresql

# Create the database if it doesn't exist
psql -U postgres -c "CREATE DATABASE spotshare;"
```

## Testing Methods

### Method 1: Manual Browser Testing (Recommended for OAuth)

Since OAuth requires browser redirects, this is the best way to test the full flow:

#### Step 1: Start the Server

```bash
cd /Users/kashish/Parking\ App
source venv/bin/activate
uvicorn app.main:main --reload --host 0.0.0.0 --port 8000
```

#### Step 2: Test OAuth Login Flow

1. Open your browser and go to: `http://localhost:8000/auth/google/login`
2. You'll be redirected to Google's login page
3. Sign in with your Google account
4. Grant permissions when prompted
5. You'll be redirected back to: `http://localhost:3000/auth/callback?token=<JWT_TOKEN>&needs_role=true`
   - Note: Since frontend isn't built yet, this will show an error, but that's expected
   - Copy the JWT token from the URL

#### Step 3: Test Getting Current User Info

Use the JWT token from Step 2:

```bash
# Replace <YOUR_JWT_TOKEN> with the actual token from the URL
curl -X GET "http://localhost:8000/auth/me" \
  -H "Authorization: Bearer <YOUR_JWT_TOKEN>"
```

Expected response:
```json
{
  "id": 1,
  "name": "Your Name",
  "email": "your.email@gmail.com",
  "role": null,
  "rating_avg": 0.0,
  "rating_count": 0,
  "created_at": "2024-02-07T..."
}
```

#### Step 4: Test Role Selection

Update the user's role to "buyer":

```bash
curl -X PATCH "http://localhost:8000/auth/me/role" \
  -H "Authorization: Bearer <YOUR_JWT_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"role": "buyer"}'
```

Expected response:
```json
{
  "id": 1,
  "name": "Your Name",
  "email": "your.email@gmail.com",
  "role": "buyer",
  "rating_avg": 0.0,
  "rating_count": 0,
  "created_at": "2024-02-07T..."
}
```

Or set role to "leaser":

```bash
curl -X PATCH "http://localhost:8000/auth/me/role" \
  -H "Authorization: Bearer <YOUR_JWT_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"role": "leaser"}'
```

#### Step 5: Test Logout

```bash
curl -X POST "http://localhost:8000/auth/logout" \
  -H "Authorization: Bearer <YOUR_JWT_TOKEN>"
```

Expected response:
```json
{
  "message": "Successfully logged out. Please remove token from client storage."
}
```

### Method 2: Testing Protected Routes

The authentication system includes several dependency functions for protecting routes:

#### Test with Invalid Token

```bash
# Try to access /auth/me with invalid token
curl -X GET "http://localhost:8000/auth/me" \
  -H "Authorization: Bearer invalid_token_here"
```

Expected response (401 Unauthorized):
```json
{
  "detail": "Could not validate credentials"
}
```

#### Test with No Token

```bash
# Try to access /auth/me without token
curl -X GET "http://localhost:8000/auth/me"
```

Expected response (403 Forbidden):
```json
{
  "detail": "Not authenticated"
}
```

### Method 3: Using FastAPI Interactive Docs

1. Start the server (see Step 1 above)
2. Open browser to: `http://localhost:8000/docs`
3. You'll see all endpoints including the new auth endpoints:
   - `GET /auth/google/login` - Initiate OAuth login
   - `GET /auth/google/callback` - OAuth callback handler
   - `GET /auth/me` - Get current user info (requires auth)
   - `PATCH /auth/me/role` - Update user role (requires auth)
   - `POST /auth/logout` - Logout endpoint

4. To test protected endpoints in the docs:
   - First, get a JWT token by going through the OAuth flow (Method 1, Steps 1-2)
   - Click the "Authorize" button at the top right
   - Enter: `Bearer <YOUR_JWT_TOKEN>`
   - Click "Authorize"
   - Now you can test protected endpoints directly in the UI

## Testing Future Protected Routes

When you create new routes that require authentication, use these dependencies:

### Example: Endpoint Requiring Any Authenticated User

```python
from app.dependencies.auth import get_current_user

@router.get("/some-protected-route")
async def protected_route(current_user: User = Depends(get_current_user)):
    return {"message": f"Hello {current_user.name}"}
```

### Example: Endpoint Requiring User with Role

```python
from app.dependencies.auth import get_current_user_with_role

@router.get("/route-needing-role")
async def route_with_role(current_user: User = Depends(get_current_user_with_role)):
    return {"message": f"Hello {current_user.role} user"}
```

### Example: Endpoint Requiring Leaser Role

```python
from app.dependencies.auth import require_leaser

@router.post("/listings")
async def create_listing(current_user: User = Depends(require_leaser)):
    return {"message": "Only leasers can create listings"}
```

### Example: Endpoint Requiring Buyer Role

```python
from app.dependencies.auth import require_buyer

@router.post("/bookings")
async def create_booking(current_user: User = Depends(require_buyer)):
    return {"message": "Only buyers can create bookings"}
```

## Troubleshooting

### Issue: OAuth redirect fails

**Solution:** Make sure the redirect URI in Google Cloud Console exactly matches:
```
http://localhost:8000/auth/google/callback
```

### Issue: "Could not validate credentials" error

**Possible causes:**
1. Token expired (tokens expire after 7 days by default)
2. Token is invalid or malformed
3. SECRET_KEY in .env doesn't match the one used to create the token

**Solution:** Get a new token by going through the OAuth flow again

### Issue: "Failed to get access token from Google"

**Possible causes:**
1. Invalid Google Client ID or Secret
2. Authorization code already used (codes are single-use)

**Solution:** Check your .env configuration and try the OAuth flow again

### Issue: Database connection error

**Solution:** Make sure PostgreSQL is running and the DATABASE_URL in .env is correct

## Verification Checklist

- [ ] Dependencies installed successfully
- [ ] Google OAuth credentials created and added to .env
- [ ] Server starts without errors
- [ ] OAuth login redirects to Google
- [ ] After Google login, redirects to frontend URL with token
- [ ] Can get user info with valid token
- [ ] Cannot access protected routes without token
- [ ] Can update user role from null to buyer/leaser
- [ ] JWT token validation works correctly
- [ ] User persisted in database after OAuth login

## Next Steps

Once Task 1.4 is verified:
- Task 1.5: Frontend Project Scaffold
- Task 1.6: Login Page & Auth Flow (Frontend)
- Task 1.7: Role Selection Page (Frontend)

The backend authentication is now complete and ready for frontend integration!

## Security Notes

1. **SECRET_KEY**: Generate a secure secret key for production:
   ```bash
   openssl rand -hex 32
   ```

2. **Token Expiration**: Default is 7 days (10080 minutes). Adjust ACCESS_TOKEN_EXPIRE_MINUTES in .env for production

3. **CORS**: Currently set to allow all origins (`*`). Update in production to only allow your frontend domain

4. **HTTPS**: In production, use HTTPS for all OAuth redirects and API calls

5. **Token Storage**: Frontend should store JWT tokens securely (httpOnly cookies or secure storage, not localStorage for production)
