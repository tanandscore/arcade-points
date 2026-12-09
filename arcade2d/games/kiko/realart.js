// Kiko Leap — real-art characters. Every person here is a real 3D model, posed and rendered to frames (spritemeta.js);
// fire, wisps and storm clouds are light and smoke, not faces. Same "feet at (x, y)" rule as art.js.
import { clamp } from "../../core/util";
import { realSheet, frameOf, drawReal, realShadow, drawFlame, drawWisp, drawStormCloud } from "../../core/realsprite";
import { KIKO_SPRITES as M } from "./spritemeta";

const S = (k) => realSheet("kiko", k, M[k]);
const TAU = Math.PI * 2;
export const HERO_H = 58;
export function realReady() { return S("hero").ok; }
export function preloadReal() { for (const k of Object.keys(M)) S(k); }

// ---------------------------------------------------------------- the hero (a duelist from the hill country)
export function drawHeroReal(g, p) {
  const sh = S("hero"); if (!sh.ok) return true; const m = sh.meta, t = p.t || 0;
  let fr, rot = 0;
  if (p.mood === "hurt") fr = frameOf(m, "hurt");
  else if (p.pound === 1) { fr = frameOf(m, "pound"); rot = t * 26 * (p.face || 1); }
  else if (p.pound === 2) fr = frameOf(m, "pound");
  else if (p.air) fr = p.glide ? frameOf(m, "glide") : (p.vy || 0) < 60 ? frameOf(m, "jump") : frameOf(m, "fall");
  else if ((p.speed || 0) > 0.08) { const a = m.anims.run; fr = a.start + ((Math.floor(((p.run || 0) / TAU) * a.n) % a.n) + a.n) % a.n; }
  else fr = frameOf(m, "idle", t, 1.3);
  const glow = p.power ? { color: `hsla(${(t * 240) % 360},100%,70%,0.9)`, r: 62, a: 0.55 } : p.glide ? { color: "rgba(190,255,220,.6)", r: 46, a: 0.35 } : null;
  drawReal(g, sh, fr, p.x, p.y, HERO_H, { face: p.face || 1, alpha: p.alpha, rot, sx: clamp(p.sx || 1, 0.8, 1.25), sy: clamp(p.sy || 1, 0.8, 1.25), glow, flash: p.mood === "hurt" ? 0.35 : 0 });
  if (p.glide) { // a glider cloak catching the wind: two streams of light from the hands
    g.save(); g.globalCompositeOperation = "lighter"; g.strokeStyle = "rgba(200,255,230,.35)"; g.lineWidth = 2;
    for (const s of [-1, 1]) { g.beginPath(); g.moveTo(p.x + s * 22, p.y - 40); g.quadraticCurveTo(p.x + s * 30 - (p.face || 1) * 18, p.y - 30 + Math.sin(t * 20) * 3, p.x + s * 18 - (p.face || 1) * 40, p.y - 36); g.stroke(); }
    g.restore();
  }
  return true;
}

