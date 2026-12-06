// Real-art sprites for the 2D games. Each sheet is a row of frames rendered from a real 3D model (see arcade2d/games/*/spritemeta.js).
// drawReal() puts a frame with the model's FEET at (x, y), `h` pixels tall, mirrored when face < 0.
const sheets = {};
export function realSheet(dir, key, meta) {
  const id = dir + "/" + key; let s = sheets[id];
  if (!s) { s = sheets[id] = { img: null, ok: false, meta }; if (typeof Image !== "undefined") { const im = new Image(); im.onload = () => { s.ok = true; }; im.src = `/sprites/${dir}/${key}.webp`; s.img = im; } }
  return s;
}
// frame index inside an animation: t in seconds, fps, loop
export function frameOf(meta, anim, t = 0, fps = 10, loop = true) {
  const a = meta.anims[anim] || meta.anims[Object.keys(meta.anims)[0]]; let i = Math.floor(t * fps); i = loop ? ((i % a.n) + a.n) % a.n : Math.min(a.n - 1, Math.max(0, i)); return a.start + i;
}
const tmp = { c: null, g: null };
function flashCanvas(w, h) { if (!tmp.c || tmp.c.width < w || tmp.c.height < h) { tmp.c = document.createElement("canvas"); tmp.c.width = Math.max(w, tmp.c ? tmp.c.width : 0); tmp.c.height = Math.max(h, tmp.c ? tmp.c.height : 0); tmp.g = tmp.c.getContext("2d"); } return tmp; }
// o: { face, alpha, flash (0..1 white), tint ("rgba" colour laid over the figure), rot (radians, about the middle), sx, sy, glow: {color, r, a} }
export function drawReal(g, sheet, frame, x, y, h, o = {}) {
  if (!sheet || !sheet.ok) return false;
  const m = sheet.meta, k = h / m.figH, cw = m.cellW, ch = m.cellH, sx = frame * cw, dw = cw * k, dh = ch * k, foot = m.footY * k;
  g.save(); g.translate(x, y);
  if (o.alpha != null) g.globalAlpha *= o.alpha;
  if (o.rot) { g.translate(0, -h * 0.45); g.rotate(o.rot); g.translate(0, h * 0.45); }
  g.scale((o.face || 1) * (o.sx || 1), o.sy || 1);
  if (o.glow) { const r = o.glow.r || h * 0.7, gr = g.createRadialGradient(0, -h * 0.5, 0, 0, -h * 0.5, r); gr.addColorStop(0, o.glow.color); gr.addColorStop(1, "rgba(0,0,0,0)"); g.globalCompositeOperation = "lighter"; g.globalAlpha *= o.glow.a ?? 0.6; g.fillStyle = gr; g.fillRect(-r, -h * 0.5 - r, r * 2, r * 2); g.globalAlpha /= o.glow.a ?? 0.6; g.globalCompositeOperation = "source-over"; }
  if (o.flash > 0 || o.tint) {
    const T = flashCanvas(Math.ceil(dw) + 2, Math.ceil(dh) + 2), tg = T.g; tg.clearRect(0, 0, T.c.width, T.c.height);
    tg.globalCompositeOperation = "source-over"; tg.drawImage(sheet.img, sx, 0, cw, ch, 0, 0, dw, dh);
    tg.globalCompositeOperation = "source-atop"; tg.fillStyle = o.flash > 0 ? `rgba(255,255,255,${Math.min(1, o.flash)})` : o.tint; tg.fillRect(0, 0, dw, dh);
    g.drawImage(sheet.img, sx, 0, cw, ch, -dw / 2, -foot, dw, dh); g.drawImage(T.c, 0, 0, dw, dh, -dw / 2, -foot, dw, dh);
  } else g.drawImage(sheet.img, sx, 0, cw, ch, -dw / 2, -foot, dw, dh);
  g.restore(); return true;
}
// soft contact shadow under a figure
export function realShadow(g, x, y, w, a = 0.35) { g.save(); const gr = g.createRadialGradient(x, y, 0, x, y, w); gr.addColorStop(0, `rgba(10,8,6,${a})`); gr.addColorStop(1, "rgba(10,8,6,0)"); g.fillStyle = gr; g.scale(1, 0.22); g.beginPath(); g.arc(x, y / 0.22, w, 0, Math.PI * 2); g.fill(); g.restore(); }

