# Spotter ELD trip planner

Plans a truck trip within the US hours-of-service rules. Enter where you are, the pickup, the dropoff and the hours you have already used, and you get the route with every fuel stop, break and rest on it, and a filled-in log sheet for each day that you can print.

- **Backend**: Python 3.12, Django 6 and Django REST Framework
- **Frontend**: React, TypeScript, Vite and Leaflet
- **Maps**: places from OpenStreetMap's Nominatim, roads from the OSRM demo server. Neither needs a key, and both ask for light use.

## The rules it follows

| Limit | What happens then |
| --- | --- |
| 11 hours of driving | 10-hour rest |
| 14 hours on duty | 10-hour rest |
| 8 hours of driving without a break | 30-minute break. A pickup or fuel stop counts as one |
| 70 hours on duty in 8 days | 34-hour restart |
| 1,000 miles on one tank | 30-minute fuel stop |

Pickup and dropoff take an hour each. The planner assumes 55 mph, a full tank and a start at midnight. It doesn't know about traffic, truck routes, parking, split sleeper berth or adverse conditions, so it is a planning aid and not a certified logging device.

## Run it

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py runserver 8000
```

```bash
cd frontend
npm ci
npm run dev                   # http://localhost:5173
```

The page asks `http://localhost:8000`. Set `VITE_API_URL` when you build it for another address.

In production, set `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS` for the backend.

## Tests

```bash
cd backend && python manage.py test
cd frontend && npm run lint && npm test && npm run build
```

One backend test plans 2,000 random trips and checks that none of them breaks a rule.

## How it is put together

```
backend/eld/
  api/                 checks the request and turns errors into answers
  services/trip.py     puts places, road and rules together
  services/hos_engine.py   the rules, with one Driver that keeps the clocks
  services/geocoding.py, routing.py   the two map services
frontend/src/
  api.ts               the only file that talks to the backend
  log.ts               times, and the pen line of the log sheet
  components/          form, road, map and log sheet
```

## API

`POST /api/plan-trip/`

```json
{
  "current_location": "Chicago, IL",
  "pickup_location": "Indianapolis, IN",
  "dropoff_location": "Columbus, OH",
  "current_cycle_used_hrs": 12.5
}
```

The answer has:

- `route`: the miles, the road as `[lat, lon]` points for each leg, and `stops`. A stop has a `type` (`current`, `pickup`, `dropoff`, `fuel`, `break`, `rest` or `restart`), `location`, `mile_marker`, `lat` and `lon`.
- `daily_logs`: for each day, the `totals` (always 24 hours together) and the `segments`, with a `status`, `start`, `end`, `duration`, `label` and `location`.
- `summary`: `trip_duration_hrs`, `total_days`, `current_cycle_used_hrs` and `cycle_hours_at_end`.

Errors come back as `{"error": "..."}`, with 400 when the trip can't be planned and 502 when a map service doesn't answer.

## License

MIT. Built for the Spotter AI technical assessment.
