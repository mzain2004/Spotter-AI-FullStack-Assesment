"""Finds the road between places, with the OSRM demo server."""

from math import asin, cos, radians, sin, sqrt

import requests

from eld.services.errors import NoRoute, ServiceDown

METERS_TO_MILES = 0.000621371
URL = "https://router.project-osrm.org/route/v1/driving/"

Point = tuple[float, float]


def _points(geometry: dict) -> list[list[float]]:
    # OSRM uses [lon, lat] and the map uses [lat, lon]
    return [[lat, lon] for lon, lat in geometry["coordinates"]]


def _leg_points(leg: dict) -> list[list[float]]:
    return [point for step in leg["steps"] for point in _points(step["geometry"])]


def get_route(coords: list[Point]) -> dict:
    """The road from the current place to the pickup and on to the dropoff, as (lat, lon)."""
    waypoints = ";".join(f"{lon},{lat}" for lat, lon in coords)
    try:
        response = requests.get(
            URL + waypoints,
            params={"overview": "full", "geometries": "geojson", "steps": "true"},
            headers={"User-Agent": "spotter-eld-app/1.0"},
            timeout=15,
        )
        # OSRM answers 400 with a reason when there is no road
        data = response.json()
        if data.get("code") in {"NoRoute", "NoSegment"}:
            raise NoRoute("There is no road between these places.")
        response.raise_for_status()
    except requests.RequestException as error:
        raise ServiceDown("The route service is not answering. Try again in a minute.") from error

    route = data["routes"][0]
    leg1, leg2 = route["legs"]
    leg1_miles = round(leg1["distance"] * METERS_TO_MILES, 2)
    leg2_miles = round(leg2["distance"] * METERS_TO_MILES, 2)
    return {
        "total_miles": round(leg1_miles + leg2_miles, 2),
        "leg1_miles": leg1_miles,
        "leg2_miles": leg2_miles,
        "geometry": _points(route["geometry"]),
        "leg1_geometry": _leg_points(leg1),
        "leg2_geometry": _leg_points(leg2),
    }


def _distance(a: Point, b: Point) -> float:
    """The distance over the globe, as an angle. Only used to compare distances."""
    lat1, lon1, lat2, lon2 = map(radians, (*a, *b))
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * asin(sqrt(h))


def point_along(geometry: list[Point], share: float) -> Point:
    """The point after this share (0 to 1) of the road."""
    lengths = [_distance(a, b) for a, b in zip(geometry, geometry[1:])]
    left = sum(lengths) * share
    for a, b, length in zip(geometry, geometry[1:], lengths):
        if length and left <= length:
            part = left / length
            return a[0] + (b[0] - a[0]) * part, a[1] + (b[1] - a[1]) * part
        left -= length
    return tuple(geometry[-1])
