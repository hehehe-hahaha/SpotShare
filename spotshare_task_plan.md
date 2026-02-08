# SpotShare — Implementation Task Plan

> Each task is scoped to be small and self-contained so it can be implemented one at a time without burning excessive tokens. Work through them in order — each builds on the previous.

---

## Phase 1: Project Setup & Authentication

### Task 1.1 — Backend Project Scaffold
- Initialize FastAPI project structure
- Set up folder layout: `app/`, `app/models/`, `app/routes/`, `app/services/`, `app/config/`
- Add `requirements.txt` (fastapi, uvicorn, motor/pymongo or sqlalchemy, python-dotenv)
- Create `.env` template and config loader
- Basic health-check endpoint (`GET /`)

### Task 1.2 — Database Connection
- Set up MongoDB (via Motor async driver) or PostgreSQL connection
- Create a reusable database client/session module
- Verify connection on app startup

### Task 1.3 — User Model & Schema
- Define `User` model/collection: id, name, email, role (buyer/leaser), oauth_provider, oauth_id, created_at, rating_avg, rating_count
- Define Pydantic schemas for user creation & response

### Task 1.4 — OAuth 2.0 Authentication
- Implement Google OAuth login endpoint (start with one provider)
- JWT token generation on successful login
- Auth middleware/dependency for protected routes
- Role selection endpoint (`PATCH /users/me/role`)

### Task 1.5 — Frontend Project Scaffold
- Initialize React app (Vite or CRA)
- Set up folder structure: `components/`, `pages/`, `services/`, `context/`
- Install dependencies: react-router, axios, tailwind (or MUI)
- Set up routing shell with placeholder pages

### Task 1.6 — Login Page & Auth Flow (Frontend)
- Build Login page with Google OAuth button
- Handle OAuth redirect, store JWT in memory/context
- Create AuthContext provider for global auth state
- Add protected route wrapper

### Task 1.7 — Role Selection Page
- After first login, show role selection screen (Buyer / Leaser)
- Call `PATCH /users/me/role` and redirect to appropriate dashboard

---

## Phase 2: Leaser — Listings Management

### Task 2.1 — Parking Listing Model & Schema
- Define `ParkingListing` model: id, leaser_id, address, lat, lng, availability (array of date ranges), amenities (covered, EV, security), suggested_price, is_active, created_at
- Pydantic schemas for create/update/response

### Task 2.2 — Listing CRUD Endpoints
- `POST /listings` — create a listing (leaser only)
- `GET /listings/me` — get current leaser's listings
- `PUT /listings/{id}` — update listing
- `DELETE /listings/{id}` — soft delete / deactivate listing
- Auth + role guard: only leasers can access

### Task 2.3 — Geocoding for Listing Address
- On listing creation, geocode the address to lat/lng (Google Geocoding API or free alternative)
- Store coordinates in the listing document

### Task 2.4 — Leaser Dashboard (Frontend)
- Build Leaser Dashboard page layout
- "Add Listing" form: address, amenities checkboxes, price input, availability date picker
- Display list of leaser's own listings with edit/delete

---

## Phase 3: Events & Notifications

### Task 3.1 — Event Model & CRUD
- Define `Event` model: id, name, venue_address, lat, lng, date, radius_miles (default 1)
- Admin-only endpoints to create/update/delete events (or seed manually for hackathon)
- `GET /events` — list upcoming events

### Task 3.2 — Leaser Notification Logic
- Service function: given an event, find all listings within `radius_miles`
- Create `Notification` model: id, leaser_id, event_id, status (pending/accepted/declined), created_at
- Endpoint: `GET /notifications/me` — leaser's pending notifications

### Task 3.3 — Notification Scheduler
- Celery task or cron job: runs daily, checks for events 2–3 weeks out
- For qualifying events, generate notifications for nearby leasers
- Skip if notification already exists for that leaser+event pair

