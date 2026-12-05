"use client";
// Starbreak interface kit (Upgrade 182): one look for every menu and the cockpit HUD.
import { useEffect } from "react";

export const DISP = "'Orbitron','Rajdhani','Segoe UI',system-ui,sans-serif";
export const BODY = "'Rajdhani','Segoe UI',system-ui,sans-serif";
export const C = { ink: "#05080f", panel: "rgba(7,13,26,0.86)", cy: "#5fd4ff", cyD: "#2b8fb8", am: "#ffb347", amD: "#c9812a", red: "#ff5a4a", grn: "#6fffa0", txt: "#e6f1ff", dim: "#8ea6c4" };

export const CSS = `
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;800&family=Rajdhani:wght@500;600;700&display=swap');
.sb{font-family:${BODY};color:${C.txt};-webkit-font-smoothing:antialiased}
.sb *{box-sizing:border-box}
.sb .disp{font-family:${DISP};letter-spacing:.14em;text-transform:uppercase}
.sb .sub{font-family:${DISP};font-size:12px;letter-spacing:.24em;text-transform:uppercase;color:${C.cy}}
.sb .dim{color:${C.dim}}
.sb .wm{display:inline-block;white-space:nowrap;padding-right:.2em;font-family:${DISP};font-weight:800;letter-spacing:.2em;text-transform:uppercase;background:linear-gradient(180deg,#fff 0%,#bfeaff 45%,#5fd4ff 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 0 22px rgba(95,212,255,.45))}
.sb .wm.am{background:linear-gradient(180deg,#fff2d6,#ffb347 70%,#c9812a);-webkit-background-clip:text;background-clip:text;filter:drop-shadow(0 0 20px rgba(255,179,71,.4))}
.sb .pn{position:relative;background:${C.panel};border:1px solid rgba(95,212,255,.28);padding:18px 22px;backdrop-filter:blur(6px);clip-path:polygon(0 0,calc(100% - 18px) 0,100% 18px,100% 100%,18px 100%,0 calc(100% - 18px))}
.sb .pn:before{content:"";position:absolute;left:0;top:0;width:44px;height:2px;background:${C.cy};box-shadow:0 0 8px ${C.cy}}
.sb .pn.am{border-color:rgba(255,179,71,.4)}.sb .pn.am:before{background:${C.am};box-shadow:0 0 8px ${C.am}}
.sb .pn.flat{clip-path:none;padding:12px 16px}
.sb .btn{font-family:${DISP};font-size:12px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:${C.txt};background:rgba(10,22,42,.8);border:1px solid rgba(95,212,255,.45);padding:10px 20px;cursor:pointer;clip-path:polygon(10px 0,100% 0,100% calc(100% - 10px),calc(100% - 10px) 100%,0 100%,0 10px);transition:background .15s,color .15s,box-shadow .15s}
.sb .btn:hover:not(:disabled),.sb .btn:focus-visible{background:rgba(95,212,255,.2);outline:none;box-shadow:0 0 14px rgba(95,212,255,.5)}
.sb .btn.pri{background:linear-gradient(180deg,#ffd08a,#ff9a3c);color:#1a1008;border-color:#ffc070}
.sb .btn.pri:hover:not(:disabled){background:linear-gradient(180deg,#ffe0b0,#ffb050);box-shadow:0 0 18px rgba(255,170,70,.6)}
.sb .btn:disabled{opacity:.4;cursor:not-allowed}
.sb .btn.sm{font-size:10.5px;padding:7px 14px}
.sb .mi{display:flex;align-items:baseline;gap:14px;width:100%;text-align:left;background:linear-gradient(90deg,transparent,transparent);border:0;border-left:2px solid transparent;color:${C.txt};padding:11px 22px 11px 18px;font-family:${DISP};font-size:15px;font-weight:700;letter-spacing:.22em;text-transform:uppercase;cursor:pointer;animation:sbmi .5s both;transition:background .15s,border-color .15s,padding .15s}
.sb .mi small{font-family:${BODY};font-size:13px;letter-spacing:.04em;text-transform:none;font-weight:600;color:${C.dim};margin-left:auto}
.sb .mi:hover:not(:disabled),.sb .mi:focus-visible{background:linear-gradient(90deg,rgba(95,212,255,.22),transparent);border-left-color:${C.cy};padding-left:26px;outline:none}
.sb .mi.big{font-size:19px;color:${C.am}}
.sb .mi:disabled{opacity:.38;cursor:not-allowed}
.sb .mi i{width:7px;height:7px;background:${C.cy};transform:rotate(45deg);align-self:center;opacity:.5;flex:none}
.sb .mi:hover i{opacity:1;box-shadow:0 0 8px ${C.cy}}
@keyframes sbmi{from{opacity:0;transform:translateX(-14px)}to{opacity:1;transform:none}}
@keyframes sbin{from{opacity:0}to{opacity:1}}
@keyframes sbpulse{0%,100%{opacity:.55}50%{opacity:1}}
.sb .fade{animation:sbin .4s both}
.sb .scr{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:44px 24px 20px;background:radial-gradient(ellipse at 50% 40%,rgba(5,10,22,.55),rgba(2,4,10,.92));overflow:auto;animation:sbin .35s both}
.sb .frame{width:min(1060px,100%);max-height:100%;display:flex;flex-direction:column}
.sb .row{display:flex;justify-content:space-between;gap:16px;padding:7px 0;border-bottom:1px solid rgba(95,212,255,.12);font-size:16px}
.sb .row b{font-weight:700}
.sb .stat{border:1px solid rgba(95,212,255,.22);padding:8px 12px;background:rgba(5,12,26,.6)}
.sb .stat b{display:block;font-family:${DISP};font-size:18px;color:${C.am};margin-top:2px}
.sb .key{display:inline-block;min-width:26px;padding:2px 8px;border:1px solid rgba(95,212,255,.6);border-bottom-width:3px;border-radius:5px;font-family:${DISP};font-size:11px;font-weight:700;text-align:center;color:${C.cy};background:rgba(8,18,36,.9)}
.sb .chip{display:inline-block;font-family:${DISP};font-size:10px;letter-spacing:.18em;text-transform:uppercase;padding:3px 9px;border:1px solid currentColor}
.sb .tabs{display:flex;gap:4px;border-bottom:1px solid rgba(95,212,255,.25);margin-bottom:16px}
.sb .tab{font-family:${DISP};font-size:12px;letter-spacing:.18em;text-transform:uppercase;background:none;border:0;border-bottom:2px solid transparent;color:${C.dim};padding:10px 18px;cursor:pointer}
.sb .tab.on{color:${C.cy};border-bottom-color:${C.cy}}
.sb .tab:hover{color:${C.txt}}
.sb .opt{display:flex;justify-content:space-between;align-items:center;gap:20px;padding:13px 0;border-bottom:1px solid rgba(95,212,255,.12);font-size:18px;font-weight:600}
.sb .opt small{display:block;font-size:14px;color:${C.dim};font-weight:500}
.sb input[type=range]{-webkit-appearance:none;appearance:none;width:200px;height:4px;background:rgba(95,212,255,.25);outline:none}
.sb input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:16px;height:16px;background:${C.cy};transform:rotate(45deg);cursor:pointer;box-shadow:0 0 10px ${C.cy}}
.sb .tog{width:56px;height:26px;border:1px solid rgba(95,212,255,.5);background:rgba(8,18,36,.9);position:relative;cursor:pointer;padding:0}
.sb .tog:after{content:"";position:absolute;top:3px;left:3px;width:18px;height:18px;background:${C.dim};transition:left .15s,background .15s}
.sb .tog.on{border-color:${C.cy}}.sb .tog.on:after{left:33px;background:${C.cy};box-shadow:0 0 10px ${C.cy}}
.sb .card{display:block;text-align:left;width:100%;background:rgba(7,14,28,.75);border:1px solid rgba(95,212,255,.22);color:${C.txt};padding:12px 14px;cursor:pointer;font-family:${BODY};transition:border-color .15s,background .15s}
.sb .card:hover:not(:disabled){border-color:rgba(95,212,255,.7);background:rgba(95,212,255,.1)}
.sb .card.sel{border-color:${C.am};background:rgba(255,179,71,.1);box-shadow:inset 3px 0 0 ${C.am}}
.sb .card:disabled{opacity:.4;cursor:not-allowed}
.sb .meter{height:8px;background:rgba(255,255,255,.1);position:relative;overflow:hidden}
.sb .meter>i{display:block;height:100%;background:linear-gradient(90deg,${C.cyD},${C.cy})}
.sb .meter.am>i{background:linear-gradient(90deg,${C.amD},${C.am})}
.sb .bar{position:absolute;left:0;right:0;height:9%;background:#000;z-index:1}
.sb .face{width:76px;height:76px;border-radius:50%;flex:none;display:grid;place-items:center;font-family:${DISP};font-size:30px;font-weight:800;color:${C.cy};background:radial-gradient(circle at 35% 30%,#16324a,#071018);border:2px solid ${C.cy};box-shadow:0 0 18px rgba(95,212,255,.45)}
.sb .face.am{color:${C.am};border-color:${C.am};box-shadow:0 0 18px rgba(255,179,71,.4)}
.sb .face.rd{color:${C.red};border-color:${C.red};box-shadow:0 0 18px rgba(255,90,74,.4)}
.sb .scan{position:absolute;inset:0;pointer-events:none;background:repeating-linear-gradient(0deg,rgba(255,255,255,.025) 0 1px,transparent 1px 3px);mix-blend-mode:overlay}
@media (max-width:760px){.sb .g2{grid-template-columns:1fr!important}}
@media (prefers-reduced-motion:reduce){.sb *{animation:none!important;transition:none!important}}
`;

