# Quick Test Guide for Task 1.4

## 1. Quick Automated Test (No OAuth Setup Needed)

Run this to verify JWT functionality works:

```bash
cd /Users/kashish/Parking\ App
source venv/bin/activate
python test_auth_quick.py
```

Expected output: ✅ All tests passed!

---

## 2. Test with API Endpoints (Server Already Running)

The server is currently running on `http://localhost:8000`

### Check Available Endpoints

Open in your browser:
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/

You should see these auth endpoints:
- `GET /auth/google/login` - Start OAuth flow
- `GET /auth/google/callback` - OAuth callback
- `GET /auth/me` - Get current user (requires auth)
- `PATCH /auth/me/role` - Update user role (requires auth)
- `POST /auth/logout` - Logout

---

## 3. Simple Endpoint Tests (Without OAuth)

### Test 1: Health Check
```bash
curl http://localhost:8000/
```

Expected: `{"status":"healthy","app":"SpotShare API","version":"0.1.0"}`

### Test 2: Try Protected Endpoint Without Token (Should Fail)
```bash
curl http://localhost:8000/auth/me
```

Expected: `{"detail":"Not authenticated"}` (403 error)

### Test 3: Try with Invalid Token (Should Fail)
```bash
curl -H "Authorization: Bearer fake_token" http://localhost:8000/auth/me
```

Expected: `{"detail":"Could not validate credentials"}` (401 error)

---

## 4. Full OAuth Testing (Requires Google OAuth Setup)

If you want to test the complete OAuth flow:

1. **Set up Google OAuth credentials** (takes ~5 minutes):
   - Go to https://console.cloud.google.com/
   - Create project → Enable Google+ API → Create OAuth credentials
   - Add redirect URI: `http://localhost:8000/auth/google/callback`
   - Copy Client ID and Secret

2. **Update .env file**:
   ```bash
   GOOGLE_CLIENT_ID=your-real-client-id-here
   GOOGLE_CLIENT_SECRET=your-real-client-secret-here
   ```

3. **Test OAuth flow**:
   - Open browser: http://localhost:8000/auth/google/login
   - Sign in with Google
   - You'll be redirected with a JWT token in the URL
   - Copy the token and use it for authenticated requests

4. **Example authenticated request**:
   ```bash
   # Replace YOUR_TOKEN with the actual token from OAuth
   curl -H "Authorization: Bearer YOUR_TOKEN" http://localhost:8000/auth/me
   ```

5. **Set user role**:
   ```bash
   curl -X PATCH http://localhost:8000/auth/me/role \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"role": "buyer"}'
   ```

---

## Summary of What Works Now

✅ **JWT Token Generation** - Tokens can be created and validated  
✅ **Google OAuth Flow** - Login endpoints configured (needs Google credentials)  
✅ **Protected Routes** - Middleware to require authentication  
✅ **Role Management** - Users can select buyer/leaser role  
✅ **Auth Dependencies** - Ready for use in future endpoints  

---

## Next Steps

You can now:
1. Continue with **Task 1.5** - Frontend Project Scaffold
2. Or test the full OAuth flow (requires Google setup - see section 4)

For detailed testing instructions, see: **TASK_1_4_TESTING_GUIDE.md**
