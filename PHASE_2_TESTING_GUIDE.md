# Phase 2 Basic Testing Guide (Tasks 1.6 → 2.4)

This guide helps you run and test the SpotShare app through Phase 2.

---

## Prerequisites

- PostgreSQL running locally
- Python 3.10+ with dependencies installed
- Node.js 18+ for the frontend

---

## 1. Configure Environment

**Backend (.env):**

```bash
# Ensure FRONTEND_URL uses Vite's port (5173)
FRONTEND_URL=http://localhost:5173

# Database (adjust if needed)
DATABASE_URL=postgresql+asyncpg://kashish@localhost:5432/spotshare

# OAuth (you already have these)
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback
```

**Frontend (frontend/.env):**

```bash
VITE_API_URL=http://localhost:8000
```

---

## 2. Start Backend

```bash
cd /Users/kashish/Parking\ App
# Activate venv if you use one: source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Backend should be at `http://localhost:8000`. Check `http://localhost:8000/` for the health check.

---

## 3. Start Frontend

```bash
cd /Users/kashish/Parking\ App/frontend
npm install
npm run dev
```

Frontend should be at `http://localhost:5173` (Vite default).

---

## 4. Basic Test Flow

### Task 1.6 — Login & Auth Flow

1. Open `http://localhost:5173`
2. Click **Get Started** or **Login**
3. Click **Sign in with Google**
4. Complete Google OAuth
5. You should be redirected back to the app with a token in the URL fragment
6. If your account has no role yet, you’ll see the **Role Selection** page

### Task 1.7 — Role Selection

1. On the Role Selection page, choose **Buyer** or **Leaser**
2. Click **Continue**
3. You should be redirected to the Dashboard

### Task 2.4 — Leaser Dashboard & Listings

1. Log in as a **Leaser** (or log in and select Leaser on role selection)
2. Go to **Dashboard** → **My Listings** (or `/dashboard/listings`)
3. Click **Add Listing**
4. Fill in:
   - **Address** (e.g. `123 Main St, New York, NY`)
   - **Suggested Price** (e.g. `25`)
   - **Amenities** (Covered, EV Charging, Security)
   - **Availability** (optional date ranges)
5. Click **Create Listing**
6. The listing should appear in the list with geocoded lat/lng (Nominatim)
7. Use **Edit** to change details
8. Use **Deactivate** to soft-delete

---

## 5. API Quick Tests (curl)

Replace `YOUR_TOKEN` with a JWT from login.

**Get current user:**
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" http://localhost:8000/auth/me
```

**Create listing (Leaser only):**
```bash
curl -X POST http://localhost:8000/listings \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"address":"456 Oak Ave, San Francisco, CA","suggested_price":30,"availability":[],"amenities":{"covered":true,"ev":false,"security":true}}'
```

**Get my listings:**
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" http://localhost:8000/listings/me
```

---

## 6. What’s Implemented

| Task | Description |
|------|-------------|
| 1.6 | Login page with Google OAuth, AuthContext, protected routes |
| 1.7 | Role selection page (Buyer / Leaser) |
| 2.1 | ParkingListing model & Pydantic schemas |
| 2.2 | Listing CRUD: POST, GET /me, PUT, DELETE |
| 2.3 | Geocoding via Nominatim (OpenStreetMap) on create/update |
| 2.4 | Leaser Dashboard with Add Listing form and list with edit/delete |

---

## Troubleshooting

- **OAuth redirect shows backend URL instead of frontend:** Ensure `FRONTEND_URL=http://localhost:5173` in `.env`
- **CORS errors:** Backend CORS allows all origins in dev; ensure the frontend uses `http://localhost:5173`
- **401 on protected routes:** Token may be missing or expired; log in again
- **403 on listings:** User must have role `leaser` to access listing endpoints
- **Geocoding returns null:** Nominatim rate limits; try a clear address or add `GOOGLE_MAPS_API_KEY` for Google Geocoding
