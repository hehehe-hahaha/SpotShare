# Phase 3.5 & Phase 4 — Testing Guide

## What Was Implemented

### Task 3.5 — Leaser Notifications UI (Frontend)
- Notification badge on nav bar (shows pending count on "My Listings" link)
- Event Notifications section on Leaser Dashboard with event name, date, distance
- Accept / Decline buttons that call `PATCH /notifications/{id}`
- Listing status shows "Active for X event(s)" after accept

### Phase 4 — Buyer Map Search & Filtering
- **4.1** `GET /listings?event_id=X` — public listings where leaser accepted that event
- **4.2** Walking distance (Haversine) computed per listing
- **4.3** Filter & sort: `max_distance`, `max_price`, `amenities`, `sort_by` (price, distance, rating)
- **4.4** Buyer Map View with Leaflet + OpenStreetMap
- **4.5** Listing detail popup on pin click (price, amenities, distance, leaser rating)
- **4.6** Filter bar above map (distance, price, amenities, sort dropdown)

---

## Prerequisites

1. **Backend**: PostgreSQL running, `.env` configured
2. **Frontend**: `npm install` in `frontend/` (includes `leaflet` and `react-leaflet`)
3. **Admin email** in `.env`: `ADMIN_EMAILS=your-email@gmail.com`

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

## Testing Task 3.5 — Leaser Notifications UI

### 1. Create a leaser with a listing near an event

1. Log in with Google OAuth
2. Select role **Leaser**
3. Go to **My Listings** → Add a listing:
   - Address: e.g. `Union Square, San Francisco, CA` (or near your event venue)
   - Price: e.g. `25`
   - Add availability date range
4. Ensure the address geocodes to coordinates near your event venue

### 2. Create an event (admin)

If you're an admin (email in `ADMIN_EMAILS`), create an event:

```bash
curl -X POST http://localhost:8000/events \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "name": "Tech Conference 2025",
    "venue_address": "Moscone Center, San Francisco",
    "date": "2025-02-25T09:00:00Z",
    "radius_miles": 2
  }'
```

### 3. Trigger notification job (to create notifications)

```bash
curl -X POST http://localhost:8000/events/_run-notification-job \
  -H "Authorization: Bearer YOUR_ADMIN_JWT_TOKEN"
```

### 4. Test Leaser Dashboard UI

1. Log in as **Leaser**
2. Go to **Dashboard**
3. You should see:
   - **Event Notifications** section with badge "X pending"
   - Each notification shows: event name, date, venue address, distance from nearest listing
   - **Accept** and **Decline** buttons
4. Click **Accept** on one notification
   - It should disappear from the list
   - Go to **My Listings** — listing should show "Active for 1 event(s)"
5. Check nav bar — "My Listings" link should show a badge when there are pending notifications

---

## Testing Phase 4 — Buyer Map Search

### 1. Prepare data

- At least one **event** with `lat`/`lng` (geocoded)
- At least one **listing** where leaser **accepted** that event (via notifications)
- Leaser must have accepted the notification so the listing has `event_id` in `active_events`

### 2. Test as Buyer

1. Log in (or create another user)
2. Select role **Buyer**
3. Go to **Dashboard** → click **Find Parking** (or use **Find Parking** in nav)
4. You should land on the **Buyer Map** page

### 3. Map view

- **Event dropdown**: Select an event
- **Map**: Should show:
  - Event venue pin (click for popup)
  - Listing pins for spots where leaser accepted that event
- **Click a listing pin** → popup shows:
  - Price
  - Address
  - Walking distance
  - Amenities badges (Covered, EV, Security)
  - Leaser rating (stars)
  - "Book (Phase 5)" button (placeholder)

### 4. Filters

- **Max distance (mi)**: Enter e.g. `1` → click **Apply Filters** → only listings within 1 mi
- **Max price ($)**: Enter e.g. `50` → Apply → only listings ≤ $50
- **Amenities**: Check Covered, EV, or Security → Apply → only listings with those amenities
- **Sort by**: Distance, Price, or Rating

### 5. API (curl)

```bash
# List events
curl http://localhost:8000/events

# Get listings for event (public, no auth)
curl "http://localhost:8000/listings?event_id=1"

# With filters
curl "http://localhost:8000/listings?event_id=1&max_distance=2&max_price=30&sort_by=price"

# With amenities (covered, ev, security)
curl "http://localhost:8000/listings?event_id=1&amenities=covered,ev"
```

---

## End-to-End Flow

1. **Admin**: Create event with venue address and radius
2. **Leaser**: Create listing near event venue
3. **Admin**: Trigger `POST /events/_run-notification-job` to create notifications
4. **Leaser**: Dashboard → Event Notifications → Accept
5. **Leaser**: My Listings → verify "Active for 1 event(s)"
6. **Buyer**: Dashboard → Find Parking → Select event → see pins on map
7. **Buyer**: Click pin → view details → Apply filters

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| No listings on map | Ensure leaser **accepted** notification; listing must have `event_id` in `active_events` |
| No events in dropdown | Create event via API; ensure date is in future |
| Map not loading | Check browser console; Leaflet CSS should load |
| 404 on GET /listings | Must include `event_id` query param |
| No notifications | Event must be 2–3 weeks out; run `_run-notification-job`; listing must be within `radius_miles` |

---

## API Reference (Phase 4)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/listings?event_id=X` | None | Public listings for event (accepted by leaser) |
| Query params | `max_distance`, `max_price`, `amenities`, `sort_by` | | Filter & sort |