// ---------- light, fire and weather: drawn as glowing particles rather than faces ----------
const noise = (i, t) => Math.sin(i * 12.9898 + t * 3.1) * 0.5 + Math.sin(i * 4.1 + t * 7.3) * 0.5;
export function drawFlame(g, x, y, h, t, ph = 0, a = 1) { // a living flame standing on (x, y)
  g.save(); g.globalCompositeOperation = "lighter"; g.globalAlpha *= a;
  for (let i = 0; i < 14; i++) {
    const life = ((t * 1.6 + i / 14 + ph) % 1), yy = y - life * h, xx = x + noise(i, t + ph) * h * 0.12 * (0.4 + life), r = h * 0.32 * (1 - life * 0.75);
    const gr = g.createRadialGradient(xx, yy, 0, xx, yy, r); const hot = 1 - life;
    gr.addColorStop(0, `rgba(255,${Math.round(180 + 60 * hot)},${Math.round(90 * hot)},${0.55 * hot + 0.1})`); gr.addColorStop(0.5, `rgba(255,${Math.round(90 + 60 * hot)},20,${0.28 * hot})`); gr.addColorStop(1, "rgba(120,20,0,0)");
    g.fillStyle = gr; g.beginPath(); g.arc(xx, yy, r, 0, Math.PI * 2); g.fill();
  }
  const core = g.createRadialGradient(x, y - h * 0.18, 0, x, y - h * 0.18, h * 0.22); core.addColorStop(0, "rgba(255,250,220,.9)"); core.addColorStop(1, "rgba(255,200,80,0)"); g.fillStyle = core; g.beginPath(); g.arc(x, y - h * 0.18, h * 0.22, 0, Math.PI * 2); g.fill();
  g.restore();
}
export function drawWisp(g, x, y, r, t, ph = 0, col = [255, 214, 140], a = 1) { // a floating will-o'-the-wisp: bright core, soft halo, a trail of sparks
  g.save(); g.globalCompositeOperation = "lighter"; g.globalAlpha *= a; const [R, G, B] = col;
  const pulse = 1 + Math.sin(t * 6 + ph) * 0.12;
  let gr = g.createRadialGradient(x, y, 0, x, y, r * 2.6 * pulse); gr.addColorStop(0, `rgba(${R},${G},${B},.35)`); gr.addColorStop(1, `rgba(${R},${G},${B},0)`); g.fillStyle = gr; g.beginPath(); g.arc(x, y, r * 2.6 * pulse, 0, Math.PI * 2); g.fill();
  gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, "rgba(255,255,245,1)"); gr.addColorStop(0.35, `rgba(${R},${G},${B},.9)`); gr.addColorStop(1, `rgba(${R},${G},${B},0)`); g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
  for (let i = 0; i < 6; i++) { const k = ((t * 1.3 + i / 6 + ph) % 1), sx = x - Math.cos(t * 2 + i) * r * 1.6 * k, sy = y + Math.sin(t * 3 + i * 2) * r * 0.8 + k * r * 1.2, sr = r * 0.22 * (1 - k); g.fillStyle = `rgba(${R},${G},${B},${0.8 * (1 - k)})`; g.beginPath(); g.arc(sx, sy, sr, 0, Math.PI * 2); g.fill(); }
  g.restore();
}
export function drawStormCloud(g, x, y, w, t, ph = 0, charge = 0) { // a dark, rolling thundercloud centred on (x, y)
  g.save();
  for (let i = 0; i < 16; i++) {
    const a = i / 16, bx = x + (a - 0.5) * w * 1.1 + Math.sin(t * 0.9 + i * 1.7 + ph) * w * 0.04, by = y - Math.sin(a * Math.PI) * w * 0.22 + Math.cos(t * 1.1 + i) * w * 0.03, r = w * (0.16 + 0.1 * Math.sin(a * Math.PI)) * (0.9 + 0.2 * ((i * 7) % 3) / 3);
    const gr = g.createRadialGradient(bx, by - r * 0.3, r * 0.1, bx, by, r); const lit = 0.5 + 0.5 * Math.sin(i * 2.3);
    gr.addColorStop(0, `rgba(${Math.round(120 + 40 * lit)},${Math.round(124 + 40 * lit)},${Math.round(140 + 40 * lit)},.95)`); gr.addColorStop(0.7, "rgba(58,60,74,.9)"); gr.addColorStop(1, "rgba(40,42,54,0)");
    g.fillStyle = gr; g.beginPath(); g.arc(bx, by, r, 0, Math.PI * 2); g.fill();
  }
  if (charge > 0) { g.globalCompositeOperation = "lighter"; const fl = charge * (0.5 + 0.5 * Math.sin(t * 40)); const gr = g.createRadialGradient(x, y, 0, x, y, w * 0.6); gr.addColorStop(0, `rgba(200,220,255,${0.55 * fl})`); gr.addColorStop(1, "rgba(120,150,255,0)"); g.fillStyle = gr; g.beginPath(); g.arc(x, y, w * 0.6, 0, Math.PI * 2); g.fill(); }
  g.restore();
}
