# Phase 5 — Booking Flow Testing Guide

## What Was Implemented

### Task 5.1 — Booking Model & Schema
- `Booking` model: id, buyer_id, leaser_id, listing_id, event_id, status (confirmed/cancelled), booked_at
- Pydantic schemas: `BookingCreate`, `BookingResponse`, `BookingWithDetailsResponse`
- Extended `Notification` model with `notification_type` (event_invite/booking) and `booking_id` for leaser alerts

### Task 5.2 — Booking Endpoint
- `POST /bookings` — create a booking (buyer only)
- Validates: listing exists, is active, leaser accepted event, not already booked
- On success: creates booking, creates notification for leaser
- `GET /listings?event_id=X` excludes already-booked spots from results

### Task 5.3 — Booking Confirmation Page (Frontend)
- After successful booking, redirects to `/dashboard/bookings` with confirmation banner
- Shows spot address, leaser name, event name, walking distance, amenities
- "My Bookings" section for buyers (linked from Dashboard)

### Task 5.4 — Leaser Booking Notifications
- When a booking is made, a notification is created for the leaser
- `GET /bookings/me` — leaser sees their booked spots with renter info
- Bookings section on Leaser Dashboard (and "My Bookings" page)

---

## Prerequisites

1. **Backend**: PostgreSQL running, `.env` configured
2. **Frontend**: `npm install` in `frontend/`
3. Complete Phase 1–4 setup (auth, listings, events, notifications)

---

## Start Services

```bash
# Terminal 1: Backend
cd /path/to/Parking\ App
source venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Terminal 2: Frontend
cd /path/to/Parking\ App/frontend
npm run dev
```

Open http://localhost:5173

---

## Testing Phase 5

### 1. Setup: Leaser with accepted event

1. Log in as **Leaser** (or create a new user and select Leaser)
2. Go to **My Listings** → Add a listing:
   - Address near an event venue (e.g. `Union Square, San Francisco, CA`)
   - Price: e.g. `25`
   - Add availability
3. Create an event (admin) or use existing:
   ```bash
   curl -X POST http://localhost:8000/events \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer ADMIN_JWT" \
     -d '{
       "name": "Tech Conference 2025",
       "venue_address": "Moscone Center, San Francisco",
       "date": "2025-02-25T09:00:00Z",
       "radius_miles": 2
     }'
   ```
4. Trigger notification job (admin):
   ```bash
   curl -X POST http://localhost:8000/events/_run-notification-job \
     -H "Authorization: Bearer ADMIN_JWT"
   ```
5. As Leaser: go to **Dashboard** → **Event Notifications** → **Accept** the event

### 2. Buyer books a spot

1. Log in as **Buyer** (use a different Google account or switch role)
2. Go to **Find Parking** (or **Dashboard** → **Find Parking**)
3. Select an event from the dropdown
4. Click a pin on the map or select a listing in the left panel
5. Click **Book**
6. You should be redirected to **My Bookings** with a green confirmation banner showing:
   - Spot address
   - Leaser name
   - Event name and date
   - Walking distance
   - Price

### 3. Verify booked spot is excluded

1. As Buyer, go back to **Find Parking**
2. Select the same event
3. The spot you just booked should **no longer appear** on the map (it’s excluded from public results)

### 4. Leaser sees booking

1. Log in as **Leaser**
2. Go to **Dashboard**
3. The **My Bookings** section should show the new booking with:
   - Event name
   - Listing address
   - Event date
   - Renter (buyer) name
4. Click **My Bookings** to see the full list

### 5. API checks

**Create booking (buyer):**
```bash
curl -X POST http://localhost:8000/bookings \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer BUYER_JWT" \
  -d '{"listing_id": 1, "event_id": 1}'
```

**Get my bookings:**
```bash
# As buyer
curl -H "Authorization: Bearer BUYER_JWT" http://localhost:8000/bookings/me

# As leaser
curl -H "Authorization: Bearer LEASER_JWT" http://localhost:8000/bookings/me
```

**Public listings (excludes booked):**
```bash
curl "http://localhost:8000/listings?event_id=1"
```
After a booking, the booked listing should not appear.

---

## Expected Behavior

| Action | Result |
|--------|--------|
| Buyer clicks Book on available spot | Booking created, redirect to My Bookings with confirmation |
| Buyer tries to book same spot again | Spot no longer in list (already booked) |
| Leaser views Dashboard | Sees "My Bookings" with new booking and renter info |
| Buyer views My Bookings | Sees all their bookings with leaser and event details |
| GET /listings?event_id=X | Returns only listings not yet booked for that event |

---

## Troubleshooting

- **"Listing is not available for this event"** — Leaser must accept the event notification first
- **"Spot already booked"** — Another buyer (or same buyer) already booked this spot
- **Booked spot still shows on map** — Hard refresh (Ctrl+Shift+R) or clear filters
- **Backend fails to start** — Ensure migrations ran; check that `bookings` table exists and `notifications` has `notification_type` and `booking_id` columns
