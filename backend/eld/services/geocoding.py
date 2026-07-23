import requests
import time

def geocode(query: str) -> tuple[float, float]:
    """
    Geocodes a location string using OpenStreetMap Nominatim API.
    Returns (lat, lon) as floats.
    Raises ValueError if location cannot be resolved.
    """
    if not query or not query.strip():
        raise ValueError("Location query cannot be empty.")
    
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": query.strip(),
        "format": "json",
        "limit": 1
    }
    headers = {
        "User-Agent": "spotter-eld-app/1.0 (contact@spotter-eld.com)"
    }
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if not data or len(data) == 0:
            raise ValueError(f"Location not found: {query}")
        
        first = data[0]
        lat = float(first["lat"])
        lon = float(first["lon"])
        return (lat, lon)
    except requests.RequestException as e:
        raise ValueError(f"Geocoding service error for '{query}': {str(e)}")