// ---------------------------------------------------------------- enemies
const deadO = (e) => { const d = e.dead || 0; return d ? { alpha: 1 - d * 0.9, sy: 1 - d * 0.35, sx: 1 + d * 0.15, tint: `rgba(120,20,30,${0.5 * d})` } : {}; };
const walkFr = (m, e, t, anim = "walk", fps = 9) => frameOf(m, anim, t + (e.ph || 0), fps);
export function drawEnemyReal(g, e, t, sess) {
  switch (e.ch) {
    case "g": { const sh = S("cult"); realShadow(g, e.x, e.y, 16); drawReal(g, sh, walkFr(sh.meta, e, t), e.x, e.y, 50, { face: e.face || 1, ...deadO(e) }); return true; }
    case "x": { const sh = S("cult"); realShadow(g, e.x, e.y, 10); drawReal(g, sh, walkFr(sh.meta, e, t, "walk", 14), e.x, e.y, 30, { face: e.face || 1, tint: "rgba(70,30,110,.45)", ...deadO(e) }); return true; }
    case "s": { const sh = S("knight"); realShadow(g, e.x, e.y, 18); drawReal(g, sh, walkFr(sh.meta, e, t, "walk", 7), e.x, e.y, 52, { face: e.face || 1, ...deadO(e) }); return true; }
    case "h": { const sh = S("hopper"), m = sh.meta, air = !e.onGround; realShadow(g, e.x, e.y, 14); drawReal(g, sh, air ? frameOf(m, (e.vy || 0) < 0 ? "jump" : "fall") : frameOf(m, "idle"), e.x, e.y, 48, { face: e.face || 1, sy: e.crouch && !air ? 0.9 : 1, ...deadO(e) }); return true; }
    case "t": { const sh = S("witch"), m = sh.meta, c = clamp(e.charge || 0, 0, 1); realShadow(g, e.x, e.y, 16);
      drawReal(g, sh, c > 0.05 ? m.anims.cast.start + Math.min(m.anims.cast.n - 1, Math.floor(c * m.anims.cast.n)) : frameOf(m, "idle"), e.x, e.y, 60, { face: e.face || 1, ...deadO(e) });
      if (c > 0.05 && !e.dead) drawWisp(g, e.x + (e.face || 1) * 18, e.y - 40, 4 + c * 7, t, e.ph || 0, [200, 140, 255], 0.9); return true; }
    case "b": { const d = e.dead || 0; drawWisp(g, e.x, e.y - 14, 9, t, e.ph || 0, [255, 214, 120], 1 - d); return true; }
    case "a": { const d = e.dead || 0, sleep = e.state === "sleep"; drawWisp(g, e.x, e.y - 12, sleep ? 5 : 8, t, e.ph || 0, [150, 200, 255], (sleep ? 0.55 : 1) * (1 - d)); return true; }
    case "f": if (e.vis) drawFlame(g, e.x, e.y + 2, 46 + clamp(-(e.vy || 0) / 40, -6, 14), t, e.ph || 0); return true;
    case "k": drawCrusherReal(g, e, t); return true;
    case "w": drawStormCloud(g, e.x, e.y - 18 + Math.sin(t * 2.4 + (e.ph || 0)) * 3, 70, t, e.ph || 0, clamp(e.charge || 0, 0, 1)); return true;
  }
  return false;
}

