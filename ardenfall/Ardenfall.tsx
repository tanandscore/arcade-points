// @ts-nocheck
"use client";
// @ts-nocheck
import { useEffect, useRef, useState, useCallback } from "react";
import { useStage, stageBoxStyle } from "@/games/FullscreenStage";
import { Game } from "./game";
import { SLOTS, newSave, readSlot, writeSlot, deleteSlot, exportJSON, importJSON, fmtPlay, progressPct } from "./campaign";

// ARDENFALL: CHIME OF THE LOST VALE. The shell: title, save slots, loading, pause menu. The game itself is in ./game.ts.
const GD = "#d9b45a", IV = "#f6efdc", GR = "#5fb06a", NV = "#0d1620", DIM = "rgba(246,239,220,.62)";
const SK = "ardenfall_settings_v1";
const loadSet = () => { try { return { quality: "med", sens: 1, vol: 0.7, music: 0.5, ...JSON.parse(localStorage.getItem(SK) || "{}") }; } catch { return { quality: "med", sens: 1, vol: 0.7, music: 0.5 }; } };
const DISP = "'Cinzel','Trajan Pro',Georgia,serif", BODY = "'Cormorant Garamond',Georgia,serif";
const CSS = `
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;700;900&family=Cormorant+Garamond:ital,wght@0,500;0,700;1,500&display=swap');
.ar{font-family:${BODY};font-size:17px;color:${IV};user-select:none;-webkit-font-smoothing:antialiased}.ar *{box-sizing:border-box}.ar .d{font-family:${DISP}}
.ar .scr{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:radial-gradient(120% 90% at 50% 20%,rgba(20,44,60,.55),rgba(5,10,16,.94))}
.ar .pn{background:linear-gradient(170deg,rgba(18,34,44,.96),rgba(8,14,20,.97));border:1px solid rgba(217,180,90,.55);box-shadow:0 24px 70px rgba(0,0,0,.6),inset 0 0 0 3px rgba(217,180,90,.06);padding:26px 30px;max-width:min(560px,92%);max-height:92%;overflow:auto}
.ar h1{font-family:${DISP};font-size:clamp(30px,5.4vw,60px);font-weight:900;letter-spacing:.08em;margin:0;color:${GD};text-shadow:0 3px 24px rgba(0,0,0,.7)}
.ar .sub{font-style:italic;color:${DIM};font-size:19px;margin:4px 0 22px}
.ar .btn{display:block;width:100%;text-align:left;margin:7px 0;padding:11px 18px;background:rgba(217,180,90,.07);border:1px solid rgba(217,180,90,.35);color:${IV};font:700 16px ${DISP};letter-spacing:.06em;cursor:pointer}
.ar .btn:hover,.ar .btn:focus{background:rgba(217,180,90,.2);border-color:${GD};outline:0}.ar .btn small{display:block;font:500 14px ${BODY};color:${DIM};letter-spacing:0;margin-top:2px}
.ar .row{display:flex;gap:12px;align-items:center;margin:11px 0}.ar .row label{flex:1}.ar select,.ar input[type=range]{background:#0a1218;color:${IV};border:1px solid rgba(217,180,90,.4);padding:4px 8px}
.ar .bar{height:10px;background:rgba(255,255,255,.1);margin:14px 0 6px}.ar .bar i{display:block;height:100%;background:linear-gradient(90deg,${GR},${GD});transition:width .2s}
.ar .keys{display:grid;grid-template-columns:auto 1fr;gap:4px 18px;font-size:16px}.ar .keys b{color:${GD};font-family:${DISP};font-size:13px;letter-spacing:.05em}
`;
const KEYS = [["W A S D", "Move"], ["Mouse", "Look (click to capture)"], ["LMB / J", "Sword (3-hit combo)"], ["RMB / K", "Shield. Block just before a hit to parry"], ["Space", "Roll"], ["Q / Z / Tab", "Lock on"], ["F", "Shoot the bow"], ["E", "Talk, open, enter"], ["C then 1-4", "Play a Chime song"], ["H / P", "Potion / save"], ["Esc", "Pause"]];

