// Upgrade 148 - smooth motion between physics steps.
// The physics runs a fixed 60 times a second, but screens draw 75, 90, 120 or 144 times a second (or a slightly uneven 60). Drawing the newest
// physics state every time makes a car move in uneven jumps (two frames at one spot, then a leap). The cure used by racing games: remember where each car was
// one step ago, and draw it at the right point BETWEEN then and now. Costs one step (16 ms) of delay; removes the judder completely.
const KEYS = ["x", "y", "z", "yaw", "pitch", "roll", "steer"];
const N = KEYS.length;
let saved = []; // [obj, Float64Array(N)] of the real values while a frame is being drawn
const pool = [];

function vehicles(G) {
  const out = [];
  if (G.player) out.push(G.player);
  const run = G.run;
  if (run && run.racers) for (const r of run.racers) if (r && r.v) out.push(r.v);
  if (G.racers) for (const r of G.racers) if (r && r.v) out.push(r.v);
  if (G.cops) for (const r of G.cops) if (r && r.v) out.push(r.v);
  if (G.traffic) for (const t of G.traffic) if (t) out.push(t);
  return out;
}

// call right BEFORE every physics step
export function snapPrev(G) {
  for (const o of vehicles(G)) {
    let p = o.__ip; if (!p) p = o.__ip = new Float64Array(N + 1);
    for (let i = 0; i < N; i++) { const v = o[KEYS[i]]; p[i] = typeof v === "number" ? v : 0; }
    p[N] = 1; // has a previous pose
  }
}

// call right BEFORE drawing; alpha = 0..1, how far we are from the previous step to the newest one
export function applyInterp(G, alpha) {
  restoreInterp();
  if (!(alpha > 0) || alpha >= 1) return;
  for (const o of vehicles(G)) {
    const p = o.__ip; if (!p || !p[N]) continue;
    const dx = o.x - p[0], dz = o.z - p[2]; let dyaw = o.yaw - p[3];
    while (dyaw > Math.PI) dyaw -= Math.PI * 2; while (dyaw < -Math.PI) dyaw += Math.PI * 2;
    if (dx * dx + dz * dz > 36 || Math.abs(o.y - p[1]) > 4 || Math.abs(dyaw) > 1.0) continue; // a teleport, respawn or spin-out: do not smear it across the screen
    let s = pool.pop(); if (!s) s = new Float64Array(N);
    for (let i = 0; i < N; i++) s[i] = typeof o[KEYS[i]] === "number" ? o[KEYS[i]] : 0;
    saved.push(o, s);
    o.x = p[0] + dx * alpha; o.y = p[1] + (o.y - p[1]) * alpha; o.z = p[2] + dz * alpha; o.yaw = p[3] + dyaw * alpha;
    if (typeof o.pitch === "number") o.pitch = p[4] + (o.pitch - p[4]) * alpha;
    if (typeof o.roll === "number") o.roll = p[5] + (o.roll - p[5]) * alpha;
    if (typeof o.steer === "number") o.steer = p[6] + (o.steer - p[6]) * alpha;
  }
}

// call right AFTER drawing: puts the real physics values back so the next step starts from the truth
export function restoreInterp() {
  for (let i = 0; i < saved.length; i += 2) {
    const o = saved[i], s = saved[i + 1];
    for (let k = 0; k < N; k++) if (typeof o[KEYS[k]] === "number") o[KEYS[k]] = s[k];
    pool.push(s);
  }
  saved.length = 0;
}
