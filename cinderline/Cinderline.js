"use client";
import { useEffect, useRef, useState, useCallback } from "react";
import { useStage, stageBoxStyle } from "@/games/FullscreenStage";
import { THREE, createRig, clearScene } from "@/threeplay/core";
import { loadReal, realFigure } from "@/threeplay/realChars";
import { buildPlaza } from "@/skyguard/city";
import { CIN_ART, CIN_TEX, loadCinderCity } from "./cityart";
import { MOODS } from "@/skyguard/fly";
import { createCombat, WAVES } from "./combat";

// Cinderline: a Legend Pass third-person squad shooter. Hold the plaza against the Ash Cult through five waves, ending with the Ash Warden.
const KEY = "ts-cinderline-v1";
const FONT = "'Rajdhani', 'Segoe UI', system-ui, sans-serif", DISP = "'Oswald', 'Arial Narrow', Impact, sans-serif";
const CSS = `@import url('https://fonts.googleapis.com/css2?family=Oswald:wght@500;600;700&family=Rajdhani:wght@500;600;700&display=swap');
.cl button{font-family:${FONT};transition:background .15s, box-shadow .15s, transform .1s}
.cl button:hover:not(:disabled){box-shadow:0 0 18px rgba(255,138,58,.55);transform:translateY(-1px)}`;
const EMBER = "#ff8a3a", ICE = "#7fe8ff", INK = "rgba(8,9,14,0.86)";
const load = () => { try { return { best: 0, wave: 0, clears: 0, ...(JSON.parse(localStorage.getItem(KEY) || "{}")) }; } catch { return { best: 0, wave: 0, clears: 0 }; } };

function buildMenuScene(rig) {
  clearScene(rig); const s = rig.scene, m = MOODS.night; if (rig.cine.bloom) rig.cine.bloom.strength = 0.85;
  rig.setSky(m.sky); s.fog = new THREE.FogExp2(m.fog, m.fd * 1.6); s.add(new THREE.HemisphereLight(m.hemi[0], m.hemi[1], m.hemi[2] * 1.15));
  const sun = new THREE.DirectionalLight(m.sun[0], m.sun[1] * 1.1); sun.position.set(...m.sun[2]); s.add(sun);
  buildPlaza(rig, { R: 26, night: true, art: CIN_ART, tex: CIN_TEX, carKey: "ci_car", crateUrl: "/cinderline/props/vending.glb", crateSize: 1.9, props: [["crate", -9, 6, 0.4], ["car", 3, 13, 0.3], ["car", -13, -8, 1.8]] });
  const F = realFigure("ci_hero", 1.82), hero = F ? F.g : new THREE.Group(); s.add(hero); hero.position.set(1.6, 0, 0); hero.rotation.y = -2.5;
  if (F) { F.arms[0].rotation.x = -0.25; F.arms[1].rotation.x = -0.15; }
  const foes = []; for (let i = 0; i < 4; i++) { const f = realFigure("ci_raider", 1.85); if (!f) continue; const a = 0.8 + i * 0.5, g = f.g; g.position.set(Math.cos(a) * 12, 0, Math.sin(a) * 12 - 6); g.rotation.y = Math.atan2(-g.position.x, -g.position.z); f.arms[0].rotation.x = -1.2; f.arms[1].rotation.x = -1.0; s.add(g); foes.push(g); }
  return { update(dt, t) { const a = 0.9 + Math.sin(t * 0.12) * 0.35; rig.camera.position.set(Math.cos(a) * 6.2, 1.5 + Math.sin(t * 0.3) * 0.08, Math.sin(a) * 6.2); rig.camera.lookAt(0, 1.5, 0); if (F) F.body.position.y = Math.sin(t * 1.6) * 0.01; } };
}

