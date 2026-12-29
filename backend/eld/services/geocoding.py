"""Finds places by name, with OpenStreetMap's Nominatim."""

from functools import lru_cache

import requests

from eld.services.errors import PlaceNotFound, ServiceDown

URL = "https://nominatim.openstreetmap.org/search"


@lru_cache(maxsize=1000)
def geocode(query: str) -> tuple[float, float]:
    """Returns (lat, lon). Answers are remembered, because Nominatim asks for few requests."""
    try:
        response = requests.get(
            URL,
            params={"q": query.strip(), "format": "json", "limit": 1},
            headers={"User-Agent": "spotter-eld-app/1.0"},
            timeout=10,
        )
        response.raise_for_status()
        places = response.json()
    except requests.RequestException as error:
        raise ServiceDown("The map service is not answering. Try again in a minute.") from error
    if not places:
        raise PlaceNotFound(f'No place called "{query}" was found. Add a state, like "Gary, IN".')
    return float(places[0]["lat"]), float(places[0]["lon"])
