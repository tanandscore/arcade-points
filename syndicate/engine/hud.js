// Canvas HUD: tach + speedo, NOS / Speedbreaker bars, heat gauge, rotating minimap, race panel, radio subtitles, toasts, lens flare.
import { clamp, lerp, TAU, fmtTime, fmtMoney } from "./util";
import { MAP, HALF } from "./roads";

const HF = "Bahnschrift, 'Segoe UI Variable Display', 'Segoe UI', system-ui, sans-serif";
const RED = "#ff4a3d", BLUE = "#4b8bff", AMB = "#ffc34d", CY = "#7fe8ff", WH = "#f4f1ea";
function plate(g, x, y, w, h, c, fill, edge) { g.beginPath(); g.moveTo(x, y); g.lineTo(x + w - c, y); g.lineTo(x + w, y + c); g.lineTo(x + w, y + h); g.lineTo(x + c, y + h); g.lineTo(x, y + h - c); g.closePath(); g.fillStyle = fill; g.fill(); if (edge) { g.strokeStyle = edge; g.lineWidth = 1.5; g.stroke(); } }
const ordinal = (n) => ["1st", "2nd", "3rd", "4th", "5th", "6th"][n - 1] || n + "th";
export class Hud {
  constructor(canvas, net, info) { this.cv = canvas; this.ctx = canvas.getContext("2d"); this.net = net; this.info = info; this.toasts = []; this.radioQ = []; this.w = 0; this.h = 0; this.dpr = 1; this.flash = 0; this.dmg = 0; this.mapImg = null; this.t = 0; this.hit = 0; this.routeCache = null; this.buildMap(); }
  resize(w, h, dpr) { this.w = w; this.h = h; this.dpr = dpr; this.cv.width = Math.floor(w * dpr); this.cv.height = Math.floor(h * dpr); this.cv.style.width = w + "px"; this.cv.style.height = h + "px"; }
  toast(text, kind = "good", ms = 2200, big = false) { const t = this.toasts[this.toasts.length - 1]; if (t && t.text === text && t.age < 0.8) { t.age = 0; t.n++; return; } this.toasts.push({ text, kind, ms: ms / 1000, age: 0, big, n: 1 }); if (this.toasts.length > 5) this.toasts.shift(); }
  radio(text, who = "DISPATCH") { this.radioQ.push({ text, who, age: 0, ms: 3.6 }); if (this.radioQ.length > 2) this.radioQ.shift(); }
  buildMap() {
    const S = 1024, c = document.createElement("canvas"); c.width = c.height = S; const g = c.getContext("2d"), k = S / MAP; g.fillStyle = "#121a22"; g.fillRect(0, 0, S, S);
    // water + land silhouette from terrain height is expensive; draw the sea as a band and keep the rest dark
    g.fillStyle = "#0b2536"; g.fillRect(0, (2050 + HALF) * k, S, S); g.lineCap = "round"; g.lineJoin = "round";
    const W = { highway: 6, highway2: 5, street4: 4.5, street2: 3.4, tunnel: 5, ramp: 3, alley: 2.2, street: 3 };
    for (const pass of [0, 1]) for (const r of this.net.roads) { g.beginPath(); r.samples.forEach((p, i) => { const x = (p.x + HALF) * k, y = (p.z + HALF) * k; i ? g.lineTo(x, y) : g.moveTo(x, y); }); const w = (W[r.kind] || 3.4) * (pass ? 0.7 : 1.4); g.lineWidth = w; g.strokeStyle = pass ? (r.kind === "highway" || r.kind === "highway2" ? "#c9a46a" : r.tunnel ? "#6a7f95" : "#8d98a3") : "#07090c"; g.stroke(); }
    this.mapImg = c; this.mapK = k;
  }
  draw(S, dt) {
    const g = this.ctx, W = this.w, H = this.h, d = this.dpr; this.t += dt; g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, W, H); if (!S || !S.hud) return;
    const u = Math.min(W, H * 1.6) / 1100, sc = clamp(u, 0.6, 1.5);
    this.flare(g, S, W, H); this.damage(g, S, W, H, dt);
    this.speedo(g, S, W - 20 * sc, H - 20 * sc, sc); this.minimap(g, S, 20 * sc, H - 20 * sc, sc); this.heat(g, S, 24 * sc, 22 * sc, sc); this.racePanel(g, S, W, H, sc); this.toastsDraw(g, W, H, dt, sc); this.radioDraw(g, W, H, dt, sc); this.misc(g, S, W, H, sc);
  }
  flare(g, S, W, H) { const f = S.flare; if (!f || !f.front || f.strength < 0.2 || Math.abs(f.x) > 1.3 || Math.abs(f.y) > 1.3) return; const x = (f.x * 0.5 + 0.5) * W, y = (1 - (f.y * 0.5 + 0.5)) * H, a = f.strength * 0.5 * clamp(1.3 - Math.hypot(f.x, f.y) * 0.6, 0, 1) * (S.sunVis ?? 1); if (a < 0.02) return; g.save(); g.globalCompositeOperation = "lighter";
    const gr = g.createRadialGradient(x, y, 0, x, y, 180); gr.addColorStop(0, `rgba(255,220,150,${a * 0.9})`); gr.addColorStop(1, "rgba(255,180,90,0)"); g.fillStyle = gr; g.fillRect(x - 180, y - 180, 360, 360);
    const cx = W / 2, cy = H / 2; for (const [t, r, col] of [[0.5, 26, "255,200,120"], [1.0, 44, "120,200,255"], [1.6, 18, "255,140,90"], [-0.4, 60, "255,230,180"]]) { const px = x + (cx - x) * t, py = y + (cy - y) * t; const gg = g.createRadialGradient(px, py, 0, px, py, r); gg.addColorStop(0, `rgba(${col},${a * 0.28})`); gg.addColorStop(1, `rgba(${col},0)`); g.fillStyle = gg; g.fillRect(px - r, py - r, r * 2, r * 2); } g.restore(); }
  damage(g, S, W, H, dt) { this.hit = Math.max(0, this.hit - dt * 1.6); if (S.hitFlash) { this.hit = Math.min(1, this.hit + S.hitFlash); } const a = this.hit * 0.5 + clamp((S.dmg - 55) / 60, 0, 0.35) * (0.6 + 0.4 * Math.sin(this.t * 6)); if (a > 0.02) { const gr = g.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.85); gr.addColorStop(0, "rgba(180,0,0,0)"); gr.addColorStop(1, `rgba(200,10,10,${a})`); g.fillStyle = gr; g.fillRect(0, 0, W, H); } }
  speedo(g, S, rx, by, sc) {
    const R = 104 * sc, cx = rx - R, cy = by - R, a0 = Math.PI * 0.75, a1 = Math.PI * 2.25; g.save(); g.translate(cx, cy);
    const bg = g.createRadialGradient(0, 0, R * 0.2, 0, 0, R * 1.05); bg.addColorStop(0, "rgba(8,10,14,0.62)"); bg.addColorStop(1, "rgba(8,10,14,0.35)"); g.fillStyle = bg; g.beginPath(); g.arc(0, 0, R * 1.02, 0, TAU); g.fill();
    g.lineWidth = 7 * sc; g.lineCap = "butt"; g.strokeStyle = "rgba(255,255,255,0.16)"; g.beginPath(); g.arc(0, 0, R * 0.86, a0, a1); g.stroke();
    const rf = clamp((S.rpm - 1000) / 7500, 0, 1), red0 = a0 + (a1 - a0) * (7400 - 1000) / 7500; g.strokeStyle = RED; g.beginPath(); g.arc(0, 0, R * 0.86, red0, a1); g.stroke();
    g.strokeStyle = S.nosOn ? CY : rf > 0.8 ? AMB : WH; g.beginPath(); g.arc(0, 0, R * 0.86, a0, a0 + (a1 - a0) * rf); g.stroke();
    g.lineWidth = 2 * sc; g.fillStyle = WH; g.font = `${11 * sc}px ${HF}`; g.textAlign = "center"; g.textBaseline = "middle";
    for (let i = 0; i <= 8; i++) { const a = a0 + (a1 - a0) * (i * 1000) / 7500 * (1000 / 1000) * 1; const aa = a0 + (a1 - a0) * ((i * 1000) / 7500); g.strokeStyle = i >= 7.4 ? RED : "rgba(255,255,255,0.7)"; g.beginPath(); g.moveTo(Math.cos(aa) * R * 0.74, Math.sin(aa) * R * 0.74); g.lineTo(Math.cos(aa) * R * 0.8, Math.sin(aa) * R * 0.8); g.stroke(); g.fillText(String(i), Math.cos(aa) * R * 0.63, Math.sin(aa) * R * 0.63); }
    g.fillStyle = WH; g.font = `italic 800 ${48 * sc}px ${HF}`; const spd = S.unit === "mph" ? S.speed * 0.6214 : S.speed; g.fillText(String(Math.round(spd)), 0, -4 * sc); g.font = `${12 * sc}px ${HF}`; g.fillStyle = "rgba(255,255,255,0.65)"; g.fillText(S.unit === "mph" ? "MPH" : "KM/H", 0, 24 * sc);
    g.font = `800 ${24 * sc}px ${HF}`; g.fillStyle = S.shiftFlash ? AMB : WH; g.fillText(S.gear === 0 ? "R" : String(S.gear), 0, 52 * sc);
    g.restore();
    // NOS + Speedbreaker bars
    const bw = 190 * sc, bx = rx - bw, by2 = by - R * 2 - 14 * sc; const bar = (y, v, col, label, on) => { plate(g, bx, y, bw, 11 * sc, 4 * sc, "rgba(8,10,14,0.6)", "rgba(255,255,255,0.22)"); g.fillStyle = col; g.globalAlpha = on ? 1 : 0.88; g.fillRect(bx + 1, y + 1, (bw - 2) * clamp(v, 0, 1), 11 * sc - 2); g.globalAlpha = 1; g.fillStyle = WH; g.font = `${10 * sc}px ${HF}`; g.textAlign = "left"; g.textBaseline = "alphabetic"; g.fillText(label, bx, y - 3 * sc); };
    bar(by2 - 26 * sc, S.nos / 100, S.nosOn ? "#bff4ff" : CY, "NITROUS", S.nosOn); bar(by2, S.sb, S.sbOn ? "#ffffff" : AMB, S.sb >= 1 ? "SPEEDBREAKER READY  [Q]" : "SPEEDBREAKER", S.sbOn);
    if (S.shiftQ) { g.fillStyle = S.shiftQ === "PERFECT" ? AMB : S.shiftQ === "GOOD" ? "#7dffb0" : "#ff6a5a"; g.font = `700 ${14 * sc}px ${HF}`; g.textAlign = "right"; g.fillText({ PERFECT: "PERFECT SHIFT", GOOD: "GOOD SHIFT", EARLY: "EARLY SHIFT", OVERREV: "OVER-REV" }[S.shiftQ], rx, by2 - 44 * sc); }
    if (S.temp >= 0) bar(by2 - 78 * sc, S.temp, S.temp > 0.75 ? "#ff4d2e" : AMB, "ENGINE TEMP" + (S.temp > 0.75 ? "  OVERHEATING" : ""), S.temp > 0.75);
  }
  heat(g, S, x, y, sc) {
    const st = S.pursuit; if (!st || st.state === "FREE_ROAM") { if (S.bounty >= 0 && !S.race) { plate(g, x, y, 200 * sc, 26 * sc, 8 * sc, "rgba(8,10,14,0.55)", "rgba(255,195,77,0.35)"); g.fillStyle = WH; g.font = `600 ${13 * sc}px ${HF}`; g.textAlign = "left"; g.textBaseline = "middle"; g.fillText("BOUNTY  " + fmtMoney(S.bounty), x + 10 * sc, y + 13 * sc); } return; }
    const w = 270 * sc, flash = Math.floor(this.t * 5) % 2 === 0; plate(g, x, y, w, 88 * sc, 12 * sc, "rgba(8,10,14,0.68)", st.state === "PURSUIT" ? "rgba(255,74,61,0.7)" : "rgba(127,232,255,0.45)"); g.fillStyle = st.state === "PURSUIT" ? RED : CY; g.fillRect(x, y + 12 * sc, 3 * sc, 76 * sc - 12 * sc);
    for (let i = 0; i < 5; i++) { const on = i < st.heat, bx = x + 12 * sc + i * 46 * sc; g.fillStyle = on ? (flash ? RED : BLUE) : "rgba(255,255,255,0.12)"; g.beginPath(); g.moveTo(bx, y + 30 * sc); g.lineTo(bx + 40 * sc, y + 30 * sc); g.lineTo(bx + 34 * sc, y + 12 * sc); g.lineTo(bx + 6 * sc, y + 12 * sc); g.closePath(); g.fill(); }
    g.font = `700 ${15 * sc}px ${HF}`; g.textAlign = "left"; g.textBaseline = "middle"; const lbl = st.state === "PURSUIT" ? "PURSUIT" : st.state === "EVADE" ? "EVADING" : st.state === "COOLDOWN" ? "COOLDOWN" : st.state; g.fillStyle = st.state === "PURSUIT" ? RED : st.state === "EVADE" ? AMB : CY; g.fillText(lbl, x + 12 * sc, y + 48 * sc);
    g.font = `600 ${13 * sc}px ${HF}`; g.fillStyle = WH; g.fillText("Bounty  " + fmtMoney(st.bounty), x + 12 * sc, y + 68 * sc); g.textAlign = "right"; g.fillText(fmtTime(st.time).replace(/\.\d$/, ""), x + w - 12 * sc, y + 68 * sc);
    if (st.state === "EVADE" || st.state === "COOLDOWN") { g.fillStyle = "rgba(255,255,255,0.18)"; g.fillRect(x, y + 88 * sc, w, 7 * sc); g.fillStyle = CY; g.fillRect(x, y + 88 * sc, w * (st.state === "COOLDOWN" ? 1 : clamp(st.cool, 0, 1)), 7 * sc); }
    if (st.hidden) { g.fillStyle = CY; g.font = `600 ${11 * sc}px ${HF}`; g.textAlign = "left"; g.fillText("Hiding: " + st.hidden, x + 150 * sc, y + 48 * sc); }
  }
  minimap(g, S, x, by, sc) {
    const R = 98 * sc, cx = x + R, cy = by - R, rad = 560, k = R / rad, pl = S.pl; if (!pl) return; const sK = this.mapK; g.save(); g.translate(cx, cy); g.beginPath(); g.arc(0, 0, R, 0, TAU); g.clip(); g.fillStyle = "#0b1017"; g.fillRect(-R, -R, R * 2, R * 2);
    g.rotate(pl.h - Math.PI); const pxm = (pl.x + HALF) * sK, pzm = (pl.z + HALF) * sK, s = k / sK; g.scale(s, s); g.translate(-pxm, -pzm); g.drawImage(this.mapImg, 0, 0); const m = (v) => (v + HALF) * sK, dot = (x2, z2, r, col) => { g.fillStyle = col; g.beginPath(); g.arc(m(x2), m(z2), r / s, 0, TAU); g.fill(); };
    if (S.route) { g.strokeStyle = "rgba(127,232,255,0.95)"; g.lineWidth = 3 / s; g.lineJoin = "round"; g.beginPath(); const P = S.route; let first = true; for (let i = 0; i < P.p.length; i += 3) { const q = P.p[i]; if (Math.hypot(q.x - pl.x, q.z - pl.z) > 900) { first = true; continue; } first ? g.moveTo(m(q.x), m(q.z)) : g.lineTo(m(q.x), m(q.z)); first = false; } g.stroke(); }
    if (S.cps) for (const c of S.cps) dot(c.x, c.z, 5, CY);
    for (const h of this.info.garages.slice(0, 40)) if (Math.hypot(h.x - pl.x, h.z - pl.z) < 700) dot(h.x, h.z, 2.6, "rgba(120,255,180,0.8)");
    for (const b of S.breakers || []) if (b.state === "idle") dot(b.x, b.z, 3.2, AMB);
    for (const c of S.cops || []) dot(c.x, c.z, 4.2, Math.floor(this.t * 6) % 2 ? RED : BLUE);
    for (const c of S.racers || []) dot(c.x, c.z, 4.4, "#ff9a3d");
    if (S.heli) dot(S.heli.x, S.heli.z, 5, WH);
    g.restore(); g.save(); g.translate(cx, cy); g.strokeStyle = "rgba(255,255,255,0.5)"; g.lineWidth = 2 * sc; g.beginPath(); g.arc(0, 0, R, 0, TAU); g.stroke(); g.fillStyle = WH; g.beginPath(); g.moveTo(0, -9 * sc); g.lineTo(6 * sc, 7 * sc); g.lineTo(0, 3 * sc); g.lineTo(-6 * sc, 7 * sc); g.closePath(); g.fill(); g.restore();
    if (S.district) { g.fillStyle = "rgba(8,10,14,0.6)"; g.font = `600 ${12 * sc}px ${HF}`; const tw = g.measureText(S.district).width + 16 * sc; g.fillRect(cx - tw / 2, by + 3 * sc - 0, tw, 18 * sc); g.fillStyle = WH; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(S.district, cx, by + 12 * sc); }
  }
  racePanel(g, S, W, H, sc) {
    const r = S.race; if (!r) return; g.textAlign = "center"; g.textBaseline = "middle"; const cx = W / 2;
    if (r.t < 0) { const n = Math.ceil(-r.t); if (n <= 3) { const f = (-r.t) % 1; g.save(); g.globalAlpha = 0.5 + f * 0.5; g.fillStyle = n === 1 ? "#6cff8c" : n === 2 ? AMB : RED; g.font = `900 ${150 * sc * (0.85 + f * 0.25)}px ${HF}`; g.fillText(String(n), cx, H * 0.36); g.restore(); } }
    else if (r.t < 1.2) { g.fillStyle = "#6cff8c"; g.globalAlpha = clamp(1.4 - r.t, 0, 1); g.font = `900 ${120 * sc}px ${HF}`; g.fillText("GO", cx, H * 0.36); g.globalAlpha = 1; }
    plate(g, cx - 150 * sc, 14 * sc, 300 * sc, 66 * sc, 14 * sc, "rgba(8,10,14,0.66)", "rgba(255,195,77,0.4)"); g.fillStyle = WH;
    if (r.type === "circuit" || r.type === "sprint" || r.type === "drag") { g.font = `800 ${34 * sc}px ${HF}`; g.fillText(ordinal(r.place) + " / " + r.count, cx - 70 * sc, 42 * sc); g.font = `600 ${15 * sc}px ${HF}`; g.fillText(fmtTime(Math.max(0, r.time)), cx + 80 * sc, 34 * sc); g.fillStyle = "rgba(255,255,255,0.7)"; g.font = `${12 * sc}px ${HF}`; g.fillText(r.type === "circuit" ? `Lap ${Math.min(r.lap, r.laps)} / ${r.laps}` : r.type === "drag" ? "Quarter mile" : `${Math.max(0, Math.round((r.len - r.pS) / 10) / 100)} km to go`, cx + 80 * sc, 54 * sc); }
    else if (r.type === "toll") { g.font = `800 ${34 * sc}px ${HF}`; g.fillStyle = r.remain < 8 ? RED : WH; g.fillText(fmtTime(Math.max(0, r.remain ?? r.limit)), cx - 50 * sc, 42 * sc); g.fillStyle = WH; g.font = `600 ${14 * sc}px ${HF}`; g.fillText(`Gate ${Math.min(r.cp + 1, r.cpTotal)} / ${r.cpTotal}`, cx + 80 * sc, 42 * sc); }
    else if (r.type === "trap") { g.font = `800 ${30 * sc}px ${HF}`; g.fillText(r.avg ? Math.round(r.avg) + " km/h avg" : "Hit the radars", cx - 20 * sc, 40 * sc); g.font = `600 ${13 * sc}px ${HF}`; g.fillText(`Gantry ${Math.min(r.cp + 1, r.cpTotal)} / ${r.cpTotal}   target 200`, cx, 66 * sc); }
    if (r.wrong > 1) { g.fillStyle = RED; g.font = `800 ${28 * sc}px ${HF}`; g.fillText("WRONG WAY", cx, H * 0.24); }
    if (r.finished) { g.fillStyle = WH; g.font = `900 ${64 * sc}px ${HF}`; g.fillText(r.win ? "FINISH" : "FINISHED", cx, H * 0.34); }
  }
  toastsDraw(g, W, H, dt, sc) {
    let y = H * 0.18; g.textAlign = "center"; g.textBaseline = "middle"; for (let i = this.toasts.length - 1; i >= 0; i--) { const t = this.toasts[i]; t.age += dt; if (t.age > t.ms) { this.toasts.splice(i, 1); continue; } }
    for (const t of this.toasts) { const a = clamp(Math.min(t.age / 0.12, (t.ms - t.age) / 0.35), 0, 1), s = 1 + (1 - clamp(t.age / 0.2, 0, 1)) * 0.25; g.save(); g.globalAlpha = a; g.translate(W / 2, y); g.scale(s, s); g.font = `${t.big ? 800 : 700} ${(t.big ? 30 : 19) * sc}px ${HF}`; g.fillStyle = "rgba(0,0,0,0.55)"; const label = t.text + (t.n > 1 ? "  x" + t.n : ""); g.fillText(label, 2, 2); g.fillStyle = t.kind === "bad" ? RED : t.kind === "cash" ? "#8cff9c" : t.kind === "heat" ? AMB : WH; g.fillText(label, 0, 0); g.restore(); y += (t.big ? 40 : 28) * sc; }
  }
  radioDraw(g, W, H, dt, sc) { for (let i = this.radioQ.length - 1; i >= 0; i--) { const r = this.radioQ[i]; r.age += dt; if (r.age > r.ms) this.radioQ.splice(i, 1); } let y = H - 30 * sc; g.textAlign = "center"; g.textBaseline = "middle"; for (let i = this.radioQ.length - 1; i >= 0; i--) { const r = this.radioQ[i], a = clamp(Math.min(r.age / 0.2, (r.ms - r.age) / 0.4), 0, 1); g.globalAlpha = a; g.font = `600 ${14 * sc}px ${HF}`; const t = r.who + ":  " + r.text, w = g.measureText(t).width + 24 * sc; g.fillStyle = "rgba(8,10,14,0.65)"; g.fillRect(W / 2 - w / 2, y - 14 * sc, w, 26 * sc); g.fillStyle = r.who === "DISPATCH" ? "#9fc4ff" : AMB; g.fillText(t, W / 2, y); g.globalAlpha = 1; y -= 32 * sc; } }
  misc(g, S, W, H, sc) { if (S.speedBreak > 0.05) { g.fillStyle = `rgba(160,210,255,${0.06 * S.speedBreak})`; g.fillRect(0, 0, W, H); } if (S.debug) { g.fillStyle = "rgba(0,0,0,0.6)"; g.fillRect(8, H - 90, 250, 70); g.fillStyle = "#9f9"; g.font = "12px monospace"; g.textAlign = "left"; g.fillText(S.debug, 14, H - 70); } if (S.msg) { g.textAlign = "center"; g.fillStyle = WH; g.font = `700 ${22 * sc}px ${HF}`; g.fillText(S.msg, W / 2, H * 0.62); } }
}
