import type { DailyLog, Status } from '../api'
import { clock, hourName, penLine, ROWS, span } from '../log'

// The grid of the paper form, in SVG units
const LEFT = 150
const HOUR = 30
const TOP = 26
const ROW = 34
const RIGHT = LEFT + 24 * HOUR
const BOTTOM = TOP + ROWS.length * ROW

const x = (hour: number) => LEFT + hour * HOUR
const y = (status: Status) => TOP + (ROWS.findIndex((row) => row.status === status) + 0.5) * ROW

export function LogSheet({ log }: { log: DailyLog }) {
  return (
    <article className="sheet">
      <h3>{log.date_label}</h3>
      <div className="grid" tabIndex={0} role="group" aria-label={`Graph of ${log.date_label}. The same hours are listed below it.`}>
        <svg viewBox={`0 0 ${RIGHT + 66} ${BOTTOM + 6}`} aria-hidden="true">
          {Array.from({ length: 25 }, (_, hour) => (
            <g key={hour}>
              <text x={x(hour)} y={16} textAnchor="middle">{hourName(hour)}</text>
              <line x1={x(hour)} x2={x(hour)} y1={TOP} y2={BOTTOM} />
            </g>
          ))}
          {ROWS.map((row, index) => {
            const top = TOP + index * ROW
            // Quarters of an hour hang from the top of each row, and the half is longer
            const ticks = Array.from({ length: 96 }, (_, quarter) => quarter % 4 && `M${x(quarter / 4)} ${top}v${quarter % 2 ? 7 : 13}`)
            return (
              <g key={row.status}>
                <line x1={LEFT} x2={RIGHT} y1={top} y2={top} />
                <path d={ticks.filter(Boolean).join('')} />
                <text x={LEFT - 10} y={top + 21} textAnchor="end">{row.name}</text>
                <text className="total" x={RIGHT + 60} y={top + 22} textAnchor="end">{log.totals[row.total].toFixed(2)}</text>
              </g>
            )
          })}
          <line x1={LEFT} x2={RIGHT} y1={BOTTOM} y2={BOTTOM} />
          <path className="pen" d={penLine(log.segments, x, y)} />
        </svg>
      </div>
      <h4>Remarks</h4>
      <ol>
        {log.segments.map((segment) => (
          <li key={segment.start}>
            <time>{clock(segment.start)}</time>
            <span>{segment.label}</span>
            <span>{segment.location}</span>
            <span>{span(segment.duration)}</span>
          </li>
        ))}
      </ol>
    </article>
  )
}
