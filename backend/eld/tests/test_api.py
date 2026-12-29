from unittest.mock import patch
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status

from eld.services.errors import PlaceNotFound, ServiceDown
from eld.services.routing import point_along

class PlanTripAPIViewTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    @patch("eld.services.trip.geocode")
    @patch("eld.services.trip.get_route")
    def test_plan_trip_api_success(self, mock_get_route, mock_geocode):
        # Mock geocoding calls
        mock_geocode.side_effect = [
            (41.8781, -87.6298),  # Chicago, IL
            (39.7684, -86.1581),  # Indianapolis, IN
            (39.9612, -82.9988)   # Columbus, OH
        ]

        # Mock routing response
        mock_get_route.return_value = {
            "total_miles": 350.2,
            "leg1_miles": 180.0,
            "leg2_miles": 170.2,
            "geometry": [[41.8781, -87.6298], [39.7684, -86.1581], [39.9612, -82.9988]],
            "leg1_geometry": [[41.8781, -87.6298], [39.7684, -86.1581]],
            "leg2_geometry": [[39.7684, -86.1581], [39.9612, -82.9988]]
        }

        payload = {
            "current_location": "Chicago, IL",
            "pickup_location": "Indianapolis, IN",
            "dropoff_location": "Columbus, OH",
            "current_cycle_used_hrs": 12.5
        }

        response = self.client.post("/api/plan-trip/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertIn("route", data)
        self.assertIn("daily_logs", data)
        self.assertEqual(data["route"]["total_miles"], 350.2)
        self.assertTrue(len(data["daily_logs"]) >= 1)

    def test_plan_trip_api_validation_error(self):
        # Missing required fields
        payload = {
            "current_location": "Chicago, IL"
        }
        response = self.client.post("/api/plan-trip/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("error", response.json())

    @patch("eld.services.trip.get_route")
    @patch("eld.services.trip.geocode")
    def test_every_stop_is_on_the_map(self, geocode, get_route):
        geocode.side_effect = lambda name: {"Aa": (40.0, -90.0), "Bb": (40.0, -80.0), "Cc": (40.0, -70.0)}[name]
        get_route.return_value = {
            "total_miles": 1100.0,
            "leg1_miles": 550.0,
            "leg2_miles": 550.0,
            "geometry": [[40.0, -90.0], [40.0, -70.0]],
            "leg1_geometry": [],
            "leg2_geometry": [],
        }
        trip = {"current_location": "Aa", "pickup_location": "Bb", "dropoff_location": "Cc"}
        data = self.client.post("/api/plan-trip/", trip, format="json").json()
        stops = data["route"]["stops"]
        self.assertEqual([stop["type"] for stop in stops], ["current", "break", "pickup", "rest", "fuel", "dropoff"])
        self.assertEqual(stops[1]["location"], "440 mi from Aa")
        self.assertAlmostEqual(stops[1]["lon"], -82.0, places=2)
        self.assertEqual(stops[2]["lon"], -80.0)

    @patch("eld.services.trip.geocode")
    def test_says_whose_fault_a_failure_is(self, geocode):
        trip = {"current_location": "Nowhere", "pickup_location": "B2", "dropoff_location": "C3"}
        geocode.side_effect = PlaceNotFound("No such place")
        response = self.client.post("/api/plan-trip/", trip, format="json")
        self.assertEqual((response.status_code, response.json()), (400, {"error": "No such place"}))
        geocode.side_effect = ServiceDown("Not answering")
        self.assertEqual(self.client.post("/api/plan-trip/", trip, format="json").status_code, 502)

    def test_measures_the_road_by_distance_and_not_by_points(self):
        road = [[0.0, 0.0], [0.0, 1.0], [0.0, 1.1], [0.0, 1.2], [0.0, 10.0]]
        self.assertAlmostEqual(point_along(road, 0.5)[1], 5.0)
        self.assertEqual(point_along(road, 0), (0.0, 0.0))
        self.assertEqual(point_along(road, 1), (0.0, 10.0))
        self.assertEqual(point_along([[1.0, 2.0], [1.0, 2.0]], 0.5), (1.0, 2.0))