export default function Ardenfall({ onFinish, accentColor = GD }) {
  const stage = useStage(), mount = useRef(null), gameRef = useRef(null), fileRef = useRef(null);
  const [screen, setScreen] = useState("loading"), [prog, setProg] = useState([0, "Starting"]), [set, setSet] = useState(loadSet), [slots, setSlots] = useState([null, null, null]), [slot, setSlot] = useState(0), [err, setErr] = useState(""), [msg, setMsg] = useState("");
  const screenRef = useRef(screen); screenRef.current = screen; const setRef = useRef(set); setRef.current = set; const slotRef = useRef(0);
  const refreshSlots = useCallback(() => setSlots([0, 1, 2].map(readSlot)), []);
  useEffect(() => {
    refreshSlots(); let dead = false; const el = mount.current; if (!el) return;
    const g = new Game(el, { save: newSave(), slot: 0, quality: setRef.current.quality, onSave: (s, i) => { writeSlot(i, s); }, onEvent: (e) => { if (e === "victory") setTimeout(() => { if (!dead) { document.exitPointerLock && document.exitPointerLock(); setScreen("victory"); } }, 2500); } });
    gameRef.current = g; g.sens = setRef.current.sens; g.init((p, t) => !dead && setProg([p, t])).then(() => { if (dead) return; g.audio.setVol(setRef.current.vol, setRef.current.music); setScreen("title"); }).catch((e) => { console.error(e); !dead && setErr(String(e && e.message || e)); });
    const onLock = () => { if (document.pointerLockElement == null && screenRef.current === "play") { g.paused = true; setScreen("pause"); } };
    document.addEventListener("pointerlockchange", onLock);
    const onKey = (e) => { if (e.code === "Escape") { if (screenRef.current === "play" && !g.songUI && !g.dialogue) { g.paused = true; setScreen("pause"); document.exitPointerLock && document.exitPointerLock(); } else if (screenRef.current === "pause") resume(); } };
    window.addEventListener("keydown", onKey);
    return () => { dead = true; document.removeEventListener("pointerlockchange", onLock); window.removeEventListener("keydown", onKey); try { g.doSave && g.mode === "play" && g.doSave(false); } catch {} g.dispose(); gameRef.current = null; };
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  const start = (i, fresh) => { const g = gameRef.current; if (!g) return; slotRef.current = i; const sv = fresh ? newSave() : readSlot(i) || newSave(); if (fresh) writeSlot(i, sv); g.slot = i; g.save = sv; g.reset && g.reset(); g.applySave(); g.sens = set.sens; g.begin(); g.paused = false; setScreen("play"); refreshSlots(); };
  const resume = () => { const g = gameRef.current; if (!g) return; g.paused = false; setScreen("play"); g.renderer.domElement.focus(); };
  const upd = (k, v) => { const n = { ...set, [k]: v }; setSet(n); try { localStorage.setItem(SK, JSON.stringify(n)); } catch {} const g = gameRef.current; if (g) { g.sens = n.sens; g.audio.setVol(n.vol, n.music); } };
  const quit = () => { const g = gameRef.current; if (g) { g.doSave(false); } onFinish && onFinish(g ? progressPct(g.save) * 100 : 0); };
  const doExport = (i) => { const s = readSlot(i); if (!s) return; const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([exportJSON(s)], { type: "application/json" })); a.download = `ardenfall-slot${i + 1}.json`; a.click(); };
  const doImport = (e) => { const f = e.target.files && e.target.files[0]; if (!f) return; f.text().then((t) => { const o = importJSON(t); if (!o) setMsg("That file is not an Ardenfall save."); else { writeSlot(slot, o); refreshSlots(); setMsg("Save imported."); } }); e.target.value = ""; };
  return (
    <div className="ar" style={stageBoxStyle(stage.isFull, { background: NV, overflow: "hidden", borderRadius: stage.isFull ? 0 : 12, position: stage.isFull ? "fixed" : "relative" })}>
      <style>{CSS}</style><div ref={mount} style={{ position: "absolute", inset: 0 }} />
      {screen === "play" && <><button className="btn" style={{ position: "absolute", top: 10, right: 10, width: "auto", margin: 0, padding: "6px 14px", zIndex: 6, fontSize: 14 }} onClick={() => { const g = gameRef.current; if (g) g.paused = true; setScreen("pause"); try { document.exitPointerLock && document.exitPointerLock(); } catch {} }}>Menu (Esc)</button><div style={{ position: "absolute", bottom: 8, left: 0, right: 0, textAlign: "center", color: "rgba(255,255,255,.55)", fontSize: 12, pointerEvents: "none", zIndex: 5 }}>Click the game to look around with the mouse. Press Esc to get your mouse back.</div></>}
      {screen === "loading" && <div className="scr"><div className="pn" style={{ width: 460, textAlign: "center" }}>{err ? <><h1 style={{ fontSize: 28 }}>Something went wrong</h1><p style={{ color: DIM }}>{err}</p><button className="btn" onClick={() => location.reload()}>Reload</button></> : <><h1 style={{ fontSize: 34 }}>ARDENFALL</h1><div className="bar"><i style={{ width: `${prog[0] * 100}%` }} /></div><div style={{ color: DIM }}>{prog[1]}</div></>}</div></div>}
      {screen === "title" && <div className="scr"><div style={{ textAlign: "center", width: "min(520px,92%)" }}><div className="d" style={{ letterSpacing: ".4em", color: DIM, fontSize: 13 }}>CHAPTER ONE</div><h1>ARDENFALL</h1><div className="sub">Chime of the Lost Vale</div><div className="pn" style={{ textAlign: "left" }}>
        {slots.some(Boolean) && <button className="btn" onClick={() => { const i = slots.map((s, k) => [s ? s.stamp : 0, k]).sort((a, b) => b[0] - a[0])[0][1]; start(i, false); }}>Continue<small>Pick up where you left off</small></button>}
        <button className="btn" onClick={() => setScreen("slots")}>{slots.some(Boolean) ? "Save slots" : "New game"}<small>Three slots. Progress saves at every milestone.</small></button>
        <button className="btn" onClick={() => setScreen("controls")}>Controls</button><button className="btn" onClick={() => setScreen("settings")}>Settings</button><button className="btn" onClick={quit}>Leave</button></div></div></div>}
      {screen === "slots" && <div className="scr"><div className="pn" style={{ width: 560 }}><h1 style={{ fontSize: 28 }}>Save slots</h1><div className="sub" style={{ margin: "2px 0 12px" }}>{msg}</div>
        {slots.map((s, i) => <div key={i} style={{ border: "1px solid rgba(217,180,90,.3)", padding: 10, margin: "8px 0" }}><div className="d" style={{ color: GD, fontSize: 14 }}>SLOT {i + 1}</div>
          {s ? <div style={{ color: DIM, margin: "2px 0 6px" }}>{["Meeting the Elder", "The cabin chest", "Back to the Elder", "Hunting Chime shards", "Returning the shards", "The Gate Song", "Hollow Root Temple", "Chapter One complete"][s.q]} · {fmtPlay(s.t)} · {Math.round(progressPct(s) * 100)}%</div> : <div style={{ color: DIM, margin: "2px 0 6px" }}>Empty</div>}
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>{s && <button className="btn" style={{ width: "auto", margin: 0, padding: "6px 14px" }} onClick={() => start(i, false)}>Play</button>}<button className="btn" style={{ width: "auto", margin: 0, padding: "6px 14px" }} onClick={() => { if (s && !confirm("Start a new game in this slot? The old save will be erased.")) return; start(i, true); }}>New game</button>{s && <button className="btn" style={{ width: "auto", margin: 0, padding: "6px 14px" }} onClick={() => doExport(i)}>Export</button>}{s && <button className="btn" style={{ width: "auto", margin: 0, padding: "6px 14px" }} onClick={() => { if (confirm("Delete this save?")) { deleteSlot(i); refreshSlots(); } }}>Delete</button>}<button className="btn" style={{ width: "auto", margin: 0, padding: "6px 14px" }} onClick={() => { setSlot(i); fileRef.current && fileRef.current.click(); }}>Import</button></div></div>)}
        <input ref={fileRef} type="file" accept="application/json" style={{ display: "none" }} onChange={doImport} /><button className="btn" onClick={() => { setMsg(""); setScreen("title"); }}>Back</button></div></div>}
      {screen === "controls" && <div className="scr"><div className="pn"><h1 style={{ fontSize: 28 }}>Controls</h1><div className="keys" style={{ margin: "14px 0" }}>{KEYS.map(([k, v]) => <><b key={k}>{k}</b><span>{v}</span></>)}</div><button className="btn" onClick={() => setScreen(gameRef.current && gameRef.current.mode === "play" ? "pause" : "title")}>Back</button></div></div>}
      {screen === "settings" && <div className="scr"><div className="pn" style={{ width: 460 }}><h1 style={{ fontSize: 28 }}>Settings</h1>
        <div className="row"><label>Graphics (applies next launch)</label><select value={set.quality} onChange={(e) => upd("quality", e.target.value)}><option value="low">Low</option><option value="med">Medium</option><option value="high">High</option></select></div>
        <div className="row"><label>Mouse sensitivity</label><input type="range" min="0.4" max="2.2" step="0.1" value={set.sens} onChange={(e) => upd("sens", +e.target.value)} /></div>
        <div className="row"><label>Sound</label><input type="range" min="0" max="1" step="0.05" value={set.vol} onChange={(e) => upd("vol", +e.target.value)} /></div>
        <div className="row"><label>Music</label><input type="range" min="0" max="1" step="0.05" value={set.music} onChange={(e) => upd("music", +e.target.value)} /></div>
        <button className="btn" onClick={() => setScreen(gameRef.current && gameRef.current.mode === "play" ? "pause" : "title")}>Back</button></div></div>}
      {screen === "pause" && <div className="scr"><div className="pn" style={{ width: 400 }}><h1 style={{ fontSize: 30 }}>Paused</h1><button className="btn" onClick={resume}>Resume</button><button className="btn" onClick={() => { gameRef.current.doSave(); }}>Save now</button><button className="btn" onClick={() => setScreen("controls")}>Controls</button><button className="btn" onClick={() => setScreen("settings")}>Settings</button><button className="btn" onClick={() => { const g = gameRef.current; g.doSave(false); g.mode = "menu"; g.paused = false; refreshSlots(); setScreen("title"); }}>Title screen</button><button className="btn" onClick={quit}>Back to the store</button></div></div>}
      {screen === "victory" && <div className="scr"><div className="pn" style={{ width: 520, textAlign: "center" }}><div className="d" style={{ color: DIM, letterSpacing: ".3em", fontSize: 13 }}>CHAPTER ONE COMPLETE</div><h1 style={{ fontSize: 40 }}>The Chime Sings Again</h1><p style={{ fontSize: 19, margin: "16px 0" }}>The Emberjaw is quiet and the valley sleeps easy. Ardenfall still has stones to turn and Heart Charms to find. More chapters are on the way.</p><button className="btn" onClick={() => { const g = gameRef.current; g.mode = "play"; g.paused = false; setScreen("play"); try { g.renderer.domElement.requestPointerLock(); } catch {} }}>Keep exploring</button><button className="btn" onClick={quit}>Leave the game</button></div></div>}
    </div>
  );
}