### Task 3.4 — Accept / Decline Participation
- `PATCH /notifications/{id}` — leaser accepts or declines
- On accept: mark listing as visible for that event (add event_id to listing's `active_events` array)
- On decline: no action, notification marked declined

### Task 3.5 — Leaser Notifications UI (Frontend)
- Notification badge/section on Leaser Dashboard
- Show event name, date, distance from listing
- Accept / Decline buttons → call PATCH endpoint
- Update listing status in dashboard after action

---

## Phase 4: Buyer — Map Search & Filtering

### Task 4.1 — Public Listings Endpoint (Event-Scoped)
- `GET /listings?event_id=X` — return only listings where leaser accepted that event
- Exclude already-booked spots
- Return: id, lat, lng, price, amenities, leaser rating, walking distance (computed or placeholder)

### Task 4.2 — Walking Distance Calculation
- For each listing returned, compute walking distance from listing to event venue
- Use Google Distance Matrix API (or Haversine approximation for hackathon)
- Return distance in response

### Task 4.3 — Filter & Sort Logic
- Query params: `max_distance`, `max_price`, `amenities[]`, `sort_by` (price, distance, rating)
- Apply filters server-side before returning results

### Task 4.4 — Buyer Map View (Frontend)
- Integrate Google Maps (or Mapbox/Leaflet as free alternative)
- Display pins for available spots from API
- Basic map controls: zoom, pan

### Task 4.5 — Listing Detail Popup (Frontend)
- Click a pin → show popup/side panel with:
  - Price
  - Amenities icons
  - Walking distance to event
  - Leaser rating (stars)
  - "Book" button

### Task 4.6 — Filter Bar (Frontend)
- Filter UI above/beside map: distance slider, price range, amenity checkboxes
- On change, re-fetch filtered listings from API
- Sort dropdown (price, distance, rating)

---

## Phase 5: Booking Flow

### Task 5.1 — Booking Model & Schema
- Define `Booking` model: id, buyer_id, leaser_id, listing_id, event_id, status (confirmed/cancelled), booked_at

### Task 5.2 — Booking Endpoint
- `POST /bookings` — create a booking
- Check listing is available and not already booked for that event
- On success: mark listing as booked for that event (remove from public results)
- Return booking confirmation details

### Task 5.3 — Booking Confirmation Page (Frontend)
- After successful booking, show confirmation:
  - Spot address, leaser name, event name
  - Walking distance, amenities
- Add to Buyer's "My Bookings" section

### Task 5.4 — Leaser Booking Notifications
- When a booking is made, create a notification for the leaser
- `GET /bookings/me` — leaser sees their booked spots with renter info
- Add bookings section to Leaser Dashboard UI

---

## Phase 6: Ratings System

### Task 6.1 — Rating Model & Schema
- Define `Rating` model: id, from_user_id, to_user_id, booking_id, score (1–5), comment, created_at
- One rating per booking per direction

### Task 6.2 — Rating Endpoints
- `POST /ratings` — submit a rating (buyer rates leaser, or leaser rates buyer)
- Validate: booking must exist, rating not already submitted
- On submit: update target user's `rating_avg` and `rating_count`
- `GET /ratings/user/{id}` — get ratings for a user

### Task 6.3 — Rating UI (Frontend)
- After booking is completed (event date passed), prompt buyer to rate leaser
- Star rating component + optional comment
- Display leaser ratings on listing detail popup
- Add "Ratings Received" section to Leaser Dashboard

---

## Phase 7: AI Recommendations

### Task 7.1 — Recommendation Data Collection
- Track buyer behavior: bookings, ratings given, price paid, distance walked, amenities chosen
- Store as a `UserPreferences` document or extend user model

### Task 7.2 — Recommendation Engine (Basic)
- Python service/module: given a buyer_id and event_id, rank available listings
- Scoring factors: past rating patterns, preferred distance range, preferred price range, amenity preferences
- Start with weighted scoring (no ML needed for hackathon)
- Endpoint: `GET /recommendations?event_id=X` — returns ranked listings for the buyer

### Task 7.3 — Recommendations UI (Frontend)
- On Buyer Dashboard, show "Recommended for You" section above/beside map
- Highlight recommended pins on the map differently (color/icon)

---

## Phase 8: Polish & Extras


### Task 8.1 —  Notifications 
-email to boht paarties when booking has been done and email when an event has to be accepted leaser 

### Task 8.2 — Payment Integration 
just a basic interaface that acts as a payment gateway where i can jsut pay for a demo not really implement payment 
but there should be checkout and stuff for the buyer

### Task 8.5 — Gamification (Future)
- Badges for leasers (5 bookings, top rated, etc.)
- Buyer loyalty points

---

## Quick Reference: Task Count by Phase

| Phase | Tasks | Focus |
|-------|-------|-------|
| 1. Setup & Auth | 7 | Project scaffold, DB, OAuth, login UI |
| 2. Listings | 4 | Listing CRUD, geocoding, leaser dashboard |
| 3. Events & Notifications | 5 | Events, notification logic, scheduler, UI |
| 4. Map Search | 6 | Public listings API, map, filters, popups |
| 5. Booking | 4 | Booking logic, confirmation, leaser alerts |
| 6. Ratings | 3 | Rating system, UI integration |
| 7. AI Recommendations | 3 | Preference tracking, scoring engine, UI |
| 8. Polish & Extras | 5 | Price suggestions, extra OAuth, push, payments |
| **Total** | **37** | |

---

## How to Use This Plan

1. Start at Task 1.1 and work sequentially.
2. Copy-paste the relevant task description when asking Claude to implement it.
3. Each task is scoped to produce a small, testable deliverable.
4. After completing a phase, test end-to-end before moving on.
5. Phases 7–8 are stretch goals — prioritize Phases 1–6 for a working MVP.
