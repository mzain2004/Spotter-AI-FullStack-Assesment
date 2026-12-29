import { useState } from 'react'
import { planTrip, type Trip, type TripRequest } from './api'
import { LogSheet } from './components/LogSheet'
import { Road } from './components/Road'
import { RouteMap } from './components/RouteMap'
import { TripForm } from './components/TripForm'
import { span } from './log'

export default function App() {
  const [plan, setPlan] = useState<{ trip: Trip; request: TripRequest } | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [working, setWorking] = useState(false)

  async function submit(request: TripRequest) {
    setWorking(true)
    setError(null)
    try {
      setPlan({ trip: await planTrip(request), request })
    } catch (reason) {
      setPlan(null)
      setError((reason as Error).message)
    }
    setWorking(false)
  }

  return (
    <>
      <header className="cab">
        <div className="wrap">
          <p className="name">Spotter ELD</p>
          <h1>Know where you'll sleep before you turn the key</h1>
          <TripForm onSubmit={submit} working={working} />
          {error && <p className="problem" role="alert">{error}</p>}
        </div>
        <Road stops={plan?.trip.route.stops} miles={plan?.trip.route.total_miles} />
      </header>
      <main className="wrap">{plan ? <Plan {...plan} /> : <Rules />}</main>
      <footer className="wrap">
        <p>
          A planning aid for property-carrying drivers on the 70-hour, 8-day schedule. It assumes 55 mph, a full tank and
          a start at midnight, and it knows nothing about traffic, truck routes or parking. The driver stays responsible for the log.
        </p>
      </footer>
    </>
  )
}

function Plan({ trip, request }: { trip: Trip; request: TripRequest }) {
  const { route, summary, daily_logs } = trip
  const driving = daily_logs.reduce((sum, day) => sum + day.totals.driving, 0)
  const days = summary.total_days === 1 ? '1 day' : `${summary.total_days} days`
  return (
    <>
      <section className="summary" aria-live="polite">
        <h2>{request.current_location} to {request.dropoff_location} takes {span(summary.trip_duration_hrs)}</h2>
        <p>
          That is {Math.round(route.total_miles).toLocaleString('en-US')} miles and {span(driving)} of driving, by way of {request.pickup_location}.
          You finish with {span(Math.max(0, 70 - summary.cycle_hours_at_end))} left in your 70-hour cycle.
        </p>
      </section>
      <RouteMap route={route} />
      <section>
        <div className="logs-title">
          <h2>Log sheets for {days}</h2>
          <button type="button" className="button" onClick={() => window.print()}>Print the log sheets</button>
        </div>
        {daily_logs.map((log) => <LogSheet key={log.day_index} log={log} />)}
      </section>
    </>
  )
}

function Rules() {
  return (
    <section className="rules">
      <h2>What the planner keeps track of</h2>
      <dl>
        <div><dt>11 hours</dt><dd>of driving, then a 10-hour rest</dd></div>
        <div><dt>14 hours</dt><dd>on duty, then a 10-hour rest</dd></div>
        <div><dt>8 hours</dt><dd>of driving without a break, then 30 minutes off the road</dd></div>
        <div><dt>70 hours</dt><dd>on duty in 8 days, then a 34-hour restart</dd></div>
        <div><dt>1,000 miles</dt><dd>on one tank, then a 30-minute fuel stop</dd></div>
      </dl>
    </section>
  )
}
