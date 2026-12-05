// Every picture in the game is drawn here in code (no image files). Asphalt with lane paint, building faces, containers, signs.
import * as THREE from "three";
import { rng, noise2 } from "./util";

const mk = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; };
const tex = (c, rx = 1, ry = 1, aniso = 8, srgb = true) => { const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
function grain(g, w, h, amt, R) { const im = g.getImageData(0, 0, w, h), d = im.data; for (let i = 0; i < d.length; i += 4) { const n = (R() - 0.5) * amt; d[i] += n; d[i + 1] += n; d[i + 2] += n; } g.putImageData(im, 0, 0); }

// road cross-section, 256 across x 256 along (16 metres). kind decides the paint.
export function roadTexture(kind, hw, lanes, div, aniso) {
  const W = 256, H = 256, c = mk(W, H), g = c.getContext("2d"), R = rng(hw * 7 + lanes);
  const base = kind === "alley" ? 70 : 54; g.fillStyle = `rgb(${base},${base + 1},${base + 3})`; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${R() < 0.5 ? 20 : 120},${R() < 0.5 ? 20 : 120},${R() < 0.5 ? 20 : 120},${0.05 + R() * 0.07})`; g.fillRect(R() * W, R() * H, 1 + R() * 3, 1 + R() * 3); }
  // darker wheel tracks
  if (lanes >= 2) { g.fillStyle = "rgba(0,0,0,.10)"; const lw = (hw * 2) / lanes; for (let l = 0; l < lanes; l++) { const cx = ((l + 0.5) * lw / (hw * 2)) * W; for (const o of [-0.7, 0.7]) g.fillRect(cx + (o / (hw * 2)) * W - 6, 0, 12, H); } }
  const X = (m) => ((m + hw) / (hw * 2)) * W, lw = Math.max(1.5, 0.16 / (hw * 2) * W);
  const line = (m, col, dashed) => { g.fillStyle = col; if (!dashed) g.fillRect(X(m) - lw / 2, 0, lw, H); else for (let y = 0; y < H; y += 128) g.fillRect(X(m) - lw / 2, y, lw, 48); };
  if (kind !== "alley") { line(-hw + 0.8, "#d8d8d0"); line(hw - 0.8, "#d8d8d0"); }
  if (lanes >= 2 && kind !== "ramp" && kind !== "alley" && kind !== "tunnel") {
    if (div) { line(-0.9, "#e0b020"); line(0.9, "#e0b020"); } else { line(-0.18, "#e0b020"); line(0.18, "#e0b020"); }
    const per = lanes / 2, lane = (hw - (div ? 1 : 0)) / per; for (let k = 1; k < per; k++) { for (const sgn of [-1, 1]) line(sgn * ((div ? 1 : 0) + k * lane), "#d8d8d0", true); }
  }
  if (kind === "tunnel") { line(0, "#e0b020"); line(-hw + 0.8, "#d8d8d0"); line(hw - 0.8, "#d8d8d0"); }
  grain(g, W, H, 10, R);
  const t = tex(c, 1, 1, aniso); return t;
}
export function roughTexture() { const c = mk(128, 128), g = c.getContext("2d"); const im = g.createImageData(128, 128); for (let y = 0; y < 128; y++) for (let x = 0; x < 128; x++) { const n = noise2(x / 12, y / 12, 3) * 0.6 + noise2(x / 4, y / 4, 9) * 0.4, v = 150 + n * 105; const i = (y * 128 + x) * 4; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); const t = tex(c, 6, 6, 4, false); return t; }

// building faces. size in metres that one texture tile covers is returned alongside.
export function buildingTexture(style, aniso) {
  const S = 256, c = mk(S, S), g = c.getContext("2d"), R = rng(style.length * 31 + 5);
  if (style === "glass") {
    const gr = g.createLinearGradient(0, 0, 0, S); gr.addColorStop(0, "#9fb4c8"); gr.addColorStop(1, "#5d7389"); g.fillStyle = gr; g.fillRect(0, 0, S, S);
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { const warm = R() < 0.22, dark = R() < 0.2; g.fillStyle = warm ? "#e8c58a" : dark ? "#30414f" : `rgb(${90 + R() * 40},${120 + R() * 40},${150 + R() * 40})`; g.fillRect(x * 64 + 3, y * 64 + 4, 58, 54); g.fillStyle = "rgba(255,255,255,.18)"; g.fillRect(x * 64 + 3, y * 64 + 4, 58, 10); }
    g.strokeStyle = "#2c3a46"; g.lineWidth = 3; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, S); g.moveTo(0, i * 64); g.lineTo(S, i * 64); g.stroke(); }
  } else if (style === "concrete") {
    g.fillStyle = "#a39f96"; g.fillRect(0, 0, S, S); grain(g, S, S, 22, R);
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.fillStyle = R() < 0.18 ? "#d9b57a" : "#3a4652"; g.fillRect(x * 64 + 10, y * 64 + 14, 44, 30); g.fillStyle = "rgba(255,255,255,.12)"; g.fillRect(x * 64 + 10, y * 64 + 14, 44, 6); }
    g.fillStyle = "rgba(0,0,0,.12)"; for (let y = 0; y < 4; y++) g.fillRect(0, y * 64 + 56, S, 8);
  } else if (style === "brick") {
    g.fillStyle = "#8a4a38"; g.fillRect(0, 0, S, S); for (let y = 0; y < 32; y++) for (let x = 0; x < 16; x++) { g.fillStyle = `rgb(${120 + R() * 40},${60 + R() * 25},${44 + R() * 18})`; g.fillRect(x * 16 + (y % 2 ? 8 : 0) - 8, y * 8, 15, 7); }
    for (let y = 0; y < 2; y++) for (let x = 0; x < 4; x++) { g.fillStyle = "#2c3236"; g.fillRect(x * 64 + 14, y * 128 + 30, 36, 60); g.fillStyle = "rgba(255,255,255,.1)"; g.fillRect(x * 64 + 14, y * 128 + 30, 36, 8); }
  } else { // metal / corrugated
    g.fillStyle = "#8d9498"; g.fillRect(0, 0, S, S); for (let x = 0; x < S; x += 8) { g.fillStyle = x % 16 ? "rgba(255,255,255,.12)" : "rgba(0,0,0,.14)"; g.fillRect(x, 0, 4, S); } grain(g, S, S, 14, R);
    g.fillStyle = "#c9a24a"; g.fillRect(0, 100, S, 10); g.fillStyle = "#2b3238"; for (let x = 0; x < 4; x++) g.fillRect(x * 64 + 14, 24, 36, 26);
  }
  return tex(c, 1, 1, aniso);
}
export function containerTexture(col) { const c = mk(128, 64), g = c.getContext("2d"); g.fillStyle = col; g.fillRect(0, 0, 128, 64); for (let x = 0; x < 128; x += 8) { g.fillStyle = "rgba(0,0,0,.2)"; g.fillRect(x, 4, 3, 56); g.fillStyle = "rgba(255,255,255,.1)"; g.fillRect(x + 3, 4, 2, 56); } g.fillStyle = "rgba(0,0,0,.35)"; g.fillRect(0, 0, 128, 4); g.fillRect(0, 60, 128, 4); return tex(c, 1, 1, 4); }
export function signTexture(lines, bg = "#0f6b3a", fg = "#f4f4ea") {
  const c = mk(512, 128), g = c.getContext("2d"); g.fillStyle = bg; g.fillRect(0, 0, 512, 128); g.strokeStyle = fg; g.lineWidth = 5; g.strokeRect(6, 6, 500, 116);
  g.fillStyle = fg; g.font = "bold 44px sans-serif"; g.textAlign = "center"; lines.forEach((l, i) => g.fillText(l, 256, 56 + i * 44 - (lines.length - 1) * 18)); return tex(c, 1, 1, 4);
}
export function chevronTexture() {
  const c = mk(256, 128), g = c.getContext("2d"); g.fillStyle = "rgba(255,170,20,.18)"; g.fillRect(0, 0, 256, 128); g.strokeStyle = "rgba(255,190,40,.95)"; g.lineWidth = 16; g.lineCap = "round"; g.lineJoin = "round";
  for (let i = 0; i < 4; i++) { const x = 20 + i * 64; g.beginPath(); g.moveTo(x, 18); g.lineTo(x + 34, 64); g.lineTo(x, 110); g.stroke(); }
  g.strokeStyle = "rgba(255,230,160,1)"; g.lineWidth = 4; g.strokeRect(2, 2, 252, 124); const t = tex(c, 1, 1, 4); return t;
}
export function glowTexture(r = 255, g2 = 220, b = 160) { const c = mk(64, 64), g = c.getContext("2d"), gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, `rgba(${r},${g2},${b},1)`); gr.addColorStop(0.35, `rgba(${r},${g2},${b},.35)`); gr.addColorStop(1, `rgba(${r},${g2},${b},0)`); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
export function skidTexture() { const c = mk(32, 32), g = c.getContext("2d"); g.fillStyle = "rgba(0,0,0,.0)"; g.clearRect(0, 0, 32, 32); const gr = g.createLinearGradient(0, 0, 32, 0); gr.addColorStop(0, "rgba(10,10,10,0)"); gr.addColorStop(0.3, "rgba(10,10,10,.75)"); gr.addColorStop(0.7, "rgba(10,10,10,.75)"); gr.addColorStop(1, "rgba(10,10,10,0)"); g.fillStyle = gr; g.fillRect(0, 0, 32, 32); const t = new THREE.CanvasTexture(c); return t; }
