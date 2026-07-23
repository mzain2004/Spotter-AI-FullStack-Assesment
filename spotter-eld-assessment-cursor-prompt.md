# Spotter AI — Full Stack Developer Assessment
## Master Build Prompt (paste into Cursor sprint-by-sprint)

**Deadline constraint: 16 work hours / 4 days max. Do not exceed scope. If a step isn't in this doc, don't build it.**

---

## 0. PROJECT CONTRACT (read this first, don't skip)

**What we're building:** A trip-planning app for truck drivers. Input 4 fields → output a route map + auto-generated, auto-drawn FMCSA Daily Log Sheets (paper ELD grid, digitally rendered).

**Inputs (exactly these 4, nothing more):**
1. Current location (text → geocoded)
2. Pickup location (text → geocoded)
3. Dropoff location (text → geocoded)
4. Current Cycle Used (Hrs) — hours already accumulated in the 70hr/8-day window

**Outputs (exactly these 2):**
1. Map showing the route with markers for stops/rests/fuel/pickup/dropoff
2. One or more Daily Log Sheets (one per 24hr period of the trip), each rendered as an SVG that mimics the FMCSA paper grid, with duty-status lines drawn and Remarks filled in

**Hard assumptions (bake these into the calc engine, don't ask the user for them):**
- Property-carrying driver, 70hrs/8-day cycle (NOT 60/7)
- No adverse driving conditions exception
- No sleeper berth splitting — use the simple 10-consecutive-hour off-duty reset
- Fuel stop required at least every 1,000 miles (assume 30 min, logged as On-Duty Not Driving)
- 1 hour on-duty at pickup, 1 hour on-duty at dropoff
- Average driving speed: 55 mph (use this for all duration math — don't call a routing API for time estimates beyond geometry)
- 11-hour driving limit, 14-hour on-duty window, 30-minute break required after 8 cumulative driving hours, 10 consecutive hours off duty resets the 11/14hr clocks, 70hr/8-day limit before a mandatory 34-hour restart

**Stack (locked, don't deviate):**
- Backend: Django + Django REST Framework, Python 3.11+
- Frontend: React (Vite), plain CSS or Tailwind — no component library needed
- Map: Leaflet.js + OpenStreetMap tiles (free, no key)
- Routing: OSRM public demo server — `https://router.project-osrm.org/route/v1/driving/{lon1},{lat1};{lon2},{lat2}?overview=full&geometries=geojson`
- Geocoding: Nominatim — `https://nominatim.openstreetmap.org/search?q={query}&format=json` (send a `User-Agent` header, respect 1 req/sec rate limit)
- Backend host: Render.com free tier (or Railway)
- Frontend host: Vercel

**Explicit non-goals — do NOT build these even if tempted:**
- User accounts / auth / login
- Saving trip history to a database (stateless calculation is fine; a Trip model is optional polish only, not required)
- Multi-driver / team-driver logic, sleeper-berth splitting, adverse-driving exception, short-haul exceptions
- Real-time traffic, fancy animations, PDF export (SVG on screen is enough)
- Mobile-responsive polish beyond "doesn't look broken on a laptop"

---

## SPRINT 1 (Day 1, ~6-7 hrs): Django backend + HOS/ELD calculation engine

### 1.1 Project setup
```
backend/
  manage.py
  config/          (settings, urls, wsgi)
  eld/             (single app — no other apps needed)
    services/
      geocoding.py
      routing.py
      hos_engine.py
    api/
      serializers.py
      views.py
      urls.py
    tests/
      test_hos_engine.py
```
- `pip install django djangorestframework django-cors-headers requests`
- Enable CORS for the Vercel frontend origin (and localhost:5173 for dev)
- No models required for MVP. If you want a `Trip` model to persist results, add it AFTER the core flow works — not before.

### 1.2 `geocoding.py`
- Function `geocode(query: str) -> tuple[lat, lon]`
- Calls Nominatim, sets a real `User-Agent` header (e.g. `"spotter-eld-app/1.0"`), takes the first result
- Raise a clear exception if no result found (frontend will show "location not found")

### 1.3 `routing.py`
- Function `get_route(coords: list[tuple[lat,lon]]) -> dict` where coords is [current, pickup, dropoff]
- Call OSRM once with all 3 waypoints in order (current → pickup → dropoff) so you get the full route geometry and per-leg distances in one call
- Return: total distance (miles), total duration is IGNORED (we compute our own duration from the 55mph assumption, not OSRM's), full route geometry (GeoJSON coordinates, for Leaflet), and the distance of each individual leg (current→pickup, pickup→dropoff) since fuel stops need to be placed along actual leg mileage

### 1.4 `hos_engine.py` — THE CORE OF THIS ASSESSMENT. Spend the most time here.

**Input:** `current_cycle_used_hrs: float`, `leg1_miles: float` (current→pickup), `leg2_miles: float` (pickup→dropoff)

**Output:** an ordered list of duty **events**, each with `{status, start_hour_offset, end_hour_offset, day_index, label}` where status ∈ `{OFF_DUTY, SLEEPER_BERTH, DRIVING, ON_DUTY_NOT_DRIVING}`, plus a derived list of **daily log sheets** (one per day_index) each with the 4 status totals for that day.

**Algorithm — implement as a simulation, not a formula:**

Maintain running state:
- `clock` = total elapsed hours since trip start
- `cycle_hours_used` = starts at `current_cycle_used_hrs`, increments by every ON_DUTY or DRIVING hour
- `drive_hours_since_break` = resets to 0 after any 30-min-or-longer non-driving block
- `duty_hours_in_window` = hours on duty since the last 10-consecutive-hour off-duty period (this is the 14-hr window tracker)
- `drive_hours_in_window` = driving hours since the last reset (11-hr limit tracker)
- `miles_since_fuel` = resets to 0 after each fuel stop
- `remaining_leg1_miles`, `remaining_leg2_miles`

Simulation loop, processing the trip as a sequence of "drive" and "on-duty" blocks in this order:
1. **Start of trip:** insert a 1-hour ON_DUTY_NOT_DRIVING block at "current location" only if you decide pre-trip inspection applies — for simplicity, skip this and start driving immediately from current location toward pickup.
2. **Drive leg 1** (current → pickup): consume drive hours at 55mph. Before consuming, check constraints in this priority order every time before adding driving time:
   - If `cycle_hours_used >= 70`: insert a 34-hour restart (OFF_DUTY block), reset `cycle_hours_used = 0`, reset `duty_hours_in_window = 0`, reset `drive_hours_in_window = 0`, reset `drive_hours_since_break = 0`
   - Else if `duty_hours_in_window >= 14` OR `drive_hours_in_window >= 11`: insert a 10-hour OFF_DUTY block (driver's daily rest), reset `duty_hours_in_window = 0`, `drive_hours_in_window = 0`, `drive_hours_since_break = 0`
   - Else if `drive_hours_since_break >= 8`: insert a 30-minute ON_DUTY_NOT_DRIVING (or OFF_DUTY) block for the required break, reset `drive_hours_since_break = 0`, do NOT reset the 11/14hr counters (the break counts against the 14hr window, per the FMCSA guide's example)
   - Else if `miles_since_fuel >= 1000` and there are still miles left to drive: insert a 30-minute ON_DUTY_NOT_DRIVING fuel stop, reset `miles_since_fuel = 0`
   - Otherwise: consume driving time in reasonable increments (e.g. drive until the next constraint would trigger, don't do it minute-by-minute — compute the max hours you can drive before hitting the nearest of: 11hr limit, 14hr window, 8hr break trigger, or arriving at the destination/fuel threshold — then advance the clock by that amount in one block)
3. **Arrive at pickup:** insert 1 hour ON_DUTY_NOT_DRIVING (pickup). This counts toward `duty_hours_in_window` and `cycle_hours_used` but not driving.
4. **Drive leg 2** (pickup → dropoff): same constraint-checking loop as leg 1, using `remaining_leg2_miles` and continuing `miles_since_fuel` from wherever it left off.
5. **Arrive at dropoff:** insert 1 hour ON_DUTY_NOT_DRIVING (dropoff). Trip ends.

**Splitting into calendar days:** once you have the full ordered event list with cumulative hour offsets, split at every 24-hour boundary to assign `day_index` and produce one log sheet per day. If a block spans midnight, split it into two entries (one ending at 24:00 of day N, one starting at 00:00 of day N+1) — this mirrors exactly what the FMCSA sample log does.

**Write unit tests first** (`test_hos_engine.py`) for at least these cases before wiring up the API:
- Short trip (e.g. 200 total miles) that fits in one day, no violations
- Trip long enough to require one 10-hour reset
- Trip long enough to trigger the 30-minute break mid-drive
- Trip where `current_cycle_used_hrs` is already high (e.g. 65) and forces an early 34-hour restart
- Trip that crosses a fuel stop threshold

### 1.5 API endpoint
`POST /api/plan-trip/`
Request body:
```json
{
  "current_location": "Chicago, IL",
  "pickup_location": "Indianapolis, IN",
  "dropoff_location": "Columbus, OH",
  "current_cycle_used_hrs": 12.5
}
```
Response body:
```json
{
  "route": {
    "geometry": [[lat, lon], ...],
    "total_miles": 350.2,
    "stops": [
      {"type": "pickup", "location": "Indianapolis, IN", "lat": .., "lon": ..},
      {"type": "fuel", "lat": .., "lon": ..},
      {"type": "dropoff", "location": "Columbus, OH", "lat": .., "lon": ..}
    ]
  },
  "daily_logs": [
    {
      "day_index": 0,
      "date_label": "Day 1",
      "totals": {"off_duty": 8.5, "sleeper_berth": 0, "driving": 9.5, "on_duty": 1.0},
      "segments": [
        {"status": "ON_DUTY_NOT_DRIVING", "start": 0, "end": 1, "label": "Pre-trip / Pickup"},
        {"status": "DRIVING", "start": 1, "end": 9.5, "label": "En route"},
        ...
      ]
    }
  ]
}
```
Adjust field names as needed but keep this shape — the frontend below assumes it.

**STOP CONDITION for Sprint 1:** Once `POST /api/plan-trip/` returns correct JSON for a real multi-city trip AND your 5 unit tests pass, stop. Do not add caching, do not add a database, do not add auth. Move to Sprint 2.

---

## SPRINT 2 (Day 2, ~6-7 hrs): React frontend

### 2.1 Setup
```
frontend/
  src/
    components/
      TripForm.jsx
      RouteMap.jsx
      DailyLogSheet.jsx
    api.js
    App.jsx
```
`npm create vite@latest frontend -- --template react`, install `leaflet`, `react-leaflet`.

### 2.2 `TripForm.jsx`
Four inputs matching the API contract exactly (3 text fields + 1 number field), a submit button, loading state, and error display (e.g. "location not found" from geocoding failures). On submit, POST to the backend and pass the response up to `App.jsx`.

### 2.3 `RouteMap.jsx`
- Leaflet map centered on the route bounds
- Draw the route line from `geometry`
- Marker for each stop in `route.stops` with a popup label (pickup / fuel / dropoff / current). Use distinct icon colors per stop type — this is cheap visual polish that directly helps the "UI/UX must be good" grading criterion.

### 2.4 `DailyLogSheet.jsx` — build this to visually resemble the FMCSA paper log grid
For each entry in `daily_logs`, render one SVG panel:
- 4 horizontal rows labeled: Off Duty / Sleeper Berth / Driving / On Duty (Not Driving) — same order as the real form
- X-axis: midnight to midnight, 24 columns (one per hour), with minor gridlines at 15-min marks if you have time, hourly marks are enough for MVP
- For each `segment` in that day, draw a horizontal bold line on the correct row spanning `start` to `end`, with a vertical connector line to the previous segment's row (exactly like the "completed grid" example — the pen moves up/down between rows and across in time)
- Render the day's totals (off/sleeper/driving/on-duty hours) next to the grid, and confirm they sum to 24
- Add a small Remarks strip below with the location label at each status-change point (pull from `label` field)

Keep this to native SVG + a loop over segments — do not pull in a charting library for this, it'll fight you.

**STOP CONDITION for Sprint 2:** form → map → 1+ correctly-drawn log sheet(s) working end-to-end locally against the Django dev server. Don't add route re-planning, don't add drag-to-edit on the map, don't add print/export. Move to Sprint 3.

---