function Hud({ h }) {
  if (!h) return null; const base = { position: "absolute", inset: 0, pointerEvents: "none", fontFamily: FONT, color: "#f1ece0" };
  const bar = (v, max, c, w) => (<div style={{ width: w, height: 10, background: "rgba(0,0,0,.55)", border: "1px solid rgba(255,255,255,.25)" }}><div style={{ width: `${Math.max(0, Math.min(100, (v / max) * 100))}%`, height: "100%", background: c, transition: "width .1s" }} /></div>);
  return (<div style={base}>
    <div style={{ position: "absolute", inset: 0, boxShadow: `inset 0 0 ${60 + h.hurt * 140}px rgba(220,30,10,${0.15 + h.hurt * 0.55})` }} />
    <div style={{ position: "absolute", left: "50%", top: "50%", width: 26, height: 26, transform: "translate(-50%,-50%)" }}>
      {[[0, -13], [0, 7], [-13, 0], [7, 0]].map(([x, y], i) => (<div key={i} style={{ position: "absolute", left: 13 + x, top: 13 + y, width: x ? 6 : 2, height: y ? 6 : 2, background: h.hit ? "#ffd24a" : "#fff", opacity: 0.9, boxShadow: "0 0 3px #000", transform: h.hit ? `translate(${x ? Math.sign(x) * h.hit * 2 : 0}px,${y ? Math.sign(y) * h.hit * 2 : 0}px)` : "none" }} />))}
      <div style={{ position: "absolute", left: 12, top: 12, width: 3, height: 3, background: "#fff", borderRadius: 3, boxShadow: "0 0 3px #000" }} />
    </div>
    <div style={{ position: "absolute", top: 14, left: 18, fontFamily: DISP, letterSpacing: ".12em", fontSize: 18, textShadow: "0 2px 6px #000" }}>WAVE {h.wave}/{h.waves} <span style={{ color: EMBER }}>·</span> {h.left} left</div>
    <div style={{ position: "absolute", top: 14, right: 18, textAlign: "right", fontFamily: DISP, fontSize: 18, letterSpacing: ".1em", textShadow: "0 2px 6px #000" }}>{h.score.toLocaleString()}<div style={{ fontFamily: FONT, fontSize: 13, opacity: 0.8 }}>{h.kills} down</div></div>
    {h.msg ? <div style={{ position: "absolute", top: "20%", width: "100%", textAlign: "center", fontFamily: DISP, fontSize: 34, letterSpacing: ".16em", color: "#fff3df", textShadow: `0 0 24px ${EMBER}, 0 3px 8px #000` }}>{h.msg}</div> : null}
    {h.boss ? <div style={{ position: "absolute", top: 52, left: "50%", transform: "translateX(-50%)", textAlign: "center" }}><div style={{ fontFamily: DISP, letterSpacing: ".2em", fontSize: 14, marginBottom: 3 }}>THE ASH WARDEN</div>{bar(h.boss.hp, h.boss.max, "#ff4a2a", 420)}</div> : null}
    <div style={{ position: "absolute", left: 18, bottom: 18 }}><div style={{ fontFamily: DISP, fontSize: 13, letterSpacing: ".18em", marginBottom: 3 }}>HEALTH {h.hp}</div>{bar(h.hp, h.max, h.hp < 30 ? "#ff3b2a" : "#7ae07a", 240)}<div style={{ fontSize: 12, marginTop: 6, opacity: 0.85 }}>Dodge: {h.dodge > 0 ? `${h.dodge.toFixed(1)}s` : "ready (Space)"}</div></div>
    <div style={{ position: "absolute", right: 22, bottom: 18, textAlign: "right" }}><div style={{ fontFamily: DISP, fontSize: 44, lineHeight: 1, color: h.mag <= 6 ? "#ff7a5a" : "#fff", textShadow: "0 2px 8px #000" }}>{h.mag}<span style={{ fontSize: 18, opacity: 0.7 }}> / {h.mags}</span></div>{h.reload > 0 ? <div style={{ width: 140, height: 5, background: "rgba(0,0,0,.6)", marginLeft: "auto", marginTop: 6 }}><div style={{ width: `${h.reload * 100}%`, height: "100%", background: ICE }} /></div> : <div style={{ fontSize: 12, opacity: 0.7, marginTop: 4 }}>R to reload</div>}</div>
  </div>);
}