export const fmtT = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`;

export function Bar({ v, max, color = C.cy, w = 220, h = 10, label, right, seg = 0 }) {
  const p = Math.max(0, Math.min(100, (v / (max || 1)) * 100));
  return (<div style={{ width: w }}>
    {(label || right) && <div style={{ display: "flex", justifyContent: "space-between", fontFamily: DISP, fontSize: 10, letterSpacing: ".2em", textTransform: "uppercase", color: C.dim, marginBottom: 3 }}><span>{label}</span><span style={{ color: C.txt }}>{right}</span></div>}
    <div style={{ height: h, background: "rgba(0,0,0,.55)", border: "1px solid rgba(255,255,255,.18)", position: "relative", clipPath: "polygon(0 0,100% 0,calc(100% - 5px) 100%,0 100%)" }}>
      <div style={{ width: `${p}%`, height: "100%", background: color, boxShadow: `0 0 10px ${typeof color === "string" && color[0] === "#" ? color : "rgba(95,212,255,.5)"}`, transition: "width 90ms" }} />
      {seg > 0 && <div style={{ position: "absolute", inset: 0, background: `repeating-linear-gradient(90deg,transparent 0 ${100 / seg - 0.6}%,rgba(0,0,0,.65) ${100 / seg - 0.6}% ${100 / seg}%)` }} />}
    </div></div>);
}
export function Stars({ n, size = 16 }) { return <span style={{ letterSpacing: 2, fontSize: size, color: C.am }}>{[0, 1, 2].map((i) => <span key={i} style={{ opacity: i < n ? 1 : 0.2 }}>★</span>)}</span>; }
export function Ring({ v, s = 74, label }) {
  const r = s / 2 - 6, c = 2 * Math.PI * r, p = Math.max(0, Math.min(1, v));
  return (<svg width={s} height={s} style={{ flex: "none" }}><circle cx={s / 2} cy={s / 2} r={r} fill="none" stroke="rgba(95,212,255,.18)" strokeWidth="4" /><circle cx={s / 2} cy={s / 2} r={r} fill="none" stroke={C.am} strokeWidth="4" strokeLinecap="round" strokeDasharray={`${c * p} ${c}`} transform={`rotate(-90 ${s / 2} ${s / 2})`} style={{ filter: `drop-shadow(0 0 5px ${C.am})` }} /><text x="50%" y="53%" textAnchor="middle" dominantBaseline="middle" fill={C.txt} fontFamily={DISP} fontSize={s / 4.4} fontWeight="700">{label}</text></svg>);
}
export function Keycap({ k }) { return <span>{String(k).split(" / ").map((x, i) => <span key={i}>{i ? <span className="dim"> or </span> : null}{x.split(" ").map((y, j) => <span key={j} className="key" style={{ marginRight: 4 }}>{y}</span>)}</span>)}</span>; }

// A framed full-screen menu page with a title, a divider and a Back button.
export function Screen({ title, sub, onBack, children, wide, right, backLabel = "Back" }) {
  useEffect(() => { if (!onBack) return; const f = (e) => { if (e.code === "Escape") { e.preventDefault(); onBack(); } }; window.addEventListener("keydown", f); return () => window.removeEventListener("keydown", f); }, [onBack]);
  return (<div className="scr"><div className="frame" style={{ width: wide ? "min(1120px,100%)" : "min(680px,100%)" }}><div className="pn" style={{ maxHeight: "100%", display: "flex", flexDirection: "column", padding: "22px 28px" }}>
    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 16, marginBottom: 14 }}>
      <div><div className="wm" style={{ fontSize: "clamp(22px,3vw,32px)" }}>{title}</div>{sub && <div className="sub" style={{ marginTop: 7, color: C.dim }}>{sub}</div>}</div>
      <div style={{ display: "flex", gap: 10, alignItems: "center" }}>{right}{onBack && <button className="btn sm" onClick={onBack}><span className="key" style={{ marginRight: 8 }}>Esc</span>{backLabel}</button>}</div></div>
    <div style={{ height: 1, background: "linear-gradient(90deg,rgba(95,212,255,.7),transparent)", marginBottom: 16 }} />
    <div style={{ overflow: "auto", minHeight: 0, flex: 1, paddingRight: 4 }}>{children}</div></div></div></div>);
}

// Cinematic comm-link scene: letterbox bars, a speaker portrait ring and one line at a time. Enter or click moves on.
export function Dialogue({ lines, i, onNext, onSkip, nextLabel, title, sub, extra }) {
  useEffect(() => { const f = (e) => { if (e.code === "Enter" || e.code === "Space") { e.preventDefault(); onNext(); } else if (e.code === "Escape" && onSkip) onSkip(); }; window.addEventListener("keydown", f); return () => window.removeEventListener("keydown", f); }, [onNext, onSkip]);
  const [who, text] = lines[Math.min(i, lines.length - 1)], cls = /dominion|warlord|knight/i.test(who) ? "rd" : /command|fleet|ark|medic/i.test(who) ? "" : "am";
  return (<div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 50% 30%,rgba(4,10,22,.55),rgba(1,3,8,.94))", zIndex: 7, animation: "sbin .3s" }} onClick={onNext}>
    <div className="bar" style={{ top: 0 }} /><div className="bar" style={{ bottom: 0 }} /><div className="scan" />
    <div style={{ position: "absolute", top: "14%", left: 0, right: 0, textAlign: "center", padding: "0 24px" }}><div className="wm" style={{ fontSize: "clamp(22px,3.6vw,44px)" }}>{title}</div>{sub && <div className="sub" style={{ marginTop: 9 }}>{sub}</div>}</div>
    {extra && <div style={{ position: "absolute", top: "34%", left: "50%", transform: "translateX(-50%)", width: "min(540px,90%)" }} onClick={(e) => e.stopPropagation()}>{extra}</div>}
    <div style={{ position: "absolute", left: "50%", bottom: "11%", transform: "translateX(-50%)", width: "min(860px,92%)" }} onClick={(e) => e.stopPropagation()}>
      <div className="pn" style={{ padding: "20px 26px" }}><div style={{ display: "flex", gap: 20, alignItems: "center" }}><div className={"face " + cls}>{who ? who[0] : "✦"}</div>
        <div style={{ flex: 1 }}><div className="sub" style={{ color: cls === "rd" ? C.red : cls === "am" ? C.am : C.cy, marginBottom: 6 }}>{who}</div><div style={{ fontSize: "clamp(17px,1.7vw,22px)", lineHeight: 1.45, fontWeight: 500 }}>{text}</div></div></div>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: 14 }}><span className="dim" style={{ fontSize: 14 }}>{i + 1} / {lines.length} &nbsp; <span className="key">Enter</span> continue</span>
          <span style={{ display: "flex", gap: 10 }}>{onSkip && <button className="btn sm" onClick={onSkip}>Skip</button>}<button className="btn pri" onClick={onNext} autoFocus>{nextLabel}</button></span></div></div></div></div>);
}

// Tiny UI sound: a soft tick on hover and a click on press. Uses its own audio context so it works before the game starts.
let _ac = null;
export function blip(vol = 0.7, kind = "c") {
  try { _ac = _ac || new (window.AudioContext || window.webkitAudioContext)(); if (_ac.state === "suspended") _ac.resume(); const t = _ac.currentTime, o = _ac.createOscillator(), g = _ac.createGain(); o.type = "triangle"; o.frequency.setValueAtTime(kind === "h" ? 1250 : 820, t); o.frequency.exponentialRampToValueAtTime(kind === "h" ? 1500 : 520, t + 0.07); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime((kind === "h" ? 0.012 : 0.03) * vol, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.1); o.connect(g); g.connect(_ac.destination); o.start(t); o.stop(t + 0.12); } catch {}
}
