import type { DailyLog, Segment, Status, StopType } from './api'

/** The rows of the paper form, from top to bottom. */
export const ROWS: { status: Status; name: string; total: keyof DailyLog['totals'] }[] = [
  { status: 'OFF_DUTY', name: 'Off duty', total: 'off_duty' },
  { status: 'SLEEPER_BERTH', name: 'Sleeper berth', total: 'sleeper_berth' },
  { status: 'DRIVING', name: 'Driving', total: 'driving' },
  { status: 'ON_DUTY_NOT_DRIVING', name: 'On duty, not driving', total: 'on_duty' },
]

export const STOPS: Record<StopType, string> = {
  current: 'Start',
  pickup: 'Pickup',
  dropoff: 'Dropoff',
  fuel: 'Fuel',
  break: '30-minute break',
  rest: '10-hour rest',
  restart: '34-hour restart',
}

const minutes = (hours: number) => Math.round(hours * 60)

/** 13.5 becomes "13:30". */
export function clock(hours: number): string {
  const all = minutes(hours)
  return `${String(Math.floor(all / 60)).padStart(2, '0')}:${String(all % 60).padStart(2, '0')}`
}

/** 13.5 becomes "13 h 30 min". */
export function span(hours: number): string {
  const all = minutes(hours)
  const [h, m] = [Math.floor(all / 60), all % 60]
  return [h && `${h} h`, m && `${m} min`].filter(Boolean).join(' ') || '0 min'
}

/** The hour scale of the form, which writes M for midnight and N for noon. */
export const hourName = (hour: number) => (hour % 24 === 0 ? 'M' : hour === 12 ? 'N' : String(hour % 12))

/** One pen line through the whole day, as an SVG path. */
export function penLine(segments: Segment[], x: (hour: number) => number, y: (status: Status) => number): string {
  return segments.map(({ status, start, end }, index) => `${index ? 'V' : `M${x(start)} `}${y(status)}H${x(end)}`).join('')
}
