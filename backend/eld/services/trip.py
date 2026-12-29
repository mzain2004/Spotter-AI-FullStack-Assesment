"""Puts places, roads and rules together into one trip."""

from eld.services.geocoding import geocode
from eld.services.hos_engine import calculate_hos_plan
from eld.services.routing import get_route, point_along


def plan_trip(current: str, pickup: str, dropoff: str, cycle_used: float) -> dict:
    places = {name: geocode(name) for name in (current, pickup, dropoff)}
    route = get_route([places[current], places[pickup], places[dropoff]])
    plan = calculate_hos_plan(
        current_cycle_used_hrs=cycle_used,
        leg1_miles=route["leg1_miles"],
        leg2_miles=route["leg2_miles"],
        current_location=current,
        pickup_location=pickup,
        dropoff_location=dropoff,
    )
    stops = []
    for stop in plan["stops"]:
        share = stop["mile_marker"] / route["total_miles"] if route["total_miles"] else 0.0
        # A stop in a town has its own place. The others are somewhere along the road
        lat, lon = places.get(stop["location"]) or point_along(route["geometry"], share)
        stops.append(
            {**stop, "mile_marker": round(stop["mile_marker"], 1), "lat": lat, "lon": lon}
        )
    return {
        "route": {**route, "stops": stops},
        "daily_logs": plan["daily_logs"],
        "summary": {
            "trip_duration_hrs": plan["trip_duration_hrs"],
            "total_days": plan["total_days"],
            "current_cycle_used_hrs": cycle_used,
            "cycle_hours_at_end": plan["cycle_hours_at_end"],
        },
    }
