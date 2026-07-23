from unittest.mock import patch
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status

class PlanTripAPIViewTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    @patch("eld.api.views.geocode")
    @patch("eld.api.views.get_route")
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
