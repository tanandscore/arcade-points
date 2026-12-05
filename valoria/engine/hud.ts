// Valoria HUD: brass-and-parchment diegetic overlay drawn on one 2D canvas (rotating astrolabe minimap, awareness eyes, markers, Chrono-Sense).
import * as THREE from "three";
import { clamp, wrapPi } from "./util";
import { CONTRACTS } from "./campaign";
import { MAP } from "./world";

const BRASS = "#c9a24a", BRASS2 = "#7a5a1e", PARCH = "#ecdcb4", INK = "#1b1510", RED = "#c93a3f", TEAL = "#43c4b6", SERIF = "Georgia,'Palatino Linotype','Book Antiqua',serif";
const V = new THREE.Vector3();

export class Hud { g: any; t: any; 
  constructor(g) { this.g = g; this.t = 0; }
  proj(x, y, z, w, h) { V.set(x, y, z).project(this.g.camera); return { x: (V.x * 0.5 + 0.5) * w, y: (-V.y * 0.5 + 0.5) * h, z: V.z, ok: V.z < 1 && V.z > 0 }; }
  txt(c, s, x, y, size, col = PARCH, al = "left", w = "600") { c.font = `${w} ${size}px ${SERIF}`; c.textAlign = al; c.textBaseline = "middle"; c.lineJoin = "round"; c.lineWidth = Math.max(2, size * 0.18); c.strokeStyle = "rgba(10,7,4,0.85)"; c.strokeText(s, x, y); c.fillStyle = col; c.fillText(s, x, y); }
  plate(c, x, y, w, h, a = 0.62) { c.fillStyle = `rgba(20,14,9,${a})`; c.fillRect(x, y, w, h); c.strokeStyle = BRASS; c.lineWidth = 1.5; c.strokeRect(x + 0.5, y + 0.5, w - 1, h - 1); c.fillStyle = BRASS; for (const [px, py] of [[x, y], [x + w, y], [x, y + h], [x + w, y + h]]) { c.beginPath(); c.arc(px, py, 3, 0, 6.3); c.fill(); } }
  draw(c, w, h, dt) {
    const g = this.g, P = g.P, s = g.save; this.t += dt; c.clearRect(0, 0, w, h); if (g.mode === "menu") return;
    const u = Math.min(w, h) / 720;
    if (g.sense) this.sense(c, w, h);
    if (g.dmgFlash > 0 || P.hp < P.max * 0.28) { const a = Math.max(g.dmgFlash || 0, P.hp < P.max * 0.28 ? 0.18 + Math.sin(this.t * 5) * 0.08 : 0); const gr = c.createRadialGradient(w / 2, h / 2, h * 0.35, w / 2, h / 2, h * 0.85); gr.addColorStop(0, "rgba(160,0,0,0)"); gr.addColorStop(1, `rgba(160,10,10,${a})`); c.fillStyle = gr; c.fillRect(0, 0, w, h); }
    this.markers(c, w, h, u); this.awareness(c, w, h, u); this.minimap(c, w, h, u); this.compass(c, w, h, u); this.top(c, w, h, u); this.items(c, w, h, u);
    // prompt
    if (g.lastPrompt && !g.paused) { const t = g.lastPrompt; c.font = `700 ${18 * u}px ${SERIF}`; const tw = c.measureText(t).width + 40 * u; this.plate(c, w / 2 - tw / 2, h - 118 * u, tw, 34 * u, 0.7); this.txt(c, t, w / 2, h - 101 * u, 18 * u, PARCH, "center", "700"); }
    // status chip
    if (g.status) { const col = g.status === "BLENDED" ? TEAL : g.status === "HIDDEN" ? "#9ab87a" : BRASS; this.txt(c, g.status, w / 2, h - 148 * u, 16 * u, col, "center", "700"); }
    // toasts
    g.toasts.forEach((t, i) => { const a = clamp(t.t / 0.5, 0, 1); c.globalAlpha = a; this.txt(c, t.text, w / 2, 150 * u + i * 26 * u, 18 * u, PARCH, "center"); c.globalAlpha = 1; });
    // banner
    if (g.banner) { const b = g.banner, a = clamp(Math.min(b.t, 4.5 - b.t > 0 ? 1 : 1) , 0, 1) * clamp(b.t / 0.6, 0, 1); c.globalAlpha = a; const y = 96 * u; const gr = c.createLinearGradient(0, y - 40 * u, 0, y + 50 * u); gr.addColorStop(0, "rgba(10,7,4,0)"); gr.addColorStop(0.5, "rgba(10,7,4,0.7)"); gr.addColorStop(1, "rgba(10,7,4,0)"); c.fillStyle = gr; c.fillRect(0, y - 48 * u, w, 100 * u); this.txt(c, b.sub, w / 2, y - 14 * u, 14 * u, BRASS, "center", "700"); this.txt(c, b.title, w / 2, y + 16 * u, 30 * u, PARCH, "center", "700"); c.globalAlpha = 1; }
    // emblem
    if (g.emblem > 0) this.emblem(c, w, h, u, g.emblem);
    // boss bar
    const bs = g.boss; if (bs && bs.active && !bs.dead) { const bw = Math.min(560 * u, w * 0.6), x = w / 2 - bw / 2, y = h - 52 * u; this.txt(c, String((g.boss && g.boss.S && g.boss.S.name) || "MAGISTRATE CASSIAN VANE").toUpperCase(), w / 2, y - 16 * u, 15 * u, PARCH, "center", "700"); c.fillStyle = "rgba(10,7,4,0.8)"; c.fillRect(x, y, bw, 12 * u); const q = clamp(bs.hp / bs.max, 0, 1); const gr = c.createLinearGradient(x, 0, x + bw, 0); gr.addColorStop(0, "#7a1d1d"); gr.addColorStop(1, RED); c.fillStyle = gr; c.fillRect(x, y, bw * q, 12 * u); c.strokeStyle = BRASS; c.lineWidth = 1.5; c.strokeRect(x, y, bw, 12 * u); for (const m of [0.6, 0.3]) { c.fillStyle = BRASS; c.fillRect(x + bw * m - 1, y - 2, 2, 16 * u); } if (bs.tele > 0.05) { this.txt(c, bs.atk && bs.atk.type === "slam" ? "JUMP OR DODGE!" : bs.atk && bs.atk.type === "swing" ? "PARRY (RMB)" : "DODGE (SPACE)", w / 2, h * 0.62, 22 * u, "#ff9a7a", "center", "700"); } }
    // show map
    if (g.showMap) this.fullMap(c, w, h, u);
    if (g.mode === "dead") { c.fillStyle = "rgba(10,0,0,0.45)"; c.fillRect(0, 0, w, h); }
  }
  sense(c, w, h) {
    const g = this.g; const gr = c.createRadialGradient(w / 2, h / 2, h * 0.25, w / 2, h / 2, h * 0.85); gr.addColorStop(0, "rgba(20,70,80,0.10)"); gr.addColorStop(1, "rgba(5,40,55,0.62)"); c.fillStyle = gr; c.fillRect(0, 0, w, h); c.fillStyle = "rgba(60,150,150,0.07)"; c.fillRect(0, 0, w, h);
    const u = Math.min(w, h) / 720;
    for (const o of g.guards) { if (o.dead) continue; const p = this.proj(o.x, o.y + 1.1, o.z, w, h); if (!p.ok) continue; const col = o.state === "combat" ? "#ff4a3a" : o.state === "search" || o.state === "sus" ? "#ffa23a" : "#ffe27a"; const r = (o.isBoss ? 38 : 20) * u * (1 + Math.sin(this.t * 4) * 0.04); c.strokeStyle = col; c.lineWidth = 2.2; c.beginPath(); c.arc(p.x, p.y, r, 0, 6.3); c.stroke(); c.fillStyle = col + "33"; c.fill(); if (o.armored && !o.isBoss) this.txt(c, "ARMORED", p.x, p.y - r - 8 * u, 11 * u, "#ffd0b0", "center", "700"); if (o.kind === "marks") this.txt(c, "MARKSMAN", p.x, p.y - r - 8 * u, 11 * u, "#ffd0b0", "center", "700"); }
    for (const [i, ch] of g.chests.entries()) { if (ch.got) continue; const p = this.proj(ch.x, ch.y + 0.4, ch.z, w, h); if (!p.ok) continue; const d = Math.hypot(ch.x - g.P.x, ch.z - g.P.z); if (d > 70) continue; c.strokeStyle = BRASS; c.lineWidth = 2; c.beginPath(); c.moveTo(p.x, p.y - 12 * u); c.lineTo(p.x + 10 * u, p.y); c.lineTo(p.x, p.y + 12 * u); c.lineTo(p.x - 10 * u, p.y); c.closePath(); c.stroke(); }
    for (const n of g.npcs) { if (n.dead || n.role === "herald") continue; const p = this.proj(n.x, n.y + 1.1, n.z, w, h); if (!p.ok) continue; c.strokeStyle = "#ffffff"; c.lineWidth = 2; c.beginPath(); c.arc(p.x, p.y, 17 * u, 0, 6.3); c.stroke(); this.txt(c, n.name, p.x, p.y - 26 * u, 12 * u, "#ffffff", "center", "700"); }
    this.txt(c, "CHRONO-SENSE", w / 2, h - 176 * u, 14 * u, TEAL, "center", "700");
  }
  markers(c, w, h, u) {
    const g = this.g, P = g.P; for (const m of g.markers) { const ob = m.live || m; const x = m.live ? ob.x : m.x, z = m.live ? ob.z : m.z; const p = this.proj(x, (m.y || 0) + 2.5, z, w, h), d = Math.hypot(x - P.x, z - P.z); const pad = 60 * u; let px = p.x, py = p.y, off = !p.ok || px < pad || px > w - pad || py < pad || py > h - pad; if (!p.ok) { px = w - px; py = h - py; } px = clamp(px, pad, w - pad); py = clamp(py, pad, h - pad - 80 * u);
      c.save(); c.translate(px, py); c.fillStyle = "#e8c860"; c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.moveTo(0, -11 * u); c.lineTo(8 * u, 0); c.lineTo(0, 11 * u); c.lineTo(-8 * u, 0); c.closePath(); c.fill(); c.stroke(); c.restore(); this.txt(c, `${m.label}  ${Math.round(d)}m`, px, py + 22 * u, 12 * u, PARCH, "center", "700"); }
  }
  awareness(c, w, h, u) {
    const g = this.g; for (const o of g.guards) { if (o.dead || (o.isBoss)) continue; if (!(o.aware > 0.04 || o.state === "combat")) continue; const p = this.proj(o.x, o.y + 2.25, o.z, w, h); const col = o.state === "combat" ? RED : o.aware > 0.75 ? "#ff8a3a" : "#ffd45a"; const q = o.state === "combat" ? 1 : o.aware;
      if (p.ok && p.x > 0 && p.x < w && p.y > 0 && p.y < h) { const r = 15 * u; c.lineWidth = 3.5; c.strokeStyle = "rgba(10,7,4,0.7)"; c.beginPath(); c.arc(p.x, p.y, r, 0, 6.3); c.stroke(); c.strokeStyle = col; c.beginPath(); c.arc(p.x, p.y, r, -Math.PI / 2, -Math.PI / 2 + q * 6.283); c.stroke(); this.txt(c, o.state === "combat" ? "!" : o.aware > 0.75 ? "?" : "·", p.x, p.y + 1, 17 * u, col, "center", "900"); if (o.tele > 0.1) { c.strokeStyle = "#ff4a3a"; c.lineWidth = 3; c.beginPath(); c.arc(p.x, p.y, r + 7 * u, -Math.PI / 2, -Math.PI / 2 + o.tele * 6.283); c.stroke(); } }
      else if (o.state !== "patrol" && o.state !== "idle") { const ang = Math.atan2(o.x - g.P.x, o.z - g.P.z), rel = wrapPi(ang - g.camYaw); const cx = w / 2 + Math.sin(-rel) * Math.min(w, h) * 0.38, cy = h / 2 - Math.cos(rel) * Math.min(w, h) * 0.34; c.save(); c.translate(cx, cy); c.rotate(-rel); c.fillStyle = col; c.beginPath(); c.moveTo(0, -12 * u); c.lineTo(9 * u, 8 * u); c.lineTo(-9 * u, 8 * u); c.closePath(); c.fill(); c.restore(); } }
  }
  mm(g, R, sc, x, z) { const P = g.P, cy = g.camYaw, dx = x - P.x, dz = z - P.z, s = Math.sin(cy), co = Math.cos(cy); return { x: (-co * dx + s * dz) * sc, y: -(s * dx + co * dz) * sc }; }
  minimap(c, w, h, u) {
    const g = this.g, P = g.P, R = 92 * u, cx = R + 34 * u, cy = h - R - 34 * u, sc = R / 62, yaw = g.camYaw, sn = Math.sin(yaw), cs = Math.cos(yaw);
    c.save(); c.translate(cx, cy); c.beginPath(); c.arc(0, 0, R, 0, 6.3); c.clip(); c.fillStyle = "#0b0a08"; c.fillRect(-R, -R, 2 * R, 2 * R); c.save(); c.scale(sc, sc); c.transform(-cs, -sn, sn, -cs, 0, 0); c.translate(-P.x, -P.z); c.drawImage(g.plan, MAP.x0, MAP.z0, MAP.w, MAP.h); c.drawImage(g.fogCv, MAP.x0, MAP.z0, MAP.w, MAP.h); c.restore();
    // icons
    const ic = (x, z, fn) => { const p = this.mm(g, R, sc, x, z); if (p.x * p.x + p.y * p.y > R * R * 0.97) return; c.save(); c.translate(p.x, p.y); fn(); c.restore(); };
    for (const sp of g.spires) ic(sp.x, sp.z, () => { c.fillStyle = sp.done ? BRASS : "#6a5a3a"; c.strokeStyle = INK; c.lineWidth = 1.5; c.beginPath(); c.moveTo(0, -8 * u); c.lineTo(6 * u, 6 * u); c.lineTo(-6 * u, 6 * u); c.closePath(); c.fill(); c.stroke(); });
    for (const ch of g.chests) if (!ch.got && (ch.seen || g.sense)) ic(ch.x, ch.z, () => { c.fillStyle = "#e8c860"; c.fillRect(-3 * u, -3 * u, 6 * u, 6 * u); });
    for (const m of g.markers) { const ob = m.live || m; ic(ob.x, ob.z, () => { c.fillStyle = "#ffeaa0"; c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.moveTo(0, -8 * u); c.lineTo(6 * u, 0); c.lineTo(0, 8 * u); c.lineTo(-6 * u, 0); c.closePath(); c.fill(); c.stroke(); }); }
    for (const o of g.guards) { if (o.dead) continue; const vis = g.sense || o.aware > 0.3 || o.state === "combat"; if (!vis) continue; ic(o.x, o.z, () => { c.fillStyle = o.state === "combat" ? RED : o.aware > 0.3 ? "#ff9a2e" : "#ffe27a"; c.beginPath(); c.arc(0, 0, 3.6 * u, 0, 6.3); c.fill(); c.strokeStyle = INK; c.lineWidth = 1; c.stroke(); if (g.sense && !o.isBoss) { c.rotate(-(o.yaw + o.scan - yaw)); c.fillStyle = "rgba(255,226,122,0.22)"; c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, 20 * u, -Math.PI / 2 - 0.57, -Math.PI / 2 + 0.57); c.closePath(); c.fill(); } }); }
    c.restore();
    // player arrow
    c.save(); c.translate(cx, cy); c.rotate(g.camYaw - P.yaw); c.fillStyle = PARCH; c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.moveTo(0, -9 * u); c.lineTo(6 * u, 7 * u); c.lineTo(0, 3 * u); c.lineTo(-6 * u, 7 * u); c.closePath(); c.fill(); c.stroke(); c.restore();
    // astrolabe ring: brass, with health and focus arcs
    c.save(); c.translate(cx, cy); c.lineWidth = 9 * u; c.strokeStyle = "#2a1f12"; c.beginPath(); c.arc(0, 0, R + 5 * u, 0, 6.3); c.stroke(); c.lineWidth = 3 * u; c.strokeStyle = BRASS; c.beginPath(); c.arc(0, 0, R + 10 * u, 0, 6.3); c.stroke(); c.beginPath(); c.arc(0, 0, R + 0.5 * u, 0, 6.3); c.stroke();
    const a0 = Math.PI * 0.75, span = Math.PI * 1.5, q = clamp(P.hp / P.max, 0, 1); c.lineWidth = 6 * u; c.lineCap = "round"; c.strokeStyle = "rgba(0,0,0,0.5)"; c.beginPath(); c.arc(0, 0, R + 5 * u, a0, a0 + span); c.stroke(); const hg = c.createLinearGradient(-R, 0, R, 0); hg.addColorStop(0, "#8a1d22"); hg.addColorStop(1, "#e0903a"); c.strokeStyle = q < 0.3 ? RED : hg; c.beginPath(); c.arc(0, 0, R + 5 * u, a0, a0 + span * q); c.stroke();
    c.lineWidth = 3 * u; c.strokeStyle = "rgba(0,0,0,0.5)"; c.beginPath(); c.arc(0, 0, R + 14.5 * u, a0, a0 + span); c.stroke(); c.strokeStyle = g.sense ? "#8affee" : TEAL; c.beginPath(); c.arc(0, 0, R + 14.5 * u, a0, a0 + span * clamp(g.focus, 0, 1)); c.stroke(); c.lineCap = "butt";
    // north tick
    const na = Math.atan2(Math.sin(yaw) * 0 + -(-1) * 0, 1); const nx = -Math.sin(yaw) * 1, ny = Math.cos(yaw) * 1; c.fillStyle = BRASS; c.beginPath(); c.arc(nx * (R + 22 * u), ny * (R + 22 * u), 9 * u, 0, 6.3); c.fillStyle = "#2a1f12"; c.fill(); this.txt(c, "N", nx * (R + 22 * u), ny * (R + 22 * u), 12 * u, BRASS, "center", "800"); c.restore();
    this.txt(c, `${Math.ceil(P.hp)}`, cx, cy + R + 30 * u, 13 * u, PARCH, "center", "700");
    this.txt(c, P.x > 176 ? "THE SAFFRON BAZAAR" : P.z < -360 ? "THE SUNKEN SANCTUM" : P.z < -180 ? "THE ASHWOOD HOLLOW" : "VALORIAN HARBOR QUARTER", cx, cy - R - 28 * u, 10 * u, "rgba(236,220,180,0.7)", "center", "700");
  }
  top(c, w, h, u) {
    const g = this.g, s = g.save, cur = g.cur, ct = cur && CONTRACTS[cur.id];
    const x = 28 * u, y = 24 * u; const lines = []; if (ct) { lines.push([ct.name.toUpperCase(), 13, BRASS]); const st = g.stepText(); if (st) lines.push([st, 17, PARCH]); if (g.rr && cur.id === "rooftop") lines.push([`${g.rr.n}/5 flags   ${Math.max(0, 90 - Math.floor(g.rr.t))}s`, 15, TEAL]); } else { lines.push(["FREE ROAM", 13, BRASS]); lines.push(["Open the pause menu for contracts and the forge", 14, "rgba(236,220,180,0.8)"]); }
    c.font = `600 17px ${SERIF}`; let mw = 0; for (const l of lines) { c.font = `600 ${l[1] * u}px ${SERIF}`; mw = Math.max(mw, c.measureText(l[0]).width); } this.plate(c, x - 10 * u, y - 12 * u, mw + 36 * u, 22 * u + lines.length * 24 * u, 0.55); lines.forEach((l, i) => this.txt(c, l[0], x + 4 * u, y + 6 * u + i * 24 * u, l[1] * u, l[2], "left", i ? "600" : "700"));
    // gold
    this.txt(c, `${s.gold.toLocaleString()} florins`, x + 4 * u, y + 18 * u + lines.length * 24 * u + 16 * u, 15 * u, "#e8c860", "left", "700");
    // notoriety
    const nw = 230 * u, nx = w - nw - 28 * u, ny = 26 * u; this.txt(c, "NOTORIETY", nx + nw, ny, 13 * u, BRASS, "right", "700"); c.fillStyle = "rgba(10,7,4,0.75)"; c.fillRect(nx, ny + 12 * u, nw, 12 * u); const nt = s.notor / 100, gr = c.createLinearGradient(nx, 0, nx + nw, 0); gr.addColorStop(0, "#b89a3a"); gr.addColorStop(0.5, "#d6702a"); gr.addColorStop(1, RED); c.fillStyle = gr; c.fillRect(nx, ny + 12 * u, nw * nt, 12 * u); c.strokeStyle = BRASS; c.lineWidth = 1.5; c.strokeRect(nx, ny + 12 * u, nw, 12 * u); for (const m of [0.5, 0.8]) { c.fillStyle = BRASS; c.fillRect(nx + nw * m - 1, ny + 9 * u, 2, 18 * u); } this.txt(c, `${Math.round(s.notor)}%`, nx - 8 * u, ny + 18 * u, 15 * u, s.notor > 50 ? "#ff9a7a" : PARCH, "right", "700");
    if (g.tens > 0.9) this.txt(c, "HUNTED", nx + nw, ny + 40 * u, 13 * u, RED, "right", "700"); else if (g.tens > 0.3) this.txt(c, "SUSPICIOUS", nx + nw, ny + 40 * u, 13 * u, "#ffb04a", "right", "700");
  }
  items(c, w, h, u) {
    const g = this.g, s = g.save, inv = s.inv, P = g.P; const it = [["R", "Knives", inv.knives], ["Q", "Smoke", inv.smoke], ["F", "Dart", inv.dart], ["H", "Medicine", inv.med]]; const bw = 66 * u, gap = 8 * u, tw = it.length * (bw + gap) + bw; const x0 = w - tw - 28 * u, y0 = h - 88 * u;
    it.forEach(([k, name, n], i) => { const x = x0 + i * (bw + gap); this.plate(c, x, y0, bw, 58 * u, n > 0 ? 0.62 : 0.4); this.txt(c, k, x + 12 * u, y0 + 13 * u, 12 * u, BRASS, "left", "800"); this.glyph(c, name, x + bw / 2, y0 + 28 * u, u, n > 0); this.txt(c, `${n}`, x + bw - 11 * u, y0 + 45 * u, 15 * u, n > 0 ? PARCH : "rgba(236,220,180,0.4)", "right", "800"); this.txt(c, name, x + bw / 2, y0 + 51 * u, 9 * u, "rgba(236,220,180,0.7)", "center", "700"); });
    const x = x0 + it.length * (bw + gap); this.plate(c, x, y0, bw, 58 * u, g.sense ? 0.85 : 0.62); this.txt(c, "V", x + 12 * u, y0 + 13 * u, 12 * u, TEAL, "left", "800"); c.strokeStyle = g.sense ? "#8affee" : TEAL; c.lineWidth = 2 * u; c.beginPath(); c.ellipse(x + bw / 2, y0 + 28 * u, 14 * u, 8 * u, 0, 0, 6.3); c.stroke(); c.fillStyle = g.sense ? "#8affee" : TEAL; c.beginPath(); c.arc(x + bw / 2, y0 + 28 * u, 4 * u, 0, 6.3); c.fill(); this.txt(c, "Chrono", x + bw / 2, y0 + 51 * u, 9 * u, "rgba(236,220,180,0.7)", "center", "700");
    // combat hints
    const hint = "LMB strike   RMB parry   E kick   Space dodge / jump   C sneak   Tab lock"; this.txt(c, hint, w - 28 * u, h - 14 * u, 11 * u, "rgba(236,220,180,0.45)", "right", "600");
  }
  glyph(c, n, x, y, u, on) { c.save(); c.translate(x, y); c.strokeStyle = on ? PARCH : "rgba(236,220,180,0.35)"; c.fillStyle = c.strokeStyle; c.lineWidth = 2 * u; if (n === "Knives") { c.rotate(-0.8); c.beginPath(); c.moveTo(0, -12 * u); c.lineTo(3 * u, 4 * u); c.lineTo(-3 * u, 4 * u); c.closePath(); c.fill(); c.fillRect(-1.5 * u, 4 * u, 3 * u, 8 * u); } else if (n === "Smoke") { c.beginPath(); c.arc(0, 2 * u, 8 * u, 0, 6.3); c.fill(); c.fillRect(-2 * u, -12 * u, 4 * u, 6 * u); } else if (n === "Dart") { c.beginPath(); c.moveTo(-11 * u, 0); c.lineTo(10 * u, 0); c.stroke(); c.beginPath(); c.moveTo(10 * u, 0); c.lineTo(5 * u, -4 * u); c.lineTo(5 * u, 4 * u); c.closePath(); c.fillStyle = on ? "#7bff9a" : c.fillStyle; c.fill(); } else { c.beginPath(); c.moveTo(-3 * u, -12 * u); c.lineTo(3 * u, -12 * u); c.lineTo(3 * u, -6 * u); c.lineTo(9 * u, 8 * u); c.lineTo(-9 * u, 8 * u); c.lineTo(-3 * u, -6 * u); c.closePath(); c.fillStyle = on ? RED : c.fillStyle; c.fill(); } c.restore(); }
  emblem(c, w, h, u, t) {
    const a = clamp(t / 0.8, 0, 1) * clamp((4.5 - t) / 0.4, 0, 1) + (t < 3.8 ? 0 : 0), x = w - 150 * u, y = 150 * u + 26 * u; c.save(); c.globalAlpha = clamp(Math.min(t, 1), 0, 1); c.translate(x, y);
    const r = 34 * u, rot = this.t * 0.6; c.strokeStyle = BRASS; c.lineWidth = 3 * u; c.beginPath(); c.arc(0, 0, r, 0, 6.3); c.stroke(); c.lineWidth = 1.5 * u; c.beginPath(); c.arc(0, 0, r + 6 * u, 0, 6.3); c.stroke(); for (let i = 0; i < 12; i++) { const an = rot + (i * Math.PI) / 6; c.beginPath(); c.moveTo(Math.cos(an) * (r + 6 * u), Math.sin(an) * (r + 6 * u)); c.lineTo(Math.cos(an) * (r + 12 * u), Math.sin(an) * (r + 12 * u)); c.stroke(); }
    c.fillStyle = "rgba(20,14,9,0.8)"; c.beginPath(); c.arc(0, 0, r - 2, 0, 6.3); c.fill(); c.strokeStyle = PARCH; c.lineWidth = 2.2 * u; c.beginPath(); c.moveTo(0, -20 * u); c.lineTo(18 * u, 12 * u); c.lineTo(-18 * u, 12 * u); c.closePath(); c.stroke(); c.fillStyle = TEAL; c.beginPath(); c.ellipse(0, 3 * u, 9 * u, 5 * u, 0, 0, 6.3); c.fill(); c.fillStyle = INK; c.beginPath(); c.arc(0, 3 * u, 2.6 * u, 0, 6.3); c.fill();
    this.txt(c, "PROGRESS SYNCHRONIZED", 0, r + 34 * u, 14 * u, PARCH, "center", "700"); c.restore();
  }
  compass(c, w, h, u) {
    const g = this.g, P = g.P, cw = Math.min(520 * u, w * 0.38), cx = w / 2, y = 26 * u, sc = cw / Math.PI, yaw = g.camYaw;
    const rel = (a) => wrapPi(a - yaw), X = (a) => cx - rel(a) * sc, inb = (x) => x > cx - cw / 2 && x < cx + cw / 2;
    c.save(); const gr = c.createLinearGradient(cx - cw / 2, 0, cx + cw / 2, 0); gr.addColorStop(0, "rgba(236,220,180,0)"); gr.addColorStop(0.5, "rgba(236,220,180,0.55)"); gr.addColorStop(1, "rgba(236,220,180,0)"); c.fillStyle = gr; c.fillRect(cx - cw / 2, y + 8 * u, cw, 1.5 * u);
    for (let d = 0; d < 360; d += 15) { const a = (d * Math.PI) / 180, x = X(a); if (!inb(x)) continue; const al = 1 - Math.abs(x - cx) / (cw / 2); c.globalAlpha = al * 0.8; c.fillStyle = PARCH; c.fillRect(x - 0.5, y + 4 * u, 1.2, d % 90 === 0 ? 8 * u : 4 * u); }
    for (const [nm, a] of [["N", Math.PI], ["E", Math.PI / 2], ["S", 0], ["W", -Math.PI / 2]] as [string, number][]) { const x = X(a); if (inb(x)) { c.globalAlpha = 1 - Math.abs(x - cx) / (cw / 2); this.txt(c, nm, x, y - 6 * u, 13 * u, nm === "N" ? RED : PARCH, "center", "800"); } }
    c.globalAlpha = 1; c.fillStyle = BRASS; c.beginPath(); c.moveTo(cx, y + 14 * u); c.lineTo(cx - 4 * u, y + 21 * u); c.lineTo(cx + 4 * u, y + 21 * u); c.closePath(); c.fill();
    const pt = (wx, wz, kind) => { const a = Math.atan2(wx - P.x, wz - P.z); let x = X(a); const off = !inb(x); x = clamp(x, cx - cw / 2, cx + cw / 2); c.globalAlpha = off ? 0.45 : 1; c.save(); c.translate(x, y + 5 * u); c.strokeStyle = INK; c.lineWidth = 1.4; if (kind === "job") { c.fillStyle = "#ffeaa0"; c.beginPath(); c.moveTo(0, -6 * u); c.lineTo(5 * u, 0); c.lineTo(0, 6 * u); c.lineTo(-5 * u, 0); c.closePath(); } else { c.fillStyle = "#c9a45a"; c.beginPath(); c.moveTo(0, -6 * u); c.lineTo(5 * u, 5 * u); c.lineTo(-5 * u, 5 * u); c.closePath(); } c.fill(); c.stroke(); c.restore(); c.globalAlpha = 1; };
    for (const sp of g.spires) if (!sp.done && Math.hypot(sp.x - P.x, sp.z - P.z) < 170) pt(sp.x, sp.z, "spire");
    for (const mk of g.markers) { const ob = mk.live || mk; pt(ob.x, ob.z, "job"); }
    c.restore();
  }
  fullMap(c, w, h, u) {
    const g = this.g, P = g.P, Z = g.mapZ || 1, M = g.mapC || (g.mapC = [P.x, P.z]);
    const lw = Math.min(230 * u, w * 0.22), vx = 24 * u + lw + 14 * u, vy = 50 * u, vw = w - vx - 24 * u, vh = h - vy - 52 * u, k0 = Math.min(vw / MAP.w, vh / MAP.h), k = k0 * Z;
    c.fillStyle = "rgba(6,4,2,0.88)"; c.fillRect(0, 0, w, h); this.txt(c, "THE REALM OF VALORIA", vx + vw / 2, 30 * u, 20 * u, PARCH, "center", "700");
    this.plate(c, vx - 6, vy - 6, vw + 12, vh + 12, 0.95);
    c.save(); c.beginPath(); c.rect(vx, vy, vw, vh); c.clip();
    const m = (x, z) => [vx + vw / 2 + (x - M[0]) * k, vy + vh / 2 + (z - M[1]) * k];
    { const [ix, iy] = m(MAP.x0, MAP.z0); c.fillStyle = "#0b0a08"; c.fillRect(vx, vy, vw, vh); c.drawImage(g.plan, ix, iy, MAP.w * k, MAP.h * k); c.drawImage(g.fogCv, ix, iy, MAP.w * k, MAP.h * k); }
    // district names
    const DIST: [string, number, number, number][] = [["THE HARBOR", 0, 40, 0], ["THE ASHWOOD HOLLOW", -40, -262, 1], ["THE SUNKEN SANCTUM", 0, -482, 2], ["THE SAFFRON BAZAAR", 270, -275, 3]];
    c.globalAlpha = 0.55; for (const [nm, x, z] of DIST) { const [a, b] = m(x, z); this.txt(c, nm, a, b, Math.max(13, 17 * u * Math.min(1.6, Z * 0.9 + 0.3)), BRASS, "center", "800"); } c.globalAlpha = 1;
    const ic = (kind, x, y, done) => { c.save(); c.translate(x, y); c.lineWidth = 1.6; c.strokeStyle = INK; if (kind === "spire") { c.fillStyle = done ? BRASS : "#6a5a3a"; c.beginPath(); c.moveTo(0, -9 * u); c.lineTo(7 * u, 6 * u); c.lineTo(-7 * u, 6 * u); c.closePath(); c.fill(); c.stroke(); if (!done) { c.fillStyle = "#e8d8a8"; c.fillRect(-1 * u, -2 * u, 2 * u, 5 * u); } } else if (kind === "chest") { c.fillStyle = "#e8c860"; c.fillRect(-4 * u, -3 * u, 8 * u, 6 * u); c.strokeRect(-4 * u, -3 * u, 8 * u, 6 * u); c.fillStyle = INK; c.fillRect(-1 * u, -1 * u, 2 * u, 3 * u); } else if (kind === "job") { c.fillStyle = "#ffeaa0"; c.beginPath(); c.moveTo(0, -10 * u); c.lineTo(8 * u, 0); c.lineTo(0, 10 * u); c.lineTo(-8 * u, 0); c.closePath(); c.fill(); c.stroke(); } else if (kind === "safe") { c.fillStyle = RED; c.beginPath(); c.arc(0, 0, 6 * u, 0, 6.3); c.fill(); c.stroke(); c.fillStyle = PARCH; c.fillRect(-1.5 * u, -4 * u, 3 * u, 8 * u); c.fillRect(-4 * u, -1.5 * u, 8 * u, 3 * u); } else if (kind === "hay") { c.fillStyle = "#b8a050"; c.beginPath(); c.arc(0, 0, 3.5 * u, 0, 6.3); c.fill(); c.stroke(); } c.restore(); };
    for (const hy of g.hay) { if (hy.tower != null) continue; const [x, y] = m(hy.x, hy.z); if (Z > 1.6) ic("hay", x, y, false); }
    for (const sp of g.spires) { const [x, y] = m(sp.x, sp.z); ic("spire", x, y, sp.done); if (Z > 1.2 || sp.done) this.txt(c, sp.name, x, y + 19 * u, 11 * u, PARCH, "center"); }
    for (const ch of g.chests) if (!ch.got && ch.seen) { const [x, y] = m(ch.x, ch.z); ic("chest", x, y, false); }
    for (const mk of g.markers) { const ob = mk.live || mk, [x, y] = m(ob.x, ob.z); ic("job", x, y, false); this.txt(c, mk.label, x, y - 16 * u, 11 * u, PARCH, "center", "700"); }
    { const [x, y] = m(g.safehouse.x, g.safehouse.z); ic("safe", x, y, false); this.txt(c, "Safehouse and forge", x, y + 16 * u, 11 * u, PARCH, "center"); }
    { const [px, py] = m(P.x, P.z); c.save(); c.translate(px, py); c.rotate(-P.yaw + Math.PI); c.fillStyle = PARCH; c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.moveTo(0, -10 * u); c.lineTo(7 * u, 8 * u); c.lineTo(0, 4 * u); c.lineTo(-7 * u, 8 * u); c.closePath(); c.fill(); c.stroke(); c.restore(); }
    c.restore();
    // legend and tallies
    const lx = 24 * u, ly = vy - 6; this.plate(c, lx, ly, lw, vh + 12, 0.9); this.txt(c, "LEGEND", lx + lw / 2, ly + 22 * u, 14 * u, BRASS, "center", "800");
    const rows: [string, string][] = [["spire", "Bell tower"], ["chest", "Treasure chest"], ["job", "Contract objective"], ["safe", "Safehouse and forge"], ["hay", "Hiding cart"]]; rows.forEach(([kd, nm], i) => { const y = ly + 52 * u + i * 30 * u; ic(kd, lx + 22 * u, y, kd === "spire"); this.txt(c, nm, lx + 42 * u, y + 4 * u, 12 * u, PARCH, "left"); });
    const ty = ly + 52 * u + rows.length * 30 * u + 18 * u; this.txt(c, "SYNCHRONIZED", lx + lw / 2, ty, 12 * u, BRASS, "center", "800");
    const ds = ["Harbor", "Hollow", "Sanctum", "Bazaar"], dd = [[0, 1, 2], [3, 4, 5, 6], [7, 8, 9, 10, 11], [12, 13, 14]]; dd.forEach((ids, i) => { const n = ids.filter((id) => g.save.spires[id]).length; this.txt(c, ds[i], lx + 16 * u, ty + 24 * u + i * 22 * u, 12 * u, PARCH, "left"); this.txt(c, `${n} / ${ids.length}`, lx + lw - 16 * u, ty + 24 * u + i * 22 * u, 12 * u, n === ids.length ? BRASS : "rgba(236,220,180,0.75)", "right", "700"); });
    this.txt(c, `Treasure ${g.save.chests.length} / ${g.chests.length}`, lx + lw / 2, ty + 24 * u + 4 * 22 * u + 14 * u, 12 * u, PARCH, "center", "700");
    this.txt(c, "+ / -  zoom      arrows or WASD  pan      C  find me      M  close", w / 2, h - 22 * u, 13 * u, "rgba(236,220,180,0.75)", "center");
  }
}