export default function Cinderline({ onFinish, accentColor = EMBER }) {
  const stage = useStage();
  const mountRef = useRef(null), rigRef = useRef(null), modeRef = useRef(null), menuRef = useRef(null), screenRef = useRef("home");
  const [screen, setScreenS] = useState("home"), [prog, setProg] = useState(() => ({ best: 0, wave: 0, clears: 0 })), [hud, setHud] = useState(null), [result, setResult] = useState(null), [fail, setFail] = useState(false), [paused, setPaused] = useState(false), [ready, setReady] = useState(false), [help, setHelp] = useState(false);
  const setScreen = useCallback((s) => { screenRef.current = s; setScreenS(s); }, []);
  useEffect(() => { setProg(load()); }, []);
  const toMenu = useCallback(() => {
    const rig = rigRef.current; if (!rig) return; if (modeRef.current) modeRef.current.dispose(); modeRef.current = null; rig.camera.fov = 58; rig.paused = false; rig.unlock(); rig.sound.stopMusic();
    menuRef.current = buildMenuScene(rig); setHud(null); setResult(null); setPaused(false); setScreen("home");
  }, [setScreen]);
  useEffect(() => {
    let rig; try { rig = createRig(mountRef.current, { exposure: 1.1, bloom: [0.7, 0.6, 0.82], far: 1500, shadows: true, grade: { vig: 0.42, grain: 0.014, sat: 1.06, contrast: 1.08 } }); } catch (e) { setFail(true); return; }
    rigRef.current = rig; rig.update = (dt, t) => { if (modeRef.current) modeRef.current.update(dt, t); else if (menuRef.current) menuRef.current.update(dt, t); };
    rig.setLockHandler((on) => { if (!on && screenRef.current === "play" && modeRef.current && !modeRef.current.snapshot().over) { rig.paused = true; setPaused(true); } });
    rig.start(); Promise.all([loadCinderCity(), loadReal(["ci_hero", "ci_raider", "ci_brute", "ci_boss"], ["ci_car"])]).then(() => { if (rigRef.current === rig && !modeRef.current) { menuRef.current = buildMenuScene(rig); setReady(true); } });
    const iv = setInterval(() => { if (modeRef.current && !rig.paused) setHud(modeRef.current.snapshot()); }, 70);
    const esc = (e) => { if (e.code === "Escape" && screenRef.current === "play" && !modeRef.current.snapshot().over) { rig.paused = !rig.paused; setPaused(rig.paused); if (!rig.paused) { try { rig.el.requestPointerLock(); } catch {} } } };
    window.addEventListener("keydown", esc);
    if (window.__QA_UNLOCK) window.__cl = { rig, deploy: () => deployRef.current(), mode: () => modeRef.current };
    return () => { clearInterval(iv); window.removeEventListener("keydown", esc); if (modeRef.current) modeRef.current.dispose(); modeRef.current = null; rig.dispose(); rigRef.current = null; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  const deployRef = useRef(null);
  const deploy = useCallback(() => {
    const rig = rigRef.current; if (!rig) return; if (modeRef.current) modeRef.current.dispose(); modeRef.current = null; menuRef.current = null;
    rig.paused = false; rig.sound.resume(); rig.sound.setOn(true); rig.sound.stopMusic(); rig.sound.music("epic"); setResult(null); setPaused(false); setHud(null);
    modeRef.current = createCombat(rig, { onEnd: (won, d) => { rig.unlock(); setProg((p) => { const n = { ...p, best: Math.max(p.best, d.score), wave: Math.max(p.wave, d.wave), clears: p.clears + (won ? 1 : 0) }; try { localStorage.setItem(KEY, JSON.stringify(n)); } catch {} return n; }); setResult({ won, ...d }); setScreen("result"); } });
    setScreen("play"); stage.enter && stage.enter(); try { rig.el.focus(); } catch {}
  }, [setScreen, stage]);
  deployRef.current = deploy;
  const resume = () => { const rig = rigRef.current; if (!rig) return; rig.paused = false; setPaused(false); try { rig.el.requestPointerLock(); } catch {} };
  const btn = (primary) => ({ padding: "13px 34px", fontSize: 19, fontWeight: 700, letterSpacing: ".18em", fontFamily: DISP, cursor: "pointer", border: `1px solid ${primary ? "#ffb070" : "rgba(255,255,255,.35)"}`, background: primary ? "linear-gradient(180deg,#ff9a4a,#e0561a)" : "rgba(10,10,16,.7)", color: primary ? "#1a0a02" : "#f1ece0", clipPath: "polygon(0 0, calc(100% - 10px) 0, 100% 10px, 100% 100%, 10px 100%, 0 calc(100% - 10px))" });
  if (fail) return <div style={{ padding: 40, color: "#fff", fontFamily: FONT }}>Your browser could not start 3D graphics, so Cinderline cannot run here.</div>;
  return (
    <div className="cl" style={stageBoxStyle(stage.isFull, { background: "#05060a", overflow: "hidden", borderRadius: stage.isFull ? 0 : 12, userSelect: "none", fontFamily: FONT })}>
      <style>{CSS}</style>
      <div ref={mountRef} style={{ position: "absolute", inset: 0 }} />
      {screen === "play" && !paused ? <Hud h={hud} /> : null}
      {screen === "home" ? (<div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", justifyContent: "center", padding: "0 7%", background: "linear-gradient(90deg, rgba(5,6,10,.88) 0%, rgba(5,6,10,.55) 45%, rgba(5,6,10,0) 75%)", color: "#f1ece0" }}>
        <div style={{ fontFamily: DISP, letterSpacing: ".4em", fontSize: 14, color: EMBER }}>LEGEND PASS · SQUAD SHOOTER</div>
        <h1 style={{ fontFamily: DISP, fontSize: "clamp(54px,9vw,112px)", fontWeight: 700, letterSpacing: ".1em", margin: "6px 0 4px", lineHeight: 0.95, background: "linear-gradient(180deg,#fff4e0 0%,#ffb86a 50%,#e0561a 100%)", WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent", filter: "drop-shadow(0 4px 22px rgba(255,120,40,.45))" }}>CINDERLINE</h1>
        <p style={{ maxWidth: 440, fontSize: 19, lineHeight: 1.4, opacity: 0.92, margin: "10px 0 22px" }}>The Ash Cult has taken the plaza. Hold the line through five waves, then bring down their Warden.</p>
        <div style={{ display: "flex", gap: 14, flexWrap: "wrap" }}><button style={btn(true)} disabled={!ready} onClick={deploy}>{ready ? "DEPLOY" : "LOADING…"}</button><button style={btn(false)} onClick={() => setHelp((h) => !h)}>{help ? "CLOSE" : "CONTROLS"}</button></div>
        {help ? <div style={{ marginTop: 18, background: INK, border: "1px solid rgba(255,138,58,.4)", padding: "12px 18px", maxWidth: 440, lineHeight: 1.7, fontSize: 16 }}>W A S D move · Mouse aim · Left click fire · Right click zoom<br />Shift sprint · Space dodge roll (brief safety) · R reload · Esc pause<br />Headshots do double damage. Rest behind cover to heal.</div> : null}
        <div style={{ marginTop: 22, fontSize: 14, opacity: 0.8, letterSpacing: ".08em" }}>Best score {prog.best.toLocaleString()} · Furthest wave {prog.wave}/{WAVES.length} · Clears {prog.clears}</div>
      </div>) : null}
      {paused && screen === "play" ? (<div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 14, background: "rgba(4,5,9,.72)", color: "#f1ece0" }}><div style={{ fontFamily: DISP, fontSize: 44, letterSpacing: ".3em" }}>PAUSED</div><button style={btn(true)} onClick={resume}>RESUME</button><button style={btn(false)} onClick={toMenu}>QUIT TO MENU</button></div>) : null}
      {screen === "result" && result ? (<div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 10, background: "rgba(4,5,9,.8)", color: "#f1ece0" }}>
        <div style={{ fontFamily: DISP, fontSize: 56, letterSpacing: ".25em", color: result.won ? "#ffd27a" : "#ff7a5a", textShadow: `0 0 30px ${result.won ? "#ffb03a" : "#d02a0a"}` }}>{result.won ? "PLAZA HELD" : "OVERRUN"}</div>
        <div style={{ display: "grid", gridTemplateColumns: "auto auto", gap: "6px 36px", fontSize: 20, margin: "10px 0 16px" }}>{[["Score", result.score.toLocaleString()], ["Waves", `${result.wave}/${WAVES.length}`], ["Enemies down", result.kills], ["Headshots", result.heads], ["Accuracy", `${Math.round(result.acc * 100)}%`], ["Time", `${Math.floor(result.time / 60)}:${String(Math.floor(result.time % 60)).padStart(2, "0")}`]].map(([a, b]) => (<div key={a} style={{ display: "contents" }}><span style={{ opacity: 0.75 }}>{a}</span><b style={{ textAlign: "right" }}>{b}</b></div>))}</div>
        <div style={{ display: "flex", gap: 14 }}><button style={btn(true)} onClick={deploy}>{result.won ? "PLAY AGAIN" : "TRY AGAIN"}</button><button style={btn(false)} onClick={toMenu}>MENU</button></div>
      </div>) : null}
    </div>
  );
}