// a carved granite block with iron teeth (real stone photo texture)
let stonePat = null, stoneImg = null;
function stone(g) {
  if (!stoneImg && typeof Image !== "undefined") { stoneImg = new Image(); stoneImg.src = "/arcade2d/tex/kiko_stone.jpg"; }
  if (!stonePat && stoneImg && stoneImg.complete && stoneImg.naturalWidth) { stonePat = g.createPattern(stoneImg, "repeat"); if (stonePat && stonePat.setTransform) stonePat.setTransform(new DOMMatrix().scale(0.12)); }
  return stonePat;
}
// boss projectiles: stone, embers and dark magic instead of cartoon balls
export function drawProjReal(g, p, t) {
  switch (p.kind) {
    case "seed": drawWisp(g, p.x, p.y, p.r * 0.9, t, 0.2, [255, 170, 90]); return true;
    case "web": drawWisp(g, p.x, p.y, p.r, t, 0.6, [190, 140, 255]); return true;
    case "lava": drawWisp(g, p.x, p.y, p.r * 1.1, t, 0.4, [255, 120, 40]); drawFlame(g, p.x, p.y + p.r * 0.6, p.r * 2.4, t, 0.5, 0.7); return true;
    case "rock": { g.save(); g.translate(p.x, p.y); g.rotate(p.rot || 0); g.fillStyle = stone(g) || "#6f6a64"; g.beginPath(); const r = p.r; const pts = [[-r, -r * 0.3], [-r * 0.4, -r], [r * 0.7, -r * 0.8], [r, r * 0.2], [r * 0.3, r], [-r * 0.8, r * 0.8]]; pts.forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]))); g.closePath(); g.fill();
      const gr = g.createLinearGradient(0, -r, 0, r); gr.addColorStop(0, "rgba(255,240,220,.25)"); gr.addColorStop(1, "rgba(0,0,0,.55)"); g.fillStyle = gr; g.fill(); g.restore(); return true; }
  }
  return false;
}
export function drawCrusherReal(g, e, t) {
  const s = 56, hot = e.warn > 0;
  g.save(); g.translate(e.x + (hot ? Math.sin(t * 90) * 1.6 : 0), e.y);
  g.fillStyle = stone(g) || "#6f6a64"; g.fillRect(-s / 2, -s, s, s - 6);
  let gr = g.createLinearGradient(0, -s, 0, 0); gr.addColorStop(0, "rgba(255,255,255,.18)"); gr.addColorStop(0.5, "rgba(0,0,0,0)"); gr.addColorStop(1, "rgba(0,0,0,.45)"); g.fillStyle = gr; g.fillRect(-s / 2, -s, s, s - 6);
  g.strokeStyle = "rgba(20,16,12,.7)"; g.lineWidth = 2; g.strokeRect(-s / 2 + 1, -s + 1, s - 2, s - 8);
  for (let i = 0; i < 4; i++) { const x0 = -s / 2 + 3 + i * 13.5; gr = g.createLinearGradient(x0, -6, x0 + 14, 0); gr.addColorStop(0, "#9aa0a8"); gr.addColorStop(1, "#3a3e44"); g.fillStyle = gr; g.beginPath(); g.moveTo(x0, -6); g.lineTo(x0 + 7, 1); g.lineTo(x0 + 14, -6); g.closePath(); g.fill(); }
  for (const rx of [-20, 20]) { gr = g.createRadialGradient(rx - 1, -47, 0, rx, -46, 4); gr.addColorStop(0, "#c9ccd2"); gr.addColorStop(1, "#2a2c30"); g.fillStyle = gr; g.beginPath(); g.arc(rx, -46, 3.4, 0, TAU); g.fill(); }
  if (hot) { g.globalCompositeOperation = "lighter"; gr = g.createLinearGradient(0, -12, 0, 0); gr.addColorStop(0, "rgba(255,90,30,0)"); gr.addColorStop(1, `rgba(255,120,40,${0.5 + 0.3 * Math.sin(t * 40)})`); g.fillStyle = gr; g.fillRect(-s / 2, -12, s, 12); }
  g.restore();
}

