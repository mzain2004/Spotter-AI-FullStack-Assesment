export interface TripRequest {
  current_location: string
  pickup_location: string
  dropoff_location: string
  current_cycle_used_hrs: number
}

export type Status = 'OFF_DUTY' | 'SLEEPER_BERTH' | 'DRIVING' | 'ON_DUTY_NOT_DRIVING'
export type StopType = 'current' | 'pickup' | 'dropoff' | 'fuel' | 'break' | 'rest' | 'restart'

export interface Stop {
  type: StopType
  location: string
  mile_marker: number
  lat: number
  lon: number
}

export interface Segment {
  status: Status
  start: number
  end: number
  duration: number
  label: string
  location: string
}

export interface DailyLog {
  day_index: number
  date_label: string
  totals: { off_duty: number; sleeper_berth: number; driving: number; on_duty: number; total: number }
  segments: Segment[]
}

export interface Trip {
  route: {
    total_miles: number
    leg1_miles: number
    leg2_miles: number
    leg1_geometry: [number, number][]
    leg2_geometry: [number, number][]
    stops: Stop[]
  }
  daily_logs: DailyLog[]
  summary: {
    trip_duration_hrs: number
    total_days: number
    cycle_hours_at_end: number
  }
}

const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export async function planTrip(request: TripRequest): Promise<Trip> {
  let response: Response
  try {
    response = await fetch(`${BASE}/api/plan-trip/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    })
  } catch {
    throw new Error('The planner could not be reached. Check your connection and try again.')
  }
  const answer = await response.json().catch(() => null)
  if (!response.ok || !answer) throw new Error(answer?.error ?? 'The planner has a problem. Try again in a minute.')
  return answer
}
