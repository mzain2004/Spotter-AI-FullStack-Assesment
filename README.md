# 🚚 Spotter AI — Commercial Driver ELD HOS Trip Planner & Daily Log Sheet Generator

Spotter AI ELD is a full-stack web application engineered specifically for commercial truck drivers and fleet managers. It takes 4 trip inputs (Current Location, Pickup Location, Dropoff Location, and Accumulated 70hr/8-day Cycle Hours) and automatically computes a fully compliant FMCSA Hours of Service (HOS) schedule, generates real-time route geometry with rest/fuel stop markers, and renders authentic digital SVG FMCSA Daily Log Sheets (paper ELD grid).

---

## ✨ Features

- **4-Field Stateless Planning**: Input current location, pickup location, dropoff location, and current cycle hours used.
- **Geocoding & Routing Integration**:
  - OpenStreetMap Nominatim API for geocoding location strings into precise lat/lon coordinates.
  - OSRM Routing Engine for route geometry and leg mileage calculation.
- **FMCSA 70hr / 8-Day HOS Simulation Engine**:
  - **11-Hour Driving Limit**: Requires mandatory 10-hour consecutive off-duty reset when exceeded.
  - **14-Hour On-Duty Window**: Enforces 10-hour off-duty reset when the 14-hour window lapses.
  - **8-Hour Driving Break Rule**: Triggers mandatory 30-minute rest break after 8 cumulative driving hours.
  - **1,000-Mile Fuel Stop Rule**: Inserts 30-minute on-duty fuel stops at least every 1,000 miles.
  - **34-Hour Cycle Restart**: Triggers a 34-hour off-duty restart when the 70-hour accumulated cycle limit is reached.
  - **55 mph Speed Baseline**: Standardized speed calculation across all legs.
  - **1-Hour Pickup & Dropoff**: Automatically logs 1 hour on-duty at pickup and 1 hour on-duty at dropoff.
  - **24-Hour Calendar Day Splitting**: Automatically splits duty events across midnight boundaries so every daily log sheet sums to exactly 24.0 hours.
- **Interactive Leaflet Route Map**:
  - Custom color-coded pin markers (Start, Pickup, Fuel, Dropoff).
  - Multi-leg route polyline visualization with auto-fit bounds and popups.
- **SVG FMCSA Daily Log Sheets**:
  - Authentic 4-row paper ELD grid layout (Off Duty, Sleeper Berth, Driving, On Duty Not Driving).
  - Pen-up/pen-down continuous duty status lines with vertical connectors.
  - Hourly gridlines, minor 15-minute tick marks, and 24.0 hr status hour totals.
  - Remarks timeline detailing location and duty status change timestamps.
- **Modern UI/UX**: Dark mode aesthetic, glassmorphic containers, smooth micro-interactions, responsive design, and quick preset demo buttons.

---

## 🛠️ Technology Stack

- **Backend**: Python 3.11+, Django 6.0+, Django REST Framework, Django CORS Headers, Requests.
- **Frontend**: React 18+, Vite, Leaflet.js & React-Leaflet, Lucide React (Icons), Vanilla CSS3 (Glassmorphism design system).
- **External Services**:
  - Geocoding: OpenStreetMap Nominatim (`https://nominatim.openstreetmap.org`)
  - Routing: OSRM Public Demo Server (`https://router.project-osrm.org`)

---

## 🚀 Getting Started Locally

### Prerequisites
- **Python 3.11+** installed
- **Node.js 18+** and **npm** installed

---

### 1. Backend Setup (Django REST Framework)

```bash
# Navigate to the backend directory
cd backend

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows PowerShell:
.\venv\Scripts\Activate.ps1
# On macOS/Linux:
# source venv/bin/activate

# Install backend dependencies
pip install -r requirements.txt

# Run database migrations (if needed)
python manage.py migrate

# Run unit tests (verify HOS calculation engine)
python manage.py test eld

# Start the Django backend development server
python manage.py runserver 8000
```
The backend API will be running at `http://localhost:8000/api/plan-trip/`.

---

### 2. Frontend Setup (React + Vite)

```bash
# Navigate to the frontend directory
cd frontend

# Install frontend dependencies
npm install

# Start the Vite development server
npm run dev
```
The frontend application will be running at `http://localhost:5173/`.

---

## 🧪 Running Unit Tests

The backend includes a suite of HOS simulation engine unit tests covering:
- Short trips fitting into 1 day without violations.
- Long trips exceeding 11 driving hours requiring 10-hour rest resets.
- Driving continuous 8 hours triggering 30-minute rest breaks.
- High initial cycle hours (e.g. 65+ hrs) forcing early 34-hour restarts.
- Long trips crossing 1,000-mile fuel thresholds.
- Verification that all daily log sheets sum to exactly 24.0 hours.

To run tests:
```bash
cd backend
python manage.py test eld
```

---

## 📡 API Reference

### `POST /api/plan-trip/`

#### Request Payload:
```json
{
  "current_location": "Chicago, IL",
  "pickup_location": "Indianapolis, IN",
  "dropoff_location": "Columbus, OH",
  "current_cycle_used_hrs": 12.5
}
```

#### Response Payload (200 OK):
```json
{
  "route": {
    "geometry": [[41.8781, -87.6298], [39.7684, -86.1581], [39.9612, -82.9988]],
    "leg1_geometry": [...],
    "leg2_geometry": [...],
    "total_miles": 355.71,
    "leg1_miles": 182.5,
    "leg2_miles": 173.21,
    "stops": [
      {
        "type": "current",
        "location": "Chicago, IL",
        "lat": 41.8781,
        "lon": -87.6298,
        "mile_marker": 0.0
      },
      {
        "type": "pickup",
        "location": "Indianapolis, IN",
        "lat": 39.7684,
        "lon": -86.1581,
        "mile_marker": 182.5
      },
      {
        "type": "dropoff",
        "location": "Columbus, OH",
        "lat": 39.9612,
        "lon": -82.9988,
        "mile_marker": 355.71
      }
    ]
  },
  "daily_logs": [
    {
      "day_index": 0,
      "date_label": "Day 1",
      "totals": {
        "off_duty": 14.53,
        "sleeper_berth": 0,
        "driving": 6.47,
        "on_duty": 3.0,
        "total": 24.0
      },
      "segments": [
        {
          "status": "DRIVING",
          "start": 0,
          "end": 3.32,
          "duration": 3.32,
          "label": "En Route to Pickup",
          "location": "Chicago, IL"
        },
        ...
      ]
    }
  ],
  "summary": {
    "trip_duration_hrs": 9.47,
    "total_days": 1,
    "current_cycle_used_hrs": 12.5
  }
}
```

---

## 📄 License
MIT License. Built for the Spotter AI Technical Assessment.
