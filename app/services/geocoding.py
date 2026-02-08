"""Geocoding service for converting addresses to coordinates."""

import asyncio
import httpx
from app.config.settings import get_settings


async def geocode_address(address: str) -> tuple[float | None, float | None]:
    """
    Geocode an address to lat/lng coordinates.

    Uses OpenStreetMap Nominatim (free) or Google Geocoding API if configured.

    Args:
        address: Street address to geocode

    Returns:
        Tuple of (lat, lng) or (None, None) if geocoding fails
    """
    settings = get_settings()

    # Try Google Geocoding if API key is configured
    if settings.GOOGLE_MAPS_API_KEY:
        return await _geocode_google(address, settings.GOOGLE_MAPS_API_KEY)

    # Fallback to Nominatim (OpenStreetMap) - free, no API key
    return await _geocode_nominatim(address)


async def _geocode_nominatim(address: str) -> tuple[float | None, float | None]:
    """Geocode using OpenStreetMap Nominatim (rate limit: 1 req/sec)."""
    await asyncio.sleep(1)  # Nominatim requires max 1 request per second
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": address, "format": "json", "limit": 1}
    headers = {"User-Agent": "SpotShare/1.0 (parking-app)"}

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(url, params=params, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            if data and len(data) > 0:
                lat = float(data[0]["lat"])
                lng = float(data[0]["lon"])
                return (lat, lng)
    except Exception:
        pass
    return (None, None)


async def _geocode_google(address: str, api_key: str) -> tuple[float | None, float | None]:
    """Geocode using Google Geocoding API."""
    url = "https://maps.googleapis.com/maps/api/geocode/json"
    params = {"address": address, "key": api_key}

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
            if data.get("status") == "OK" and data.get("results"):
                loc = data["results"][0]["geometry"]["location"]
                return (loc["lat"], loc["lng"])
    except Exception:
        pass
    return (None, None)
