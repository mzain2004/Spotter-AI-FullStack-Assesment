import { useRef, type FormEvent } from 'react'
import type { TripRequest } from '../api'

const EXAMPLES: { name: string; trip: [string, string, string, number] }[] = [
  { name: 'One short day', trip: ['Chicago, IL', 'Indianapolis, IN', 'Columbus, OH', 12.5] },
  { name: 'Nearly out of hours', trip: ['Dallas, TX', 'Houston, TX', 'New Orleans, LA', 62] },
  { name: 'Long enough to refuel', trip: ['Miami, FL', 'Richmond, VA', 'Washington, DC', 5] },
]
const FIELDS = ['current', 'pickup', 'dropoff', 'cycle'] as const

export function TripForm({ onSubmit, working }: { onSubmit: (request: TripRequest) => void; working: boolean }) {
  const form = useRef<HTMLFormElement>(null)

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const field = (name: string) => String(new FormData(event.currentTarget).get(name)).trim()
    onSubmit({
      current_location: field('current'),
      pickup_location: field('pickup'),
      dropoff_location: field('dropoff'),
      current_cycle_used_hrs: Number(field('cycle')),
    })
  }

  function use(trip: (string | number)[]) {
    FIELDS.forEach((name, index) => {
      (form.current!.elements.namedItem(name) as HTMLInputElement).value = String(trip[index])
    })
    form.current!.requestSubmit()
  }

  return (
    <>
      <form ref={form} className="trip" onSubmit={submit}>
        <label>Where you are <input name="current" required minLength={2} maxLength={255} placeholder="Chicago, IL" /></label>
        <label>Pickup <input name="pickup" required minLength={2} maxLength={255} placeholder="Indianapolis, IN" /></label>
        <label>Dropoff <input name="dropoff" required minLength={2} maxLength={255} placeholder="Columbus, OH" /></label>
        <label>Hours used of your 70 <input name="cycle" type="number" required min={0} max={70} step={0.25} defaultValue={0} /></label>
        <button className="button" disabled={working}>{working ? 'Planning' : 'Plan the trip'}</button>
      </form>
      <p className="examples">
        Or try an example:{' '}
        {EXAMPLES.map(({ name, trip }) => <button key={name} type="button" disabled={working} onClick={() => use(trip)}>{name}</button>)}
      </p>
    </>
  )
}
