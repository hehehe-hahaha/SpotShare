# 🚗 SpotShare

**AI-powered event parking marketplace** connecting people needing parking with those willing to lease their spots near event venues.

## 🎯 What is SpotShare?

SpotShare is an event-focused parking platform that automatically notifies homeowners when major events are happening nearby, allowing them to easily lease their unused parking spots to event-goers. Think Airbnb for parking, but intelligently triggered by events.

## ✨ Key Features

### For Spot Owners (Leasers)
- 📍 **Smart Event Notifications** - Get notified 1-3 weeks before nearby events
- 💰 **Easy Monetization** - Turn unused driveways into income
- ⚙️ **Simple Management** - Easy-to-use dashboard to accept/decline events
- ⭐ **Build Reputation** - Rating system for trustworthy transactions

### For Event-Goers (Buyers)
- 🗺️ **Interactive Map** - Find spots near your event venue
- 🔍 **Smart Filters** - Filter by price, distance, amenities, ratings
- 🤖 **AI Recommendations** - Personalized suggestions based on your preferences
- 🚶 **Walking Routes** - Real-time walking distance and route calculations

### Platform Intelligence
- 🎪 **Automatic Event Detection** - System monitors upcoming events
- 🧠 **AI-Powered Matching** - Learns from your booking history
- 📧 **Email Notifications** - Automated alerts for bookings and events
- 🎮 **Gamification** - Badges and rewards for top leasers

## 🏗️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **PostgreSQL** - Relational database with async support
- **SQLAlchemy** - ORM with async capabilities
- **Google OAuth 2.0** - Secure authentication
- **JWT** - Token-based authorization

### Frontend
- **React** - UI framework
- **Vite** - Fast build tool
- **Leaflet** - Interactive maps
- **Tailwind CSS** - Modern styling
- **React Router** - Client-side routing

### APIs & Services
- **Google OAuth API** - User authentication
- **OpenStreetMap Nominatim** - Geocoding (free)
- **OSRM** - Walking route calculations (free)
- **Haversine Formula** - Distance calculations

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 16+
- PostgreSQL 13+

### Backend Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd SpotShare
```

2. **Create virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate  # On Mac/Linux
# OR
venv\Scripts\activate  # On Windows
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your credentials
```

5. **Set up PostgreSQL database**
```bash
# Create database
createdb spotshare

# Update DATABASE_URL in .env
DATABASE_URL=postgresql+asyncpg://your_user:your_password@localhost:5432/spotshare
```

6. **Run the server**
```bash
uvicorn app.main:app --reload
```

Server will start on `http://localhost:8000`
- API Documentation: `http://localhost:8000/docs`
- Alternative Docs: `http://localhost:8000/redoc`

### Frontend Setup

1. **Navigate to frontend directory**
```bash
cd frontend
```

2. **Install dependencies**
```bash
npm install
```

3. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with backend URL
```

4. **Run development server**
```bash
npm run dev
```

Frontend will start on `http://localhost:5173`

## 📁 Project Structure

```
SpotShare/
├── app/                          # Backend application
│   ├── config/                   # Configuration management
│   │   └── settings.py
│   ├── models/                   # Database models
│   │   ├── user.py
│   │   ├── listing.py
│   │   ├── event.py
│   │   ├── booking.py
│   │   ├── notification.py
│   │   └── rating.py
│   ├── routes/                   # API endpoints
│   │   ├── auth.py
│   │   ├── listings.py
│   │   ├── events.py
│   │   ├── bookings.py
│   │   ├── notifications.py
│   │   └── ratings.py
│   ├── services/                 # Business logic
│   │   ├── auth.py
│   │   ├── geocoding.py
│   │   ├── event_notification.py
│   │   ├── notification_scheduler.py
│   │   ├── recommendation.py      # AI recommendation engine
│   │   └── email.py
│   ├── schemas/                  # Pydantic models
│   ├── dependencies/             # Dependency injection
│   ├── database.py               # Database connection
│   └── main.py                   # Application entry point
├── frontend/                     # React frontend
│   ├── src/
│   │   ├── components/          # Reusable components
│   │   ├── pages/               # Page components
│   │   ├── services/            # API client
│   │   └── context/             # React context
│   └── public/
├── .env.example                  # Environment template
├── .gitignore
├── requirements.txt              # Python dependencies
├── spotshare_task_plan.md        # Development roadmap
└── README.md
```

