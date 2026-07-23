import requests
import math

METERS_TO_MILES = 0.000621371

def get_route(coords: list[tuple[float, float]]) -> dict:
    """
    Calls OSRM routing engine with waypoints [current, pickup, dropoff].
    coords format: [(lat1, lon1), (lat2, lon2), (lat3, lon3)]
    Returns route data with total_miles, leg1_miles, leg2_miles, and GeoJSON geometry [[lat, lon], ...].
    """
    if len(coords) < 3:
        raise ValueError("Routing requires 3 coordinates: current, pickup, and dropoff.")
    
    # Format OSRM coordinates: lon,lat;lon,lat;lon,lat
    waypoint_str = ";".join([f"{lon},{lat}" for lat, lon in coords])
    url = f"https://router.project-osrm.org/route/v1/driving/{waypoint_str}?overview=full&geometries=geojson&steps=true"
    
    headers = {
        "User-Agent": "spotter-eld-app/1.0"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        if data.get("code") != "Ok" or not data.get("routes"):
            raise ValueError("Could not find a valid driving route between the specified locations.")
        
        route = data["routes"][0]
        legs = route.get("legs", [])
        
        if len(legs) < 2:
            raise ValueError("Invalid route response from routing service.")
        
        leg1_meters = legs[0]["distance"]
        leg2_meters = legs[1]["distance"]
        
        leg1_miles = leg1_meters * METERS_TO_MILES
        leg2_miles = leg2_meters * METERS_TO_MILES
        total_miles = leg1_miles + leg2_miles
        
        # OSRM returns coordinates as [lon, lat]. Convert to [lat, lon] for Leaflet
        raw_coords = route.get("geometry", {}).get("coordinates", [])
        full_geometry = [[pt[1], pt[0]] for pt in raw_coords]
        
        # Extract leg geometries if steps/annotation exist or slice full_geometry
        # OSRM leg annotation/geometry
        leg1_coords = []
        leg2_coords = []
        
        # Extract from steps
        for step in legs[0].get("steps", []):
            for pt in step.get("geometry", {}).get("coordinates", []):
                leg1_coords.append([pt[1], pt[0]])
        
        for step in legs[1].get("steps", []):
            for pt in step.get("geometry", {}).get("coordinates", []):
                leg2_coords.append([pt[1], pt[0]])
                
        if not leg1_coords:
            leg1_coords = full_geometry[:len(full_geometry)//2]
        if not leg2_coords:
            leg2_coords = full_geometry[len(full_geometry)//2:]

        return {
            "total_miles": round(total_miles, 2),
            "leg1_miles": round(leg1_miles, 2),
            "leg2_miles": round(leg2_miles, 2),
            "geometry": full_geometry,
            "leg1_geometry": leg1_coords,
            "leg2_geometry": leg2_coords
        }
    except requests.RequestException as e:
        raise ValueError(f"Routing service connection error: {str(e)}")

def interpolate_stop_location(geometry: list[tuple[float, float] | list[float]], target_mileage_ratio: float) -> tuple[float, float]:
    """
    Interpolates a lat/lon point along full route geometry given target_mileage_ratio (0.0 to 1.0).
    """
    if not geometry:
        return (0.0, 0.0)
    if target_mileage_ratio <= 0.0:
        return (geometry[0][0], geometry[0][1])
    if target_mileage_ratio >= 1.0:
        return (geometry[-1][0], geometry[-1][1])
    
    idx = int(target_mileage_ratio * (len(geometry) - 1))
    return (geometry[idx][0], geometry[idx][1])
