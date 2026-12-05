// Rival pace control (Upgrade 150). Original code, inspired by the idea that "catch-up" should be a smooth skill
// shift driven by the gap, not an instant top-speed multiplier.
// gap > 0 means the computer car is AHEAD of the player (metres). Returns a driving-pace multiplier.
export function newPace() { return { i: 0, m: 1, g0: null }; }
export function stepPace(p, gap, dt, o = {}) {
  const { want = 0, lo = 0.9, hi = 1.1, kp = 1 / 700, ki = 1 / 9000, kd = 1 / 90 } = o;
  const err = gap - want;                                   // positive = too far ahead -> ease off
  p.i = Math.max(-300, Math.min(300, p.i + err * dt));        // slow memory of how long the gap has been wrong
  const dg = p.g0 == null ? 0 : (err - p.g0) / Math.max(dt, 1e-3); p.g0 = err; // closing speed
  const target = 1 - (err * kp + p.i * ki + dg * kd);
  const t = Math.max(lo, Math.min(hi, target));
  const rate = t > p.m ? 0.05 : 0.09;                        // per second: speeds up gently, eases off a bit quicker
  p.m += Math.max(-rate * dt, Math.min(rate * dt, t - p.m));
  return p.m;
}