// ---------------------------------------------------------------- bosses (same poses the old drawings used)
export function drawBossReal(kind, g, b, t) {
  const fl = b.flash > 0 && Math.floor(t * 22) % 2 ? 0.7 : 0;
  if (kind === "mole") { // Mudge, the Iron Warden: a knight in black plate
    const sh = S("b_mudge"), m = sh.meta, p = b.pose;
    const fr = p === "charge" ? frameOf(m, "run", t, 14) : p === "windup" ? frameOf(m, "attack", t, 6, false) : p === "dizzy" ? frameOf(m, "hurt") : b.walk || p === "walk" ? frameOf(m, "walk", t, 8) : frameOf(m, "walk", 0);
    realShadow(g, b.x, b.y, 44);
    drawReal(g, sh, fr, b.x + (p === "windup" ? Math.sin(t * 70) * 2 : 0), b.y, 92, { face: b.face || 1, flash: fl, rot: p === "dizzy" ? -0.12 * (b.face || 1) : 0, glow: p === "charge" ? { color: "rgba(255,120,60,.8)", r: 80, a: 0.4 } : null });
    if (p === "dizzy") dizzy(g, b.x, b.y - 100, t);
    if (p === "charge" || p === "windup") for (let i = 0; i < 4; i++) dust(g, b.x - (b.face || 1) * (36 + i * 18), b.y - 6 - i * 3, 7 + i * 3, 0.32 - i * 0.06);
  } else if (kind === "spider") { // Weavett, the Shade Witch: floats under the cave roof on a thread of dark magic
    const sh = S("b_weavett"), m = sh.meta, gr = b.pose === "ground", warn = b.pose === "warn";
    const fr = gr ? frameOf(m, "hurt") : warn ? frameOf(m, "cast", t, 6, false) : frameOf(m, "levitate", t, 3);
    drawReal(g, sh, fr, b.x + (warn ? Math.sin(t * 80) * 1.5 : 0), b.y + (gr ? 24 : 34), gr ? 64 : 80, { face: b.look || 1, flash: fl, rot: gr ? 1.2 * (b.look || 1) : 0, glow: { color: warn ? "rgba(255,90,120,.8)" : "rgba(170,120,255,.7)", r: 70, a: 0.45 } });
    if (gr) dizzy(g, b.x, b.y - 30, t);
  } else if (kind === "storm") { // Queen Nimbra rides her own thunderhead
    const sh = S("b_nimbra"), m = sh.meta, p = b.pose, zap = p === "bolts" || p === "rear", stun = p === "stunned" || p === "dizzy";
    drawStormCloud(g, b.x, b.y + 22, 120, t, 0, zap ? 1 : 0);
    const fr = stun ? frameOf(m, "hurt") : zap ? frameOf(m, "cast", t, 6, false) : frameOf(m, "levitate", t, 3);
    drawReal(g, sh, fr, b.x, b.y + 24, 80, { face: b.look || 1, flash: fl, rot: stun ? -0.15 : 0, glow: { color: zap ? "rgba(200,220,255,.9)" : "rgba(140,160,220,.5)", r: 80, a: zap ? 0.6 : 0.3 } });
    if (stun) dizzy(g, b.x, b.y - 66, t);
  } else if (kind === "golem") { // Ignar, the Ember Warlock
    const sh = S("b_ignar"), m = sh.meta, p = b.pose || "idle";
    const fr = p === "kneel" || p === "stunned" ? frameOf(m, p === "kneel" ? "pound" : "hurt") : p === "windup" ? frameOf(m, "attack", t, 5, false) : p === "slam" ? m.anims.attack.start + m.anims.attack.n - 1 : p === "walk" ? frameOf(m, "walk", t, 7) : frameOf(m, "walk", 0);
    realShadow(g, b.x, b.y, 52);
    drawFlame(g, b.x - (b.face || 1) * 10, b.y, 40, t, 0.3, 0.55); drawFlame(g, b.x + (b.face || 1) * 18, b.y, 32, t, 0.7, 0.45);
    drawReal(g, sh, fr, b.x, b.y, p === "kneel" ? 96 : 140, { face: b.face || 1, flash: fl, glow: { color: "rgba(255,120,40,.85)", r: 95, a: p === "windup" || p === "slam" ? 0.7 : 0.4 } });
    if (p === "stunned") dizzy(g, b.x, b.y - 150, t);
  } else return false;
  return true;
}
function dizzy(g, x, y, t) { for (let i = 0; i < 3; i++) { const a = t * 4 + (i * TAU) / 3; drawWisp(g, x + Math.cos(a) * 22, y + Math.sin(a) * 7, 4, t, i, [255, 236, 170], 0.9); } }
function dust(g, x, y, r, a) { const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(170,150,120,${a})`); gr.addColorStop(1, "rgba(170,150,120,0)"); g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); }

// ---------------------------------------------------------------- items and world objects, drawn as metal, wood, cloth and light
let woodImg = null, woodPat = null;
function wood(g) { if (!woodImg && typeof Image !== "undefined") { woodImg = new Image(); woodImg.src = "/arcade2d/tex/kiko_wood.jpg"; } if (!woodPat && woodImg && woodImg.complete && woodImg.naturalWidth) { woodPat = g.createPattern(woodImg, "repeat"); if (woodPat && woodPat.setTransform) woodPat.setTransform(new DOMMatrix().rotate(90).scale(0.25)); } return woodPat; }
export function drawCoinReal(g, x, y, t, ph = 0) { // a spinning gold coin
  const c = Math.cos(t * 5 + ph), w = Math.abs(c) * 9 + 1.6, by = y + Math.sin(t * 3 + ph) * 2;
  g.save(); g.globalCompositeOperation = "lighter"; let gr = g.createRadialGradient(x, by, 0, x, by, 22); gr.addColorStop(0, "rgba(255,200,80,.28)"); gr.addColorStop(1, "rgba(255,200,80,0)"); g.fillStyle = gr; g.fillRect(x - 22, by - 22, 44, 44); g.restore();
  g.save(); g.translate(x, by);
  g.fillStyle = "#6e4a0c"; g.beginPath(); g.ellipse(c > 0 ? 1.2 : -1.2, 0, w + 0.8, 11, 0, 0, TAU); g.fill(); // rim
  gr = g.createLinearGradient(-w, -11, w, 11); gr.addColorStop(0, "#fff3c0"); gr.addColorStop(0.35, "#f2c14a"); gr.addColorStop(0.7, "#b47a12"); gr.addColorStop(1, "#ffe08a");
  g.fillStyle = gr; g.beginPath(); g.ellipse(0, 0, w, 10.5, 0, 0, TAU); g.fill();
  if (w > 5) { g.strokeStyle = "rgba(120,74,8,.6)"; g.lineWidth = 1.2; g.beginPath(); g.ellipse(0, 0, w * 0.7, 7.4, 0, 0, TAU); g.stroke(); g.fillStyle = "rgba(255,250,220,.55)"; g.beginPath(); g.ellipse(-w * 0.3, -4, w * 0.18, 2.4, -0.5, 0, TAU); g.fill(); }
  g.restore();
}
export function drawSeedReal(g, x, y, t, ph = 0) { // a Star Seed: a slowly turning crystal full of light
  const by = y + Math.sin(t * 2.4 + ph) * 4; drawWisp(g, x, by, 15, t, ph, [180, 150, 255], 0.9);
  g.save(); g.translate(x, by); g.rotate(Math.sin(t * 1.4 + ph) * 0.3);
  const pts = [[0, -18], [9, -4], [6, 14], [-6, 14], [-9, -4]];
  for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; const gr = g.createLinearGradient(a[0], a[1], b[0], b[1]); const l = 0.5 + 0.5 * Math.sin(t * 2 + i * 1.3 + ph); gr.addColorStop(0, `rgba(${200 + 55 * l},${190 + 50 * l},255,.95)`); gr.addColorStop(1, "rgba(110,80,220,.9)"); g.fillStyle = gr; g.beginPath(); g.moveTo(0, 0); g.lineTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.closePath(); g.fill(); }
  g.strokeStyle = "rgba(255,255,255,.7)"; g.lineWidth = 1; g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.stroke();
  g.restore();
}
export function drawHeartReal(g, x, y, t, ph = 0) { // a ruby heart-stone
  const by = y + Math.sin(t * 3 + ph) * 3, s = 1 + Math.sin(t * 7 + ph) * 0.06; drawWisp(g, x, by, 11, t, ph, [255, 80, 110], 0.7);
  g.save(); g.translate(x, by); g.scale(s, s); g.beginPath(); g.moveTo(0, 12); g.bezierCurveTo(-16, 0, -12, -14, 0, -6); g.bezierCurveTo(12, -14, 16, 0, 0, 12); g.closePath();
  const gr = g.createRadialGradient(-4, -6, 1, 0, 0, 16); gr.addColorStop(0, "#ffd0d8"); gr.addColorStop(0.35, "#e0213f"); gr.addColorStop(1, "#5a0716"); g.fillStyle = gr; g.fill(); g.restore();
}
export function drawPowerStarReal(g, x, y, t, ph = 0) { // a burst of starlight
  const by = y + Math.sin(t * 3) * 4; drawWisp(g, x, by, 16, t, ph, [255, 240, 190], 1);
  g.save(); g.globalCompositeOperation = "lighter"; g.translate(x, by); g.rotate(t * 0.8);
  for (let i = 0; i < 8; i++) { const a = (i * TAU) / 8, L = i % 2 ? 22 : 34; const gr = g.createLinearGradient(0, 0, Math.cos(a) * L, Math.sin(a) * L); gr.addColorStop(0, "rgba(255,250,220,.9)"); gr.addColorStop(1, "rgba(255,200,120,0)"); g.strokeStyle = gr; g.lineWidth = 2.2; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a) * L, Math.sin(a) * L); g.stroke(); }
  g.restore();
}
export function drawSpringReal(g, x, y, compress = 0) { // a steel coil spring on an iron plate
  const h = 26 - compress * 12, w = 40;
  g.save(); g.translate(x, y);
  let gr = g.createLinearGradient(0, -6, 0, 0); gr.addColorStop(0, "#8a8f98"); gr.addColorStop(1, "#33363c"); g.fillStyle = gr; g.fillRect(-w / 2, -6, w, 6);
  for (let i = 0; i < 5; i++) { const y0 = -6 - ((h - 10) * i) / 5, y1 = -6 - ((h - 10) * (i + 1)) / 5; gr = g.createLinearGradient(-12, 0, 12, 0); gr.addColorStop(0, "#3a3e46"); gr.addColorStop(0.4, "#e6e9ee"); gr.addColorStop(1, "#4a4e56"); g.strokeStyle = gr; g.lineWidth = 3.4; g.lineCap = "round"; g.beginPath(); g.moveTo(-12, y0); g.quadraticCurveTo(0, y0 - 3, 12, (y0 + y1) / 2); g.quadraticCurveTo(0, y1 + 3, -12, y1); g.stroke(); }
  gr = g.createLinearGradient(0, -h - 8, 0, -h + 2); gr.addColorStop(0, "#c9cdd4"); gr.addColorStop(1, "#4a4e56"); g.fillStyle = gr; g.fillRect(-w / 2 - 3, -h - 8, w + 6, 9); g.fillStyle = "rgba(255,255,255,.35)"; g.fillRect(-w / 2 - 2, -h - 7, w + 4, 1.5);
  g.restore();
}
export function drawPlatformReal(g, p, t) { // timber platform with iron bands (moving ones float on a faint glow)
  const { x, y, w } = p, h = 16, hover = p.kind === "m" || p.kind === "M", crack = p.kind === "d";
  g.save(); g.translate(x, y + (p.shake ? Math.sin(t * 80) * 1.6 : 0));
  if (hover) { g.save(); g.globalCompositeOperation = "lighter"; const gr = g.createRadialGradient(w / 2, h + 6, 0, w / 2, h + 6, w * 0.5); gr.addColorStop(0, "rgba(140,220,255,.35)"); gr.addColorStop(1, "rgba(140,220,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h + 40); g.restore(); }
  g.fillStyle = wood(g) || "#7a5230"; g.fillRect(0, 0, w, h);
  let gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "rgba(255,240,210,.22)"); gr.addColorStop(0.3, "rgba(0,0,0,0)"); gr.addColorStop(1, "rgba(0,0,0,.5)"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  if (crack) { g.fillStyle = "rgba(30,16,6,.35)"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(20,10,4,.8)"; g.lineWidth = 1.4; g.beginPath(); g.moveTo(w * 0.3, 1); g.lineTo(w * 0.36, 8); g.lineTo(w * 0.31, 15); g.moveTo(w * 0.7, 1); g.lineTo(w * 0.64, 7); g.stroke(); }
  for (const bx of [6, w - 12]) { gr = g.createLinearGradient(bx, 0, bx + 6, 0); gr.addColorStop(0, "#2a2c30"); gr.addColorStop(0.5, "#6a6e76"); gr.addColorStop(1, "#24262a"); g.fillStyle = gr; g.fillRect(bx, 0, 6, h); g.fillStyle = "#9aa0a8"; g.beginPath(); g.arc(bx + 3, 4, 1.2, 0, TAU); g.arc(bx + 3, h - 4, 1.2, 0, TAU); g.fill(); }
  g.restore();
}
function pole(g, x, y, hgt, wdt) { const gr = g.createLinearGradient(x - wdt / 2, 0, x + wdt / 2, 0); gr.addColorStop(0, "#3a2a1a"); gr.addColorStop(0.45, "#a07a4e"); gr.addColorStop(1, "#2a1c10"); g.fillStyle = gr; g.fillRect(x - wdt / 2, y - hgt, wdt, hgt); }
function banner(g, x, y, w, h, t, c1, c2, wave = 1) { // cloth that ripples in the wind
  const N = 10; g.beginPath(); g.moveTo(x, y);
  for (let i = 1; i <= N; i++) { const u = i / N; g.lineTo(x + u * w, y + Math.sin(t * 5 - u * 4) * 4 * u * wave); }
  for (let i = N; i >= 0; i--) { const u = i / N; g.lineTo(x + u * w - (i === N ? w * 0.18 : 0) * 0, y + h + Math.sin(t * 5 - u * 4 + 0.6) * 4 * u * wave - (i === N ? h * 0 : 0)); }
  g.closePath(); const gr = g.createLinearGradient(x, 0, x + w, 0); for (let i = 0; i <= 6; i++) { const u = i / 6, l = 0.75 + 0.25 * Math.sin(t * 5 - u * 4 + 1.2); gr.addColorStop(u, i % 2 ? c2 : c1); } g.fillStyle = gr; g.fill();
  g.save(); g.clip(); g.fillStyle = "rgba(0,0,0,.25)"; for (let i = 0; i < 5; i++) { const u = (i + 0.5) / 5; g.fillRect(x + u * w - 2 + Math.sin(t * 5 - u * 4) * 2, y - 10, 4, h + 20); } g.restore();
}
export function drawCheckpointReal(g, x, y, on, t) {
  g.save(); realShadow(g, x, y, 16); pole(g, x, y, 82, 5);
  g.fillStyle = on ? "#f2c14a" : "#6a6e76"; g.beginPath(); g.arc(x, y - 84, 4.5, 0, TAU); g.fill();
  const up = on ? 0 : 34; banner(g, x + 2, y - 76 + up, 38, 24, t, on ? "#b0182c" : "#4a4e56", on ? "#7a0f1e" : "#33363c", on ? 1 : 0.3);
  if (on) { g.save(); g.globalCompositeOperation = "lighter"; const gr = g.createRadialGradient(x + 20, y - 64, 0, x + 20, y - 64, 40); gr.addColorStop(0, "rgba(255,190,120,.35)"); gr.addColorStop(1, "rgba(255,190,120,0)"); g.fillStyle = gr; g.fillRect(x - 20, y - 104, 80, 80); g.restore(); }
  g.restore();
}
export function drawGoalReal(g, x, y, t, open = true) {
  const hgt = 190; g.save(); realShadow(g, x, y, 26); pole(g, x, y, hgt, 8);
  const gr = g.createRadialGradient(x - 2, y - hgt - 6, 1, x, y - hgt - 4, 9); gr.addColorStop(0, "#fff3c0"); gr.addColorStop(1, "#8a5a10"); g.fillStyle = gr; g.beginPath(); g.arc(x, y - hgt - 4, 8, 0, TAU); g.fill();
  banner(g, x + 4, y - hgt + 6, 80, 56, t, "#1c3f8a", "#132c63");
  g.fillStyle = "rgba(242,193,74,.95)"; g.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i * Math.PI) / 5, r = i % 2 ? 7 : 16, wv = Math.sin(t * 5 - 0.5 * 4) * 4 * 0.5; const px = x + 44 + Math.cos(a) * r, py = y - hgt + 34 + wv + Math.sin(a) * r; i ? g.lineTo(px, py) : g.moveTo(px, py); } g.closePath(); g.fill();
  if (open) for (let i = 0; i < 4; i++) { const a = t * 1.6 + i * 1.57; drawWisp(g, x + Math.cos(a) * 30, y - hgt * 0.5 + Math.sin(a * 1.3) * 60, 3, t, i, [255, 230, 160], 0.8); }
  g.restore();
}
