import { expect, it } from 'vitest'
import type { Segment } from './api'
import { clock, hourName, penLine, span } from './log'

it('writes hours as a time and as a length', () => {
  expect(clock(13.5)).toBe('13:30')
  expect(clock(7.999)).toBe('08:00')
  expect(clock(24)).toBe('24:00')
  expect(span(13.5)).toBe('13 h 30 min')
  expect(span(10)).toBe('10 h')
  expect(span(0.5)).toBe('30 min')
})

it('names the hours like the paper form', () => {
  expect([0, 1, 11, 12, 13, 24].map(hourName)).toEqual(['M', '1', '11', 'N', '1', 'M'])
})

it('draws the day in one line', () => {
  const day = [
    { status: 'DRIVING', start: 0, end: 8 },
    { status: 'OFF_DUTY', start: 8, end: 24 },
  ] as Segment[]
  expect(penLine(day, (hour) => hour * 10, (status) => (status === 'DRIVING' ? 5 : 1))).toBe('M0 5H80V1H240')
})
