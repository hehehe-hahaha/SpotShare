# SpotShare API

AI-powered event parking marketplace connecting people needing parking with those willing to lease their spots.

## Quick Start

### 1. Set up Python Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # On Mac/Linux
# OR
venv\Scripts\activate  # On Windows
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the Server

```bash
uvicorn app.main:app --reload
```

The server will start on `http://localhost:8000`

### 4. Test the API

Open your browser and visit:
- Health Check: `http://localhost:8000/`
- API Documentation: `http://localhost:8000/docs`
- Alternative Docs: `http://localhost:8000/redoc`

## Project Structure

```
Parking App/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py      # Configuration management
│   ├── models/              # Database models
│   ├── routes/              # API endpoints
│   │   └── health.py        # Health check endpoint
│   └── services/            # Business logic
├── .env                     # Environment variables (not in git)
├── .env.example             # Environment template
├── .gitignore
├── requirements.txt         # Python dependencies
└── README.md
```

## Environment Variables

Configuration is loaded from `.env` file. See `.env.example` for available options.

## Development

- **Auto-reload**: The `--reload` flag automatically restarts the server when code changes
- **Debug Mode**: Set `DEBUG=True` in `.env` for detailed error messages
- **API Docs**: FastAPI automatically generates interactive API documentation

## Next Steps

- Task 1.2: Set up MongoDB connection
- Task 1.3: Create User model and schema
- Task 1.4: Implement OAuth 2.0 authentication
