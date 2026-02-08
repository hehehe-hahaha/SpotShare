# Phase 3 (Tasks 3.1–3.4) — Testing Guide

## What Was Implemented

- **3.1** Event model, CRUD endpoints (admin only), public `GET /events`
- **3.2** Notification model, listings-in-radius service, `GET /notifications/me`
- **3.3** Daily notification scheduler (APScheduler) for events 2–3 weeks out
- **3.4** `PATCH /notifications/{id}` for accept/decline, updates listing `active_events`

---

## Prerequisites

1. **Install dependencies** (includes APScheduler):
   ```bash
   pip install -r requirements.txt
   ```

2. **Add your email as admin** in `.env`:
   ```
   ADMIN_EMAILS=your-email@gmail.com
   ```

3. **Start PostgreSQL** and ensure the database is running.

---

## Basic Testing Steps

### 1. Start the backend

```bash
cd /path/to/Parking\ App
uvicorn app.main:app --reload --port 8000
```

You should see:
- `✅ Successfully connected to PostgreSQL database`
- `✅ Database tables created`
- `📬 Notification scheduler started (runs daily at 9:00 AM UTC)`

### 2. Create an event (admin only)

**Using curl:**

```bash
# First, get a JWT token by logging in (use your OAuth flow or test_users endpoint)
# Then:
curl -X POST http://localhost:8000/events \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "name": "Summer Concert 2025",
    "venue_address": "Madison Square Garden, New York",
    "date": "2025-02-25T19:00:00Z",
    "radius_miles": 1.5
  }'
```

- If `lat`/`lng` are omitted, the address is geocoded automatically.
- Your email must be in `ADMIN_EMAILS` in `.env`.

### 3. List upcoming events (public)

```bash
curl http://localhost:8000/events
```

No auth required. Returns events with `date >= now`.

### 4. Get a leaser’s notifications

```bash
curl http://localhost:8000/notifications/me \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

- Requires a logged-in **leaser**.
- Returns pending notifications with event name, date, venue, and distance.

### 5. Accept or decline a notification

```bash
# Accept
curl -X PATCH http://localhost:8000/notifications/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{"action": "accept"}'

# Decline
curl -X PATCH http://localhost:8000/notifications/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{"action": "decline"}'
```

- On **accept**: `event_id` is added to `active_events` for all the leaser’s listings within the event radius.
- On **decline**: notification status is set to `declined`, no other changes.

### 6. Manually trigger notification job (optional)

If you don’t want to wait for the scheduler, run it manually:

```bash
curl -X POST http://localhost:8000/events/_run-notification-job \
  -H "Authorization: Bearer YOUR_ADMIN_JWT_TOKEN"
```

Requires admin auth.

### 7. Verify listing `active_events`

After accepting, the leaser’s listings within radius should have the event ID in `active_events`:

```bash
curl http://localhost:8000/listings/me \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

Check each listing’s `active_events` array.

---

## End-to-End Flow

1. Add your email to `ADMIN_EMAILS` in `.env`.
2. Create an event via `POST /events` with a date 2–3 weeks in the future.
3. Create a leaser user and a listing near the event venue (same city/lat/lng).
4. Within ~10 seconds of startup, the scheduler runs and creates notifications for leasers whose listings are within `radius_miles`.
5. Log in as that leaser and call `GET /notifications/me` to see the notification.
6. Call `PATCH /notifications/{id}` with `{"action": "accept"}`.
7. Confirm via `GET /listings/me` that the listing has the event ID in `active_events`.

---

## API Reference (Phase 3)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/events` | Admin | Create event |
| GET | `/events` | None | List upcoming events |
| GET | `/events/{id}` | None | Get event by ID |
| PUT | `/events/{id}` | Admin | Update event |
| DELETE | `/events/{id}` | Admin | Delete event |
| POST | `/events/_run-notification-job` | Admin | Manually trigger notification job |
| GET | `/notifications/me` | Leaser | Get current leaser’s pending notifications |
| PATCH | `/notifications/{id}` | Leaser | Accept or decline notification |

---

## Troubleshooting

- **403 on event create**: Ensure your email is in `ADMIN_EMAILS` (comma-separated, no spaces).
- **No notifications**: Event must be 2–3 weeks out and have valid `lat`/`lng`. Leaser must have active listings within `radius_miles`.
- **Scheduler not running**: Check logs for “Notification scheduler started”. The first run happens ~10 seconds after startup.
