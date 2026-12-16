export const clamp = (x, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, x))
export const phase = (t, a, b) => clamp((t - a) / (b - a))
export const mix = (a, b, t) => a + (b - a) * t
export function ease(t, a = 0, b = 1) {
  const k = phase(t, a, b)
  return k * k * (3 - 2 * k)
}
export function interval(t, a, b, edge) {
  return ease(t, a, a + edge) * (1 - ease(t, b - edge, b))
}
export function stamp(seconds) {
  return Math.floor(seconds / 60) + ':' + String(Math.floor(seconds % 60)).padStart(2, '0')
}
export const TAU = 2 * Math.PI