## 🔐 Environment Variables

### Backend (.env)
```env
# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/spotshare

# Security
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080

# OAuth
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback

# Admin
ADMIN_EMAILS=your_email@example.com

# Frontend
FRONTEND_URL=http://localhost:5173
```

### Frontend (.env)
```env
VITE_API_URL=http://localhost:8000
```

## 🎮 How It Works

### For Leasers
1. Sign up and create parking spot listings
2. Get notified when events are happening nearby (1-3 weeks in advance)
3. Accept or decline event participation
4. Receive bookings and earn money
5. Rate buyers after the event

### For Buyers
1. Sign up and select an upcoming event
2. View available spots on an interactive map
3. Filter by price, distance, amenities, and ratings
4. Get AI-powered recommendations based on preferences
5. Book a spot and receive confirmation
6. Rate the spot owner after the event

### Behind the Scenes
- **Daily Scheduler** checks for upcoming events
- **Geocoding** converts addresses to coordinates
- **Distance Calculation** finds spots within event radius
- **Notification System** alerts leasers about nearby events
- **AI Engine** learns from booking patterns for personalized recommendations

## 🤖 AI Recommendation System

The platform includes a sophisticated recommendation engine that:
- Analyzes your last 20 bookings
- Learns your price preferences
- Identifies amenity patterns (covered, EV charging, security)
- Prioritizes closer spots based on past choices
- Factors in leaser ratings
- Provides weighted scores (Price 30%, Distance 25%, Amenities 25%, Rating 20%)

## 🔑 OAuth Setup

### Google OAuth Configuration

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable Google+ API
4. Create OAuth 2.0 credentials
5. Add authorized redirect URI: `http://localhost:8000/auth/google/callback`
6. Copy Client ID and Client Secret to `.env`

## 📝 API Documentation

Once the server is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Main Endpoints

#### Authentication
- `GET /auth/google` - Initiate Google OAuth
- `GET /auth/google/callback` - OAuth callback
- `PATCH /users/me/role` - Set user role (buyer/leaser)

#### Listings
- `GET /listings` - Get available listings for an event
- `POST /listings` - Create new listing (leaser only)
- `GET /listings/me` - Get my listings
- `GET /listings/recommendations/{event_id}` - Get AI recommendations

#### Events
- `GET /events` - List upcoming events
- `POST /events` - Create event (admin only)

#### Bookings
- `POST /bookings` - Book a parking spot
- `GET /bookings/me` - Get my bookings

#### Notifications
- `GET /notifications/me` - Get my notifications
- `PATCH /notifications/{id}` - Accept/decline event

#### Ratings
- `POST /ratings` - Submit rating
- `GET /ratings/user/{id}` - Get user ratings

## 🧪 Testing

Run the backend tests:
```bash
pytest
```

## 🚀 Deployment

### Backend Deployment (Recommended: Railway, Render, or Fly.io)

1. Set environment variables on your hosting platform
2. Update `DATABASE_URL` to production database
3. Update `FRONTEND_URL` to production frontend URL
4. Set `DEBUG=False`
5. Deploy!

### Frontend Deployment (Recommended: Vercel or Netlify)

1. Set `VITE_API_URL` to production backend URL
2. Build: `npm run build`
3. Deploy the `dist/` folder

## 🤝 Contributing

See `spotshare_task_plan.md` for the development roadmap and implementation phases.

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- OpenStreetMap for free geocoding
- OSRM for route calculations
- Leaflet for interactive maps
- FastAPI for the excellent framework

---

**Built with ❤️ for making event parking easier**
