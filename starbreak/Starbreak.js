"use client";
import { useEffect, useRef, useState, useCallback } from "react";
import { useStage, stageBoxStyle } from "@/games/FullscreenStage";
import { THREE, createRig, clearScene, sprite } from "@/threeplay/core";
import { MISSIONS, createFlight, makeShip, PERKS } from "./flight";
import { DUELS, createBlade } from "./blade";
import { PROLOGUE, EPILOGUE, PROLOGUE2, EPILOGUE2, STORY } from "./story";
import { SHIPS, SHIP_ORDER, loadShipArt } from "./ships";
import { loadChars } from "./chars";
import { CSS, C, DISP, Bar, Stars, Ring, Keycap, Screen, Dialogue, blip, fmtT } from "./ui";

// Starbreak: a free 3D space-rebels game. Starfighter missions (dogfights, convoys, asteroids, warships, a trench run, comm relays, a minefield, an ark escort and a boss ace) plus energy-blade duels.
const KEY = "ts-starbreak-v1", SKEY = "ts-starbreak-set-v1";
const NF = MISSIONS.length, ND = DUELS.length, CORE = 6; // the first six flight missions and six duels are Chapter 1
const emptyProg = () => ({ credits: 0, hangar: 0, ship: "ember", ships: { ember: true }, trial: { day: "", done: false, streak: 0, last: "" }, seen: false, seen2: false, ended: false, ended2: false, flight: Array(NF).fill(-1), blade: Array(ND).fill(-1), best: { flight: Array(NF).fill(0), blade: Array(ND).fill(0) }, rift: { best: 0, bestScore: 0, runs: 0, up: { shield: 0, missiles: 0, head: 0, reroll: 0, choice: 0, revive: 0, bank: 0 } } });
const pad = (a, n, v) => { const r = Array.isArray(a) ? a.slice(0, n) : []; while (r.length < n) r.push(v); return r; };
function load() {
  try {
    const s = JSON.parse(localStorage.getItem(KEY) || "null"), e = emptyProg();
    if (s && s.flight && s.blade && s.best) return { ...e, ...s, ships: { ...e.ships, ...(s.ships || {}) }, trial: { ...e.trial, ...(s.trial || {}) }, flight: pad(s.flight, NF, -1), blade: pad(s.blade, ND, -1), best: { flight: pad(s.best.flight, NF, 0), blade: pad(s.best.blade, ND, 0) }, rift: { ...e.rift, ...(s.rift || {}), up: { ...e.rift.up, ...((s.rift || {}).up || {}) } } };
  } catch {}
  return emptyProg();
}
const defSet = { sens: 1, invert: false, sfx: true, music: true, ui: 0.7 };
const loadSet = () => { try { return { ...defSet, ...(JSON.parse(localStorage.getItem(SKEY) || "null") || {}) }; } catch { return { ...defSet }; } };
const sumStars = (p) => [...p.flight, ...p.blade].reduce((a, b) => a + Math.max(0, b), 0);
const HANGAR_MAX = 6;
const hangarCost = (lv) => Math.round(120 * Math.pow(lv + 1, 1.3));
const powerOf = (p) => Math.min(6, 1 + Math.floor(sumStars(p) / 4)) + Math.min(HANGAR_MAX, p.hangar || 0);
const dayKey = () => { const d = new Date(); return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10); };
const dayN = (k) => Math.floor(Date.parse(k + "T00:00:00Z") / 86400000);
const qa = () => typeof window !== "undefined" && !!window.__QA_UNLOCK;
function trialFor(p) {
  const n = dayN(dayKey()), pool = [];
  for (const [k, list] of [["flight", MISSIONS], ["blade", DUELS]]) for (let i = 0; i < list.length; i++) if (i === 0 || p[k][i - 1] >= 1 || qa()) pool.push([k, i]);
  return pool[((n * 2654435761) >>> 0) % pool.length];
}
const starRules = (k, i) => k === "flight" ? ["Finish the mission", "Keep your hull at 60% or more", "Finish in under 1:50"] : ["Win the duel", "Take less than 45 damage", `Win in under ${i >= 4 ? "2:20" : "1:10"}`];
const totalScore = (p) => [...p.best.flight, ...p.best.blade].reduce((a, b) => a + b, 0) + ((p.rift && p.rift.bestScore) || 0);
const ARMORY = [["shield", "Reinforced Shields", "Start each run with +15 shield", 5, 90], ["missiles", "Bigger Magazine", "Start each run with +2 missiles", 5, 90], ["head", "Head Start", "Start each run with a random perk", 3, 220], ["reroll", "Re-roll Chip", "One more re-roll of the perk draft per run (press R)", 3, 260], ["choice", "Wider Draft", "See 4 perks to choose from instead of 3", 1, 600], ["revive", "Second Wind", "Once per run, come back with half your hull", 1, 700], ["bank", "Salvage Contract", "Earn 20% more credits from Rift runs", 3, 300]];
const armoryCost = (base, lv) => Math.round(base * Math.pow(lv + 1, 1.35));
const TIPS = ["Hold the crosshair on a raider until the ring closes, then right click for a missile.", "Your shield recharges when you stop getting hit. Break away and let it come back.", "Lasers overheat. Short bursts beat holding the button down.", "Bombers are slow and tough, but one of them can sink an Ark. Kill them first.", "Mines blow up on anything, including raiders. Lead them into the field.", "In a duel, guard at the very last moment to parry. A perfect parry sends bolts back harder.", "Boost drains fast. Save it for getting out of trouble or chasing an ace."];
const KEYS = [
  ["Starfighter", [["Mouse / W A S D", "Steer"], ["Q / E", "Roll"], ["Left click", "Lasers (they overheat)"], ["Right click / F", "Missile (hold the crosshair on a raider to lock on)"], ["Shift", "Boost"], ["Space", "Brake"], ["Esc", "Pause"]]],
  ["Blade duels", [["W A S D", "Move"], ["Left click", "Swing, click again to chain a combo"], ["Right click", "Guard. Guard at the last moment to parry"], ["E", "Force push"], ["Space", "Roll"], ["Tab", "Change target"], ["Esc", "Pause"]]],
  ["Trench run", [["Mouse / W A S D", "Fly through the gaps"], ["Right click", "Torpedo at the end"], ["Shift", "Boost"]]],
];

function briefLines(k, i, trial, prog) {
  const who = k === "flight" ? "Fleet Command" : "Sergeant Voss", st = (STORY[k][i] || [])[0] || "";
  if (trial) { const done = prog.trial.day === dayKey() && prog.trial.done; return [[who, done ? "You already beat today's Scramble. You can fly it again for practice, with normal credits." : "Today's Scramble. You fly a stock ship, no stars and no Hangar bonus. Win it and the pay is triple, and your streak grows."], ["Pilot", "Understood. Launching."]]; }
  const sents = st.match(/[^.!?]+[.!?]+/g) || [st], body = sents.slice(1), half = Math.max(1, Math.ceil(body.length / 2));
  const lines = [[who, body.slice(0, half).join(" ").trim()], [who, body.slice(half).join(" ").trim()]].filter((l) => l[1]);
  lines.push(["Pilot", k === "flight" ? "Copy that. Launching." : "Ready. Let's go."]);
  return lines.length > 1 ? lines : [[who, st], ["Pilot", "Understood."]];
}
const storyLines = (arr, who = "Fleet Command") => arr.map((t) => [who, t]);

function buildMenuScene(rig) {
  clearScene(rig); const s = rig.scene; if (rig.cine.bloom) rig.cine.bloom.strength = 0.6;
  rig.setSky({ zenith: 0x010208, mid: 0x04061a, horizon: 0x0a0f2a, sunDir: [0.7, 0.3, 0.6], sunColor: 0xffe0b0, sunSize: 0.012, glow: 0.5, cloud: 0, stars: 2.0 });
  s.add(new THREE.HemisphereLight(0x4a5a9a, 0x1a1a2a, 1.0)); const sun = new THREE.DirectionalLight(0xffe4c0, 3); sun.position.set(100, 40, 60); s.add(sun);
  const planet = new THREE.Mesh(new THREE.SphereGeometry(300, 48, 32), new THREE.MeshStandardMaterial({ color: 0x3a6a9a, roughness: 1, emissive: 0x0a1a30, emissiveIntensity: 0.5 })); planet.position.set(-200, -260, -500); s.add(planet);
  const atm = sprite(0x6aa0ff, 900, 0.35); atm.position.copy(planet.position); s.add(atm);
  for (const [c, sz, p] of [[0xff4a8a, 900, [500, 200, -900]], [0x4a6aff, 1100, [-600, 300, -1000]]]) { const n = sprite(c, sz, 0.25); n.position.set(...p); s.add(n); }
  const fleet = []; for (let i = 0; i < 5; i++) { const sh = makeShip(i === 2 ? "bulwark" : i % 2 ? "lancer" : "dart"); sh.position.set(-14 + i * 7, (i % 2) * 2, -i * 6); sh.rotation.y = 0; s.add(sh); fleet.push(sh); }
  const foes = []; for (let i = 0; i < 3; i++) { const sh = makeShip("talon"); sh.position.set(60 + i * 20, 10 + i * 6, -120 - i * 25); sh.rotation.y = Math.PI; s.add(sh); foes.push(sh); }
  return { update(dt, t) { rig.camera.position.set(Math.sin(t * 0.12) * 26, 6 + Math.sin(t * 0.2) * 3, 34); rig.camera.lookAt(0, 0, -10); fleet.forEach((sh, i) => { sh.position.z -= dt * (18 + i); if (sh.position.z < -300) sh.position.z = 40; sh.rotation.z = Math.sin(t + i) * 0.25; if (Math.random() < 0.5) rig.fx.spark(new THREE.Vector3(sh.position.x, sh.position.y, sh.position.z + 3.4), 0x6fd0ff, 0.9, 0.4, 0.2); }); foes.forEach((sh) => { sh.position.z += dt * 30; if (sh.position.z > 60) sh.position.z = -300; }); } };
}

export default function Starbreak({ onFinish, accentColor = "#ff7a3a" }) {
  const stage = useStage();
  const mountRef = useRef(null), rigRef = useRef(null), modeRef = useRef(null), menuRef = useRef(null), screenRef = useRef("loading"), launchRef = useRef(null), fileRef = useRef(null);
  const [screen, setScreenS] = useState("loading"), [prog, setProg] = useState(emptyProg), [hud, setHud] = useState(null), [result, setResult] = useState(null), [fail, setFail] = useState(false), [paused, setPaused] = useState(false), [locked, setLocked] = useState(false), [kind, setKind] = useState("flight"), [brief, setBrief] = useState(null), [set, setSet] = useState(defSet), [sel, setSel] = useState(["flight", 0]), [stab, setStab] = useState("audio"), [dI, setDI] = useState(0), [sub, setSub] = useState(null), [tipI, setTipI] = useState(0), [artDone, setArtDone] = useState(false), [shipView, setShipView] = useState("ember");
  const progRef = useRef(prog), setRef = useRef(set); progRef.current = prog; setRef.current = set;
  const setScreen = useCallback((s) => { screenRef.current = s; setScreenS(s); setDI(0); }, []);
  useEffect(() => { const p = load(); setProg(p); setSet(loadSet()); setShipView(p.ship); setTipI((Math.random() * TIPS.length) | 0); }, []);
  const save = useCallback((p) => { try { localStorage.setItem(KEY, JSON.stringify(p)); } catch {} }, []);
  const updSet = (k, v) => setSet((s) => { const n = { ...s, [k]: v }; try { localStorage.setItem(SKEY, JSON.stringify(n)); } catch {} const rig = rigRef.current; if (rig && k === "sfx") { rig.sound.setOn(v); if (v && !n.music) rig.sound.stopMusic(); } if (rig && k === "music" && !v) rig.sound.stopMusic(); return n; });
  const toMenu = useCallback((to = "home") => {
    const rig = rigRef.current; if (!rig) return; if (modeRef.current && modeRef.current.dispose) modeRef.current.dispose(); modeRef.current = null;
    rig.camera.fov = 58; rig.camera.up.set(0, 1, 0); rig.camera.updateProjectionMatrix(); rig.paused = false; rig.unlock(); rig.sound.stopMusic(); menuRef.current = buildMenuScene(rig); setHud(null); setResult(null); setPaused(false); setSub(null); setScreen(to);
  }, [setScreen]);
  useEffect(() => {
    let rig; try { rig = createRig(mountRef.current, { exposure: 1.1, bloom: [0.55, 0.6, 0.8], far: 4000, shadows: true, grade: { vig: 0.4, grain: 0.012, sat: 1.08, contrast: 1.08 } }); } catch (e) { setFail(true); return; }
    rigRef.current = rig; rig.update = (dt, t) => { if (modeRef.current) modeRef.current.update(dt, t); else if (menuRef.current) menuRef.current.update(dt, t); };
    rig.setLockHandler((on) => { setLocked(on); if (!on && screenRef.current === "play") { rig.paused = true; setPaused(true); } });
    menuRef.current = buildMenuScene(rig); rig.start();
    let gone = false; const done = () => { if (gone) return; setArtDone(true); if (screenRef.current === "loading") { menuRef.current = buildMenuScene(rig); setScreen("home"); } };
    Promise.all([loadShipArt(), loadChars()]).then(done); const to = setTimeout(done, 15000);
    const iv = setInterval(() => { if (modeRef.current && !rig.paused) setHud(modeRef.current.snapshot()); }, 80);
    const esc = (e) => { if (e.code === "Escape" && screenRef.current === "play") { rig.paused = !rig.paused; setPaused(rig.paused); setSub(null); if (!rig.paused) { try { rig.el.requestPointerLock(); } catch {} } } };
    window.addEventListener("keydown", esc);
    if (window.__QA_UNLOCK) window.__sb = { rig, launch: (k, i, o) => launchRef.current(k, i, o), toMenu, mode: () => modeRef.current, prog: () => progRef.current, go: (s) => setScreen(s) };
    return () => { gone = true; clearTimeout(to); clearInterval(iv); window.removeEventListener("keydown", esc); if (modeRef.current && modeRef.current.dispose) modeRef.current.dispose(); modeRef.current = null; rig.dispose(); rigRef.current = null; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  const record = useCallback((k, i, stars, score) => { setProg((p) => { const n = JSON.parse(JSON.stringify(p)); n[k][i] = Math.max(n[k][i], stars); n.best[k][i] = Math.max(n.best[k][i], score); save(n); return n; }); }, [save]);
  const trialRef = useRef(false);
  const endRun = useCallback((trial, res) => {
    const before = progRef.current, first = res.won && before[res.kind][res.idx] < 1, tOK = trial && !(before.trial.done && before.trial.day === dayKey());
    let credits = (res.won ? 30 + Math.round(res.score / 60) : 6 + Math.round(res.score / 200)) + (first ? 60 : 0);
    if (tOK && res.won) credits *= 3;
    const coreCleared = [...before.flight.slice(0, CORE), ...before.blade.slice(0, CORE)].filter((x) => x >= 1).length, isCore = res.idx < CORE;
    const clearedAll = res.won && first && isCore && coreCleared + 1 >= CORE * 2;
    const cleared2 = res.won && first && res.kind === "flight" && res.idx === NF - 1;
    setProg((p) => {
      const n = JSON.parse(JSON.stringify(p)); n.credits = (n.credits || 0) + credits;
      if (tOK && res.won && n.trial.day !== dayKey()) { const gap = n.trial.last ? dayN(dayKey()) - dayN(n.trial.last) : 0; n.trial = { day: dayKey(), done: true, last: dayKey(), streak: gap === 1 ? (n.trial.streak || 0) + 1 : 1 }; }
      if (clearedAll) n.ended = true; if (cleared2) n.ended2 = true;
      save(n); return n;
    });
    setResult({ ...res, credits, trial, first, story: res.won && !trial ? (STORY[res.kind][res.idx] || [])[1] : null, epilogue: clearedAll, epilogue2: cleared2 });
  }, [save]);
  const endRift = useCallback((d) => {
    const before = progRef.current, wave = d.wave || 0, score = wave * 600 + d.kills * 50 + Object.values(d.perks || {}).reduce((a, b) => a + b, 0) * 40, newBest = wave > (before.rift.best || 0);
    const credits = Math.round((wave * 14 + d.kills * 2 + (newBest ? 40 : 0)) * (1 + (before.rift.up.bank || 0) * 0.2 + (d.bank || 0)));
    setProg((p) => { const n = JSON.parse(JSON.stringify(p)); n.credits = (n.credits || 0) + credits; n.rift.runs++; n.rift.best = Math.max(n.rift.best, wave); n.rift.bestScore = Math.max(n.rift.bestScore, score); save(n); return n; });
    setResult({ kind: "rift", rift: true, idx: 0, won: false, stars: 0, score, credits, newBest, lines: [["Waves reached", wave], ["Kills", d.kills], ["Perks picked", Object.values(d.perks || {}).reduce((a, b) => a + b, 0)], ["Best wave", Math.max(before.rift.best || 0, wave)]] });
  }, [save]);
  const startMusic = (rig, kd) => { rig.sound.stopMusic(); if (setRef.current.music && setRef.current.sfx) rig.sound.music(kd); };
  const launch = useCallback((k, i, lopts) => {
    const trial = !!(lopts && lopts.trial); trialRef.current = trial;
    const rig = rigRef.current; if (!rig) return; if (modeRef.current && modeRef.current.dispose) modeRef.current.dispose(); modeRef.current = null;
    rig.paused = false; rig.sound.resume(); rig.sound.setOn(setRef.current.sfx); setResult(null); setPaused(false); setSub(null); setHud(null); rig.camera.fov = 66; rig.camera.up.set(0, 1, 0); rig.camera.updateProjectionMatrix();
    const ship = trial ? "ember" : progRef.current.ship, settings = setRef.current;
    if (lopts && lopts.rift) {
      startMusic(rig, "space"); setKind("flight");
      modeRef.current = createFlight(rig, { rift: { up: progRef.current.rift.up }, power: 1, ship, settings, onEnd: (won, d) => { rig.unlock(); endRift(d); setScreen("result"); } });
      setScreen("play"); stage.enter && stage.enter(); return;
    }
    const power = trial ? 1 : powerOf(progRef.current); setKind(k); startMusic(rig, k === "flight" ? "space" : "epic");
    if (k === "flight") modeRef.current = createFlight(rig, { mission: i, power, ship, settings, onEnd: (won, d) => {
      const par = 110, stars = won ? 1 + (d.hull >= 60 ? 1 : 0) + (d.time < par ? 1 : 0) : 0; const score = won ? Math.round(2000 + d.kills * 60 + d.hull * 6 + d.shield * 3 + Math.max(0, par - d.time) * 8 + d.acc * 500 + i * 250 + stars * 300) : d.kills * 60;
      if (won) record("flight", i, stars, score); rig.unlock(); endRun(trial, { kind: "flight", idx: i, won, stars, score, lines: [["Time", fmtT(d.time)], ["Hull left", Math.round(d.hull) + "%"], ["Kills", d.kills], ["Accuracy", Math.round(d.acc * 100) + "%"]] }); setScreen("result");
    } });
    else modeRef.current = createBlade(rig, { duel: i, power, settings, onEnd: (won, d) => {
      const stars = won ? 1 + (d.taken < 45 ? 1 : 0) + (d.time < (i >= 4 ? 140 : 70) ? 1 : 0) : 0; const score = won ? Math.round(1500 + Math.max(0, 100 - d.time) * 12 + d.hp * 8 + d.parries * 90 + d.deflects * 50 + i * 250 + stars * 300) : 0;
      if (won) record("blade", i, stars, score); rig.unlock(); endRun(trial, { kind: "blade", idx: i, won, stars, score, lines: [["Time", fmtT(d.time)], ["Damage taken", Math.round(d.taken)], ["Parries", d.parries], ["Bolts deflected", d.deflects]] }); setScreen("result");
    } });
    setScreen("play"); stage.enter && stage.enter();
  }, [record, setScreen, stage, endRun, endRift]);
  launchRef.current = launch;
  function exitGame() { const rig = rigRef.current; if (rig) rig.unlock(); onFinish(totalScore(progRef.current)); }
  function resume() { const rig = rigRef.current; if (!rig) return; rig.paused = false; setPaused(false); setSub(null); try { rig.el.requestPointerLock(); } catch {} rig.el.focus(); }
  const unl = (k, i) => qa() || i === 0 || prog[k][i - 1] >= 1;
  const [uiVol] = [set.ui];
  // keyboard menu helpers: arrows move focus, hover and click make a small sound
  const menuKey = (e) => { if (!["ArrowDown", "ArrowUp"].includes(e.key) || screenRef.current === "play" || screenRef.current === "map") return; const els = Array.from(e.currentTarget.querySelectorAll(".mi:not(:disabled),.btn:not(:disabled),.card:not(:disabled),.tab")); if (!els.length) return; const i = els.indexOf(document.activeElement); els[(i + (e.key === "ArrowDown" ? 1 : -1) + els.length) % els.length].focus(); e.preventDefault(); };
  const onClickUi = (e) => { if (e.target.closest && e.target.closest(".mi,.btn,.card,.tab,.tog,.node")) blip(uiVol, "c"); };
  const lastHov = useRef(null);
  const onHov = (e) => { const t = e.target.closest && e.target.closest(".mi,.btn,.card,.tab,.node"); if (t && t !== lastHov.current) { lastHov.current = t; if (!t.disabled) blip(uiVol * 0.6, "h"); } else if (!t) lastHov.current = null; };
  // map keyboard
  useEffect(() => {
    if (screen !== "map") return;
    const f = (e) => { const [k, i] = sel; const n = k === "flight" ? NF : ND; if (e.code === "ArrowRight") setSel([k, Math.min(n - 1, i + 1)]); else if (e.code === "ArrowLeft") setSel([k, Math.max(0, i - 1)]); else if (e.code === "ArrowDown" && k === "flight") setSel(["blade", Math.min(ND - 1, Math.round(i * (ND - 1) / (NF - 1)))]); else if (e.code === "ArrowUp" && k === "blade") setSel(["flight", Math.min(NF - 1, Math.round(i * (NF - 1) / (ND - 1)))]); else if (e.code === "Enter" && unl(k, i)) { e.preventDefault(); setBrief({ k, i }); setScreen("brief"); } else return; e.preventDefault(); };
    window.addEventListener("keydown", f); return () => window.removeEventListener("keydown", f);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [screen, sel, prog]);

  if (fail) return (<div className="text-center max-w-md mx-auto p-6"><p className="font-pixel text-xs mb-3" style={{ color: accentColor }}>STARBREAK</p><p className="text-textDim text-sm">3D graphics aren't available in this browser. Try Chrome, Edge or Firefox with hardware acceleration turned on.</p><button onClick={() => onFinish(0)} className="mt-4 px-4 py-2 rounded bg-white/10 text-white text-sm">Back</button></div>);
  const playing = screen === "play" || screen === "result";
  const flightDone = prog.flight.slice(0, CORE).filter((x) => x >= 1).length, bladeDone = prog.blade.slice(0, CORE).filter((x) => x >= 1).length;
  const anyProgress = sumStars(prog) > 0 || prog.seen, ch2Open = qa() || prog.flight[CORE - 1] >= 1;
  const [trK, trI] = trialFor(prog), trDone = prog.trial.day === dayKey() && prog.trial.done, trName = (trK === "flight" ? MISSIONS : DUELS)[trI].name;
  const toStart = () => { if (!prog.seen) { setProg((p) => { const n = { ...p, seen: true }; save(n); return n; }); setScreen("prologue"); } else setScreen("map"); };

  // ----- map data -----
  const MAPW = 1000, fx = (i) => 62 + i * (876 / (NF - 1)), fy = (i) => 118 + Math.sin(i * 0.85) * 32, bx = (i) => 150 + i * 140, by = (i) => 312 + Math.sin(i * 1.3 + 1) * 20;
  const [sk, si] = sel, sItems = sk === "flight" ? MISSIONS : DUELS, sx = sItems[si], sSt = prog[sk][si], sOk = unl(sk, si);

  return (
    <div className="sb" onKeyDown={menuKey} onClick={onClickUi} onMouseOver={onHov} style={stageBoxStyle(stage.isFull, { background: "#02030a", overflow: "hidden", borderRadius: stage.isFull ? 0 : 12, userSelect: "none" })}>
      <style>{CSS}</style>
      <div ref={mountRef} style={{ position: "absolute", inset: 0 }} />
      {screen !== "loading" && screen !== "play" && <div style={{ position: "absolute", top: 12, right: 14, zIndex: 9, display: "flex", gap: 8 }}><button className="btn sm" onClick={() => (stage.isFull ? stage.exit() : stage.enter())}>{stage.isFull ? "Exit full screen" : "Full screen"}</button></div>}

      {screen === "loading" && (<div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", background: "radial-gradient(ellipse at 50% 60%,#0b1a2e,#02040a 72%)", zIndex: 6 }}>
        <div className="wm" style={{ fontSize: "clamp(34px,7vw,84px)", textAlign: "center" }}>Starbreak</div><div className="sub" style={{ margin: "12px 0 30px", color: C.am }}>The Free Fleet against the Iron Dominion</div>
        <div style={{ width: "min(360px,70%)", height: 4, background: "rgba(95,212,255,.2)", overflow: "hidden" }}><div style={{ width: "40%", height: "100%", background: C.cy, boxShadow: `0 0 12px ${C.cy}`, animation: "sbslide 1.2s infinite ease-in-out" }} /></div>
        <style>{"@keyframes sbslide{0%{margin-left:-40%}100%{margin-left:100%}}"}</style>
        <div className="dim" style={{ marginTop: 14, fontSize: 16 }}>Warming up the hangar...</div><div style={{ marginTop: 28, maxWidth: 480, textAlign: "center", fontStyle: "italic", color: C.dim, fontSize: 18 }}>{TIPS[tipI]}</div></div>)}

      {screen === "home" && (<div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", justifyContent: "space-between", padding: "3% 5%", background: "linear-gradient(90deg,rgba(2,4,10,.9) 0%,rgba(2,4,10,.5) 44%,rgba(2,4,10,0) 100%)", overflow: "auto" }}>
        <div className="sub" style={{ color: C.dim }}>Free Fleet · Outer Worlds Command</div>
        <div style={{ width: "min(560px,100%)" }}>
          <div className="wm" style={{ fontSize: "clamp(28px,min(5.2vw,9vh),72px)", lineHeight: 1.05, marginBottom: 8 }}>Starbreak</div><div className="sub" style={{ color: C.am, marginBottom: 20 }}>The Free Fleet against the Iron Dominion</div>
          <button className="mi big" style={{ animationDelay: ".1s" }} autoFocus onClick={toStart}><i />{anyProgress ? "Campaign" : "New campaign"}<small>{anyProgress ? `${flightDone + bladeDone} / ${CORE * 2} cleared${ch2Open ? " · Chapter 2" : ""}` : ""}</small></button>
          <button className="mi" style={{ animationDelay: ".18s" }} disabled={!(prog.flight[0] >= 1 || qa())} onClick={() => launch("flight", 0, { rift: true })}><i />The Rift, endless<small>{prog.flight[0] >= 1 || qa() ? `best wave ${prog.rift.best || 0}` : "clear mission 1"}</small></button>
          <button className="mi" style={{ animationDelay: ".26s" }} onClick={() => { setBrief({ k: trK, i: trI, trial: true }); setScreen("brief"); }}><i />Scramble<small>{trName}{trDone ? " · done" : ""}{prog.trial.streak > 1 ? ` · ${prog.trial.streak} day streak` : ""}</small></button>
          <button className="mi" style={{ animationDelay: ".34s" }} onClick={() => setScreen("hangar")}><i />Hangar<small>{(prog.credits || 0).toLocaleString()} credits</small></button>
          <button className="mi" style={{ animationDelay: ".42s" }} onClick={() => setScreen("help")}><i />Controls</button>
          <button className="mi" style={{ animationDelay: ".5s" }} onClick={() => setScreen("settings")}><i />Settings</button>
          <button className="mi" style={{ animationDelay: ".58s" }} onClick={exitGame}><i />Leave</button>
        </div>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end" }} className="dim"><span>Fleet power <b style={{ color: C.am }}>{powerOf(prog)}</b> · flying <b style={{ color: C.txt }}>{SHIPS[prog.ship].name}</b> · progress saves in this browser</span><span className="sub" style={{ color: C.dim }}>↑ ↓ browse · Enter choose</span></div></div>)}

      {screen === "map" && (<Screen title="Campaign" sub="Chapter 1: The Iron Dominion · Chapter 2: The Long Tail" onBack={() => setScreen("home")} wide right={<span className="chip" style={{ color: C.am }}>{(prog.credits || 0).toLocaleString()} credits</span>}>
        <svg viewBox={`0 0 ${MAPW} 400`} style={{ width: "100%", height: "auto", display: "block", maxHeight: "36vh" }}>
          <defs><radialGradient id="sbg" cx="50%" cy="50%" r="50%"><stop offset="0%" stopColor="#12304c" stopOpacity=".6" /><stop offset="100%" stopColor="#050a14" stopOpacity="0" /></radialGradient></defs>
          <ellipse cx="500" cy="200" rx="480" ry="190" fill="url(#sbg)" />
          {Array.from({ length: 70 }, (_, n) => <circle key={n} cx={(n * 137.5) % 1000} cy={(n * 61.3) % 400} r={(n % 5) * 0.3 + 0.5} fill="#bcd8ff" opacity={0.25 + (n % 4) * 0.12} />)}
          <text x="62" y="46" fill={C.cy} fontFamily={DISP} fontSize="12" letterSpacing="4">STARFIGHTER MISSIONS</text>
          <text x={fx(CORE) - 28} y="46" fill={C.am} fontFamily={DISP} fontSize="12" letterSpacing="4">CHAPTER 2 · THE LONG TAIL</text>
          <text x="150" y="268" fill={C.cy} fontFamily={DISP} fontSize="12" letterSpacing="4">BLADE DUELS</text>
          {MISSIONS.map((_, i) => i > 0 && <line key={"l" + i} x1={fx(i - 1)} y1={fy(i - 1)} x2={fx(i)} y2={fy(i)} stroke={prog.flight[i - 1] >= 1 || qa() ? (i >= CORE ? C.am : C.cy) : "#33445a"} strokeWidth="2" strokeDasharray={prog.flight[i - 1] >= 1 || qa() ? "0" : "5 6"} opacity=".8" />)}
          {DUELS.map((_, i) => i > 0 && <line key={"d" + i} x1={bx(i - 1)} y1={by(i - 1)} x2={bx(i)} y2={by(i)} stroke={prog.blade[i - 1] >= 1 || qa() ? C.cy : "#33445a"} strokeWidth="2" strokeDasharray={prog.blade[i - 1] >= 1 || qa() ? "0" : "5 6"} opacity=".8" />)}
          {MISSIONS.map((m, i) => { const ok = unl("flight", i), on = sel[0] === "flight" && sel[1] === i, st = Math.max(0, prog.flight[i]), col = i >= CORE ? C.am : C.cy; return (<g key={m.id} className="node" style={{ cursor: "pointer" }} onClick={() => setSel(["flight", i])} onDoubleClick={() => ok && (setBrief({ k: "flight", i }), setScreen("brief"))}>
            {on && <circle cx={fx(i)} cy={fy(i)} r="26" fill="none" stroke={C.am} strokeWidth="1.5" style={{ animation: "sbpulse 1.2s infinite" }} />}
            <circle cx={fx(i)} cy={fy(i)} r="17" fill={ok ? "rgba(8,20,38,.95)" : "rgba(10,14,22,.9)"} stroke={ok ? col : "#33445a"} strokeWidth="2" style={{ filter: ok ? `drop-shadow(0 0 6px ${col})` : "none" }} />
            <text x={fx(i)} y={fy(i) + 5} textAnchor="middle" fill={ok ? C.txt : "#586a82"} fontFamily={DISP} fontSize="13" fontWeight="700">{ok ? i + 1 : "🔒"}</text>
            {ok && <text x={fx(i)} y={fy(i) + 38} textAnchor="middle" fill={C.am} fontSize="11" opacity={st ? 1 : 0.3}>{"★".repeat(Math.max(1, st)).padEnd(3, "☆").slice(0, 3)}</text>}</g>); })}
          {DUELS.map((m, i) => { const ok = unl("blade", i), on = sel[0] === "blade" && sel[1] === i, st = Math.max(0, prog.blade[i]); return (<g key={m.id || i} className="node" style={{ cursor: "pointer" }} onClick={() => setSel(["blade", i])} onDoubleClick={() => ok && (setBrief({ k: "blade", i }), setScreen("brief"))}>
            {on && <rect x={bx(i) - 24} y={by(i) - 24} width="48" height="48" transform={`rotate(45 ${bx(i)} ${by(i)})`} fill="none" stroke={C.am} strokeWidth="1.5" style={{ animation: "sbpulse 1.2s infinite" }} />}
            <rect x={bx(i) - 15} y={by(i) - 15} width="30" height="30" transform={`rotate(45 ${bx(i)} ${by(i)})`} fill={ok ? "rgba(8,20,38,.95)" : "rgba(10,14,22,.9)"} stroke={ok ? C.cy : "#33445a"} strokeWidth="2" style={{ filter: ok ? `drop-shadow(0 0 6px ${C.cy})` : "none" }} />
            <text x={bx(i)} y={by(i) + 5} textAnchor="middle" fill={ok ? C.txt : "#586a82"} fontFamily={DISP} fontSize="13" fontWeight="700">{ok ? i + 1 : "🔒"}</text>
            {ok && <text x={bx(i)} y={by(i) + 38} textAnchor="middle" fill={C.am} fontSize="11" opacity={st ? 1 : 0.3}>{"★".repeat(Math.max(1, st)).padEnd(3, "☆").slice(0, 3)}</text>}</g>); })}
        </svg>
        <div className="pn flat am" style={{ marginTop: 10, display: "flex", gap: 20, alignItems: "center", flexWrap: "wrap" }}>
          <div style={{ flex: "1 1 320px", minWidth: 0 }}><div style={{ display: "flex", gap: 8, marginBottom: 6, flexWrap: "wrap" }}><span className="chip" style={{ color: C.cy }}>{sk === "flight" ? "Starfighter" : "Blade duel"}</span>{sk === "flight" && si >= CORE && <span className="chip" style={{ color: C.am }}>Chapter 2</span>}<span className="chip" style={{ color: !sOk ? C.red : sSt >= 1 ? C.grn : C.am }}>{!sOk ? "Locked" : sSt >= 1 ? "Cleared" : "Ready"}</span></div>
            <div className="disp" style={{ fontSize: 20, fontWeight: 700 }}>{si + 1}. {sx.name}</div><div className="dim" style={{ fontSize: 17 }}>{sOk ? sx.sub : `Clear ${sItems[si - 1] ? sItems[si - 1].name : "the one before"} first`}</div></div>
          <div style={{ fontSize: 15, lineHeight: 1.6 }}>{starRules(sk, si).map((r, n) => <div key={n} style={{ opacity: sSt > n ? 1 : 0.6 }}><span style={{ color: C.am }}>{"★".repeat(n + 1)}</span> {r}</div>)}{prog.best[sk][si] ? <div className="dim">Best {prog.best[sk][si].toLocaleString()}</div> : null}</div>
          <button className="btn pri" disabled={!sOk} onClick={() => { setBrief({ k: sk, i: si }); setScreen("brief"); }}>Brief me</button></div>
        <div className="dim" style={{ marginTop: 8, fontSize: 14 }}><span className="key">←</span> <span className="key">→</span> <span className="key">↑</span> <span className="key">↓</span> choose · <span className="key">Enter</span> brief · you are flying <b style={{ color: C.txt }}>{SHIPS[prog.ship].name}</b></div></Screen>)}

      {screen === "prologue" && <Dialogue lines={storyLines(PROLOGUE)} i={dI} title="The Free Fleet" sub="One shot at the trench" nextLabel={dI < PROLOGUE.length - 1 ? "Continue" : "Choose a mission"} onNext={() => (dI < PROLOGUE.length - 1 ? setDI(dI + 1) : setScreen("map"))} onSkip={() => setScreen("map")} />}
      {screen === "prologue2" && <Dialogue lines={storyLines(PROLOGUE2)} i={dI} title="The Long Tail" sub="Chapter 2" nextLabel={dI < PROLOGUE2.length - 1 ? "Continue" : "To the map"} onNext={() => (dI < PROLOGUE2.length - 1 ? setDI(dI + 1) : setScreen("map"))} onSkip={() => setScreen("map")} />}
      {screen === "epilogue" && <Dialogue lines={storyLines(EPILOGUE, "Narrator")} i={dI} title="The Dominion Has Fallen" sub="Chapter 1 complete" nextLabel={dI < EPILOGUE.length - 1 ? "Continue" : "Chapter 2"} onNext={() => (dI < EPILOGUE.length - 1 ? setDI(dI + 1) : (setProg((p) => { const n = { ...p, seen2: true }; save(n); return n; }), setScreen("prologue2")))} onSkip={() => setScreen("map")} />}
      {screen === "epilogue2" && <Dialogue lines={storyLines(EPILOGUE2, "Narrator")} i={dI} title="The Long Tail Ends" sub="The sky is quiet" nextLabel={dI < EPILOGUE2.length - 1 ? "Continue" : "Back to the map"} onNext={() => (dI < EPILOGUE2.length - 1 ? setDI(dI + 1) : setScreen("map"))} onSkip={() => setScreen("map")} />}

      {screen === "brief" && brief && (() => { const list = brief.k === "flight" ? MISSIONS : DUELS, x = list[brief.i], L = briefLines(brief.k, brief.i, brief.trial, prog), last = dI >= L.length - 1, rules = starRules(brief.k, brief.i), got = Math.max(0, prog[brief.k][brief.i]); return (
        <Dialogue lines={L} i={Math.min(dI, L.length - 1)} title={x.name} sub={brief.trial ? `Scramble · ${x.sub}` : `${brief.k === "flight" ? "Starfighter mission" : "Blade duel"} ${brief.i + 1} · ${x.sub}`} nextLabel={last ? "Launch" : "Continue"}
          onNext={() => (last ? (setKind(brief.k), launch(brief.k, brief.i, { trial: !!brief.trial })) : setDI(dI + 1))} onSkip={() => setScreen(brief.trial ? "home" : "map")}
          extra={last ? <div className="pn flat fade"><div className="sub" style={{ marginBottom: 6 }}>Star goals {got ? <Stars n={got} size={13} /> : null}</div>{rules.map((r, n) => <div key={n} className="row" style={{ fontSize: 15 }}><span><span style={{ color: C.am }}>{"★".repeat(n + 1)}</span> {r}</span></div>)}</div> : null} />); })()}

      {screen === "hangar" && (<Screen title="Hangar" sub="Ships, refits and credits" onBack={() => setScreen("home")} wide right={<span className="chip" style={{ color: C.am }}>{(prog.credits || 0).toLocaleString()} credits</span>}>
        <div className="g2" style={{ display: "grid", gridTemplateColumns: "minmax(220px,.8fr) 1.5fr", gap: 20 }}>
          <div style={{ display: "grid", gap: 8, alignContent: "start" }}>{SHIP_ORDER.map((id) => { const s = SHIPS[id], own = !!prog.ships[id]; return (<button key={id} className={"card" + (shipView === id ? " sel" : "")} onClick={() => setShipView(id)}><div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}><div><div className="disp" style={{ fontWeight: 700, fontSize: 14 }}>{s.name}</div><div className="dim" style={{ fontSize: 15 }}>{s.role}</div></div>{prog.ship === id ? <span className="chip" style={{ color: C.grn }}>Flying</span> : own ? <span className="chip" style={{ color: C.cy }}>Owned</span> : <span className="chip" style={{ color: C.am }}>{s.cost}</span>}</div></button>); })}
            <div className="pn flat" style={{ marginTop: 8 }}><div className="sub" style={{ marginBottom: 6 }}>Refit {prog.hangar || 0} / {HANGAR_MAX}</div><div style={{ display: "flex", gap: 4, marginBottom: 10 }}>{Array.from({ length: HANGAR_MAX }, (_, n) => <div key={n} style={{ flex: 1, height: 8, background: n < (prog.hangar || 0) ? C.am : "rgba(255,255,255,.14)", boxShadow: n < (prog.hangar || 0) ? `0 0 8px ${C.am}` : "none" }} />)}</div>
              <div className="dim" style={{ fontSize: 14, marginBottom: 8 }}>Fleet power <b style={{ color: C.am }}>{powerOf(prog)}</b> (stars {Math.min(6, 1 + Math.floor(sumStars(prog) / 4))} + refit {Math.min(HANGAR_MAX, prog.hangar || 0)}). Every refit adds hull, shield and damage to every ship.</div>
              {(prog.hangar || 0) < HANGAR_MAX ? (() => { const c = hangarCost(prog.hangar || 0), ok = (prog.credits || 0) >= c; return <button className="btn sm" disabled={!ok} onClick={() => setProg((p) => { const n = { ...p, credits: p.credits - c, hangar: (p.hangar || 0) + 1 }; save(n); return n; })}>Refit · {c.toLocaleString()}</button>; })() : <div style={{ color: C.am }}>Fully refitted.</div>}</div></div>
          {(() => { const s = SHIPS[shipView], own = !!prog.ships[shipView], mx = { hull: 170, shield: 150, speed: 90, turn: 1.4, missiles: 9, dmg: 1.4 }, rows = [["Hull", s.hull, mx.hull], ["Shield", s.shield, mx.shield], ["Speed", s.speed, mx.speed], ["Handling", s.turn, mx.turn], ["Firepower", s.dmg / s.cd, 1.3 / 0.085], ["Missiles", s.missiles, mx.missiles]]; return (
            <div className="pn" style={{ display: "grid", gap: 14 }}><div><img src={`/starbreak/thumbs/${s.id}.png`} alt="" style={{ float: "right", width: 170, height: 170, marginLeft: 12, objectFit: "contain" }} onError={(e) => { e.target.style.display = "none"; }} /><div className="sub" style={{ color: C.am }}>{s.role}</div><div className="wm" style={{ fontSize: 30, margin: "6px 0" }}>{s.name}</div><div style={{ fontSize: 18, lineHeight: 1.45 }} className="dim">{s.desc}</div></div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px 24px" }}>{rows.map(([n, v, m]) => <Bar key={n} label={n} right={n === "Handling" ? v.toFixed(2) + "x" : n === "Firepower" ? "" : Math.round(v)} v={v} max={m} w="100%" color={n === "Firepower" ? `linear-gradient(90deg,${C.amD},${C.am})` : undefined} seg={10} />)}</div>
              <div>{own ? (prog.ship === shipView ? <div style={{ color: C.grn, fontFamily: DISP, letterSpacing: ".15em" }}>CURRENTLY FLYING</div> : <button className="btn pri" onClick={() => setProg((p) => { const n = { ...p, ship: shipView }; save(n); return n; })}>Fly the {s.name}</button>) : <button className="btn pri" disabled={(prog.credits || 0) < s.cost} onClick={() => setProg((p) => { if ((p.credits || 0) < s.cost) return p; const n = { ...p, credits: p.credits - s.cost, ships: { ...p.ships, [shipView]: true }, ship: shipView }; save(n); return n; })}>{(prog.credits || 0) < s.cost ? `Need ${s.cost - (prog.credits || 0)} more credits` : `Buy · ${s.cost.toLocaleString()} credits`}</button>}</div>
              <div className="dim" style={{ fontSize: 14 }}>The Scramble always uses a stock Ember. Blade duels do not use a ship.</div></div>); })()}
        </div>
        <div style={{ marginTop: 14, display: "flex", gap: 10 }}><button className="btn" onClick={() => setScreen("armory")}>Rift Armory</button></div></Screen>)}

      {screen === "armory" && (<Screen title="Rift Armory" sub="Permanent starting upgrades for The Rift" onBack={() => setScreen("hangar")} wide right={<span className="chip" style={{ color: C.am }}>{(prog.credits || 0).toLocaleString()} credits</span>}>
        <div className="g2" style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>{ARMORY.map(([id, name, desc, max, base]) => { const lv = prog.rift.up[id] || 0, full = lv >= max, cost = armoryCost(base, lv), can = !full && (prog.credits || 0) >= cost; return (<div key={id} className="pn flat" style={{ borderColor: full ? C.am : undefined }}><div style={{ display: "flex", justifyContent: "space-between" }}><b className="disp" style={{ fontSize: 13 }}>{name}</b><span style={{ color: C.am }}>{lv} / {max}</span></div><div className="dim" style={{ fontSize: 16, margin: "4px 0 10px" }}>{desc}</div>
          <button className="btn sm" disabled={!can} onClick={() => setProg((p) => { const n = JSON.parse(JSON.stringify(p)), l = n.rift.up[id] || 0, c = armoryCost(base, l); if (l >= max || (n.credits || 0) < c) return p; n.credits -= c; n.rift.up[id] = l + 1; save(n); return n; })}>{full ? "Maxed" : `Buy · ${cost}`}</button></div>); })}</div></Screen>)}

      {(screen === "settings" || (screen === "play" && paused && sub === "settings")) && (<Screen title="Settings" onBack={() => (screen === "play" ? setSub(null) : setScreen("home"))}>
        <div className="tabs">{[["audio", "Audio"], ["play", "Controls"]].map(([k, n]) => <button key={k} className={"tab" + (stab === k ? " on" : "")} onClick={() => setStab(k)}>{n}</button>)}</div>
        {stab === "audio" && <><div className="opt"><div>Sound effects<small>Lasers, engines, explosions and menu sounds.</small></div><button className={"tog" + (set.sfx ? " on" : "")} onClick={() => updSet("sfx", !set.sfx)} aria-label="Sound effects" /></div><div className="opt"><div>Music<small>The score that plays during missions and duels.</small></div><button className={"tog" + (set.music ? " on" : "")} onClick={() => updSet("music", !set.music)} aria-label="Music" /></div><div className="opt"><div>Menu sound volume</div><input type="range" min="0" max="1" step="0.05" value={set.ui} onChange={(e) => updSet("ui", +e.target.value)} /></div></>}
        {stab === "play" && <><div className="opt"><div>Mouse sensitivity<small>How fast the ship turns with the mouse.</small></div><div><input type="range" min="0.4" max="2.4" step="0.1" value={set.sens} onChange={(e) => updSet("sens", +e.target.value)} /><div className="dim" style={{ textAlign: "right", fontSize: 14 }}>{set.sens.toFixed(1)}x</div></div></div><div className="opt"><div>Invert vertical aim<small>Push the mouse forward to dive.</small></div><button className={"tog" + (set.invert ? " on" : "")} onClick={() => updSet("invert", !set.invert)} aria-label="Invert Y" /></div></>}
        <div style={{ marginTop: 18 }}><button className="btn sm" onClick={() => { for (const [k, v] of Object.entries(defSet)) updSet(k, v); }}>Reset to defaults</button></div></Screen>)}

      {(screen === "help" || (screen === "play" && paused && sub === "controls")) && (<Screen title="Controls" sub="Keyboard and mouse" onBack={() => (screen === "play" ? setSub(null) : setScreen("home"))} wide>
        <div className="g2" style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "0 40px" }}>{KEYS.map(([g, rows]) => <div key={g} style={{ marginBottom: 14 }}><div className="sub" style={{ marginBottom: 6, color: C.am }}>{g}</div>{rows.map(([k, d]) => <div key={k + d} className="row" style={{ alignItems: "flex-start" }}><span style={{ lineHeight: 1.3 }}>{d}</span><span style={{ whiteSpace: "nowrap" }}><Keycap k={k} /></span></div>)}</div>)}</div></Screen>)}

      {playing && hud && hud.kind ? <Hud hud={hud} /> : null}
      {screen === "play" && !paused && !locked && hud && hud.phase !== "intro" ? <div className="pn flat" style={{ position: "absolute", bottom: 14, left: "50%", transform: "translateX(-50%)", pointerEvents: "none", fontSize: 15 }}>Click the game once to aim with your mouse. <span className="key">Esc</span> lets go.</div> : null}
      {screen === "play" && paused && !sub && (<div className="scr" style={{ zIndex: 8 }}><div style={{ width: "min(380px,100%)" }}><div className="wm" style={{ fontSize: 38 }}>Paused</div><div className="sub" style={{ margin: "8px 0 14px", color: C.dim }}>{hud && hud.title}</div>
        <button className="mi big" autoFocus onClick={resume}><i />Resume</button>
        <button className="mi" onClick={() => { const m = modeRef.current; launch(kind, m ? (m.mission ? MISSIONS.indexOf(m.mission) : DUELS.indexOf(m.duel)) : 0, { trial: trialRef.current, rift: !!(hud && hud.rift) }); }}><i />Restart</button>
        <button className="mi" onClick={() => setSub("controls")}><i />Controls</button><button className="mi" onClick={() => setSub("settings")}><i />Settings</button>
        <button className="mi" onClick={() => toMenu(hud && hud.rift ? "home" : trialRef.current ? "home" : "map")}><i />Quit to menu</button></div></div>)}

      {screen === "result" && result && (<div className="scr" style={{ zIndex: 8, background: "radial-gradient(ellipse at 50% 40%,rgba(3,8,18,.7),rgba(1,3,8,.93))" }}><div className="pn" style={{ width: "min(560px,100%)", textAlign: "center", padding: "24px 30px" }}>
        <div className="wm" style={{ fontSize: "clamp(26px,4vw,40px)" }}>{result.rift ? "Rift run over" : result.won ? (result.kind === "flight" ? "Mission complete" : "Victory") : result.kind === "flight" ? "Mission failed" : "Defeated"}</div>
        {result.rift ? <div className="dim" style={{ margin: "8px 0", fontSize: 18 }}>{result.newBest ? <b style={{ color: C.am }}>New best wave! </b> : null}Spend your credits in the Rift Armory, then go again.</div> : result.won ? <div style={{ margin: "8px 0 12px" }}><Stars n={result.stars} size={36} /></div> : <div className="dim" style={{ margin: "8px 0", fontSize: 18 }}>Shake it off and try again.</div>}
        <div style={{ textAlign: "left", maxWidth: 360, margin: "0 auto" }}>{result.lines.map(([a, b]) => <div className="row" key={a}><span className="dim">{a}</span><b>{b}</b></div>)}<div className="row"><span className="dim">Score</span><b style={{ color: C.am }}>{result.score.toLocaleString()}</b></div></div>
        <div style={{ marginTop: 10, color: C.cy, fontSize: 17 }}>+{result.credits} credits{result.rift ? " (rift run)" : result.trial && result.won ? " (scramble bonus)" : result.first ? " (first clear bonus)" : ""}</div>
        {result.story ? <p style={{ margin: "12px auto 0", maxWidth: 440, fontSize: 17, lineHeight: 1.45, fontStyle: "italic" }} className="dim">{result.story}</p> : null}
        <div style={{ display: "flex", gap: 10, justifyContent: "center", marginTop: 18, flexWrap: "wrap" }}>
          {result.epilogue ? <button className="btn pri" autoFocus onClick={() => setScreen("epilogue")}>The story continues</button> : result.epilogue2 ? <button className="btn pri" autoFocus onClick={() => setScreen("epilogue2")}>Finish the story</button> : null}
          <button className="btn" onClick={() => launch(result.kind, result.idx, { trial: result.trial, rift: result.rift })}>{result.rift ? "Go again" : "Try again"}</button>
          {result.rift ? <button className="btn pri" onClick={() => toMenu("armory")}>Rift Armory</button> : null}
          {result.won && !result.trial && !result.epilogue && !result.epilogue2 && (result.kind === "flight" ? result.idx + 1 < NF : result.idx + 1 < ND) ? <button className="btn pri" autoFocus onClick={() => { setBrief({ k: result.kind, i: result.idx + 1 }); setScreen("brief"); }}>Next mission</button> : null}
          <button className="btn" onClick={() => { setKind(result.kind); toMenu(result.rift || result.trial ? "home" : "map"); }}>{result.rift || result.trial ? "Menu" : "Campaign map"}</button></div></div></div>)}
    </div>
  );
}

// ---------- cockpit HUD ----------
function Hud({ hud }) {
  const base = { position: "absolute", inset: 0, pointerEvents: "none", fontFamily: DISP, color: C.txt };
  const big = hud.msg, bigStyle = { position: "absolute", top: "30%", left: 0, right: 0, textAlign: "center", fontSize: "clamp(32px,6vw,86px)", fontWeight: 800, color: C.am, textShadow: "0 0 30px rgba(255,179,71,.5),0 0 8px #000", letterSpacing: ".1em", textTransform: "uppercase" };
  const tip = hud.tip ? <div className="pn flat" style={{ position: "absolute", bottom: 26, left: "50%", transform: "translateX(-50%)", maxWidth: "62%", textAlign: "center", fontFamily: "'Rajdhani',sans-serif", fontSize: 18, fontWeight: 600 }}>{hud.tip}</div> : null;
  const hurt = hud.hurt > 0 ? <div style={{ position: "absolute", inset: 0, boxShadow: `inset 0 0 160px 36px rgba(255,60,40,${Math.min(0.7, hud.hurt * 1.7)})` }} /> : null;
  if (hud.kind === "flight") {
    const heatCol = hud.over ? C.red : "linear-gradient(90deg,#e0c030,#ff8a30)";
    return (<div style={base}>{hurt}
      <div style={{ position: "absolute", top: 14, left: 16, display: "grid", gap: 7 }}>
        <Bar v={hud.shield} max={hud.maxShield} color="linear-gradient(90deg,#2a8ae0,#8fe0ff)" w={250} h={11} label="Shield" right={Math.round(hud.shield)} seg={10} />
        <Bar v={hud.hull} max={hud.maxHull || 100} color={hud.hull / (hud.maxHull || 100) < 0.3 ? C.red : "linear-gradient(90deg,#c0682a,#ffb347)"} w={220} h={11} label="Hull" right={Math.round(hud.hull)} seg={10} />
        <Bar v={hud.heat * 100} max={100} color={heatCol} w={180} h={7} label={hud.over ? "OVERHEAT" : "Lasers"} />
      </div>
      <div style={{ position: "absolute", top: 14, left: "50%", transform: "translateX(-50%)", textAlign: "center", minWidth: 320 }}>
        <div className="sub" style={{ color: C.dim }}>{hud.rift ? `The Rift · wave ${hud.rift.wave} · ${hud.kills} kills` : hud.title} · {fmtT(hud.time)}</div>
        {hud.obj ? <div className="pn flat" style={{ marginTop: 6, display: "inline-block", fontFamily: "'Rajdhani',sans-serif", fontSize: 17, fontWeight: 700, padding: "5px 16px" }}>{hud.obj}</div> : null}
        {hud.boss ? <div style={{ margin: "8px auto 0", width: 380 }}><Bar v={hud.boss.hp} max={hud.boss.max} color="linear-gradient(90deg,#8a1a1a,#ff5a4a)" w="100%" h={12} label={hud.boss.name} right={Math.round((hud.boss.hp / hud.boss.max) * 100) + "%"} /></div> : null}
        {hud.ark ? <div style={{ margin: "8px auto 0", width: 320 }}><Bar v={hud.ark.hp} max={hud.ark.max} color="linear-gradient(90deg,#2aa860,#6fffa0)" w="100%" h={10} label="The Ark" right={Math.round((hud.ark.hp / hud.ark.max) * 100) + "%"} /></div> : null}
      </div>
      <div style={{ position: "absolute", left: "50%", top: "50%", width: 40, height: 40, marginLeft: -20, marginTop: -20 }}>
        <svg width="40" height="40" viewBox="0 0 40 40"><circle cx="20" cy="20" r="14" fill="none" stroke={hud.lockT >= 1 ? C.red : "rgba(95,212,255,.85)"} strokeWidth="1.6" strokeDasharray="6 5" style={{ filter: hud.lockT >= 1 ? `drop-shadow(0 0 6px ${C.red})` : "none" }} /><circle cx="20" cy="20" r="1.8" fill="#fff" /><path d="M20 1v7M20 32v7M1 20h7M32 20h7" stroke="rgba(95,212,255,.8)" strokeWidth="1.4" /></svg>
        {hud.lockT > 0 && hud.lockT < 1 ? <div style={{ position: "absolute", inset: -10 + (1 - hud.lockT) * 12, border: `1px solid ${C.am}`, borderRadius: 40, opacity: 0.85 }} /> : null}</div>
      {hud.marks.map((m, i) => m.on ? (<div key={i} style={{ position: "absolute", left: `${m.x}%`, top: `${m.y}%`, width: m.t === "e" ? 30 : 36, height: m.t === "e" ? 30 : 36, border: `1.5px solid ${m.t === "e" ? (m.lock ? C.red : "rgba(255,90,74,.8)") : m.t === "f" ? C.grn : m.t === "p" ? "#ffd35a" : C.am}`, borderRadius: m.t === "e" ? 2 : 18, boxShadow: m.lock ? `0 0 12px ${C.red}` : "none", transform: m.t === "e" ? "translate(-50%,-50%) rotate(45deg)" : "translate(-50%,-50%)" }}><span style={{ position: "absolute", top: "130%", left: "50%", transform: m.t === "e" ? "translateX(-50%) rotate(-45deg)" : "translateX(-50%)", fontSize: 10, whiteSpace: "nowrap", textShadow: "0 1px 3px #000", color: C.txt }}>{m.d}m</span></div>) : null)}
      {hud.radar.length || !hud.trench ? <div style={{ position: "absolute", right: 18, bottom: 18, width: 120, height: 120, borderRadius: 60, background: "radial-gradient(circle,rgba(6,24,44,.85),rgba(4,12,24,.75))", border: "1px solid rgba(95,212,255,.5)", boxShadow: "0 0 16px rgba(95,212,255,.25)" }}><div style={{ position: "absolute", inset: 30, border: "1px solid rgba(95,212,255,.2)", borderRadius: "50%" }} /><div style={{ position: "absolute", left: 59, top: 59, width: 3, height: 3, background: C.cy }} />{hud.radar.map((r, i) => <div key={i} style={{ position: "absolute", left: 60 + r.x * 1.1, top: 60 + r.y * 1.1, width: 6, height: 6, marginLeft: -3, marginTop: -3, background: r.up ? "#ff6a5a" : "#ffa090", borderRadius: r.up ? 3 : 1 }} />)}</div> : null}
      <div style={{ position: "absolute", left: 16, bottom: 16 }} className="pn flat"><div style={{ display: "flex", alignItems: "baseline", gap: 8 }}><span style={{ fontSize: 26, fontWeight: 800 }}>{Math.round(hud.speed * 3.6)}</span><span className="dim" style={{ fontSize: 11 }}>km/h</span><span style={{ marginLeft: 14, fontSize: 12, color: C.dim }}>Missiles</span><span style={{ fontSize: 20, fontWeight: 800, color: C.am }}>{hud.missiles}</span></div><div style={{ marginTop: 6 }}><Bar v={hud.boost} max={100} color="linear-gradient(90deg,#3aa6ff,#9fe8ff)" w={170} h={7} label="Boost" /></div></div>
      {hud.rift && hud.rift.perks.length > 0 ? <div className="pn flat" style={{ position: "absolute", right: 16, top: 14, maxWidth: 210, fontFamily: "'Rajdhani',sans-serif", fontSize: 14, lineHeight: 1.5, fontWeight: 600, color: C.dim }}>{hud.rift.perks.join(" · ")}</div> : null}
      {hud.rift && hud.rift.draft ? (<div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 16, background: "rgba(2,4,10,.5)" }}>
        <div className="wm am" style={{ fontSize: 30 }}>Wave cleared. Pick a perk</div>
        <div style={{ display: "flex", gap: 14, flexWrap: "wrap", justifyContent: "center", padding: "0 12px" }}>{hud.rift.draft.map((c, i) => (<div key={i} className={"pn" + (c.rare ? "" : " am")} style={{ width: 210, borderColor: c.rare ? "#ff7ad9" : undefined, boxShadow: c.rare ? "0 0 22px -6px #ff7ad9" : "none" }}><div style={{ fontSize: 28, fontWeight: 800, color: C.cy }}>{i + 1}</div><div style={{ fontSize: 15, fontWeight: 700, margin: "4px 0 8px", color: c.rare ? "#ff9ae3" : "#fff", letterSpacing: ".1em", textTransform: "uppercase" }}>{c.name}</div><div style={{ fontFamily: "'Rajdhani',sans-serif", fontSize: 17, lineHeight: 1.35, fontWeight: 600 }}>{c.desc}</div><div className="dim" style={{ fontFamily: "'Rajdhani',sans-serif", fontSize: 13, marginTop: 8 }}>{c.n > 0 ? `You have ${c.n} · ` : ""}max {c.max}</div></div>))}</div>
        <div className="dim" style={{ fontFamily: "'Rajdhani',sans-serif", fontSize: 16 }}>Press <span className="key">1</span> <span className="key">2</span> <span className="key">3</span>{hud.rift.draft.length > 3 ? <> <span className="key">4</span></> : null} to choose{hud.rift.rerolls > 0 ? <> · <span className="key">R</span> to re-roll ({hud.rift.rerolls} left)</> : null}. You can keep flying while you decide.</div></div>) : null}
      {hud.toast ? <div style={{ position: "absolute", top: "20%", left: 0, right: 0, textAlign: "center", fontSize: 24, fontWeight: 800, color: C.am, textShadow: "0 0 20px rgba(0,0,0,.9)", letterSpacing: ".1em", textTransform: "uppercase" }}>{hud.toast}</div> : null}
      {big ? <div style={bigStyle}>{big}</div> : null}{tip}
    </div>);
  }
  return (<div style={base}>{hurt}
    <div style={{ position: "absolute", top: 14, left: 16, display: "grid", gap: 8 }}>
      <Bar v={hud.hp} max={hud.maxHp} color="linear-gradient(90deg,#c0302a,#ff6a5a)" w={270} h={14} label="Vitality" right={Math.ceil(hud.hp)} seg={10} />
      <Bar v={hud.force} max={100} color="linear-gradient(90deg,#2a8ae0,#8fe0ff)" w={220} h={9} label="Force" />
    </div>
    <div style={{ position: "absolute", top: 14, left: "50%", transform: "translateX(-50%)", textAlign: "center", minWidth: 320 }}>
      <div className="sub" style={{ color: C.dim }}>{hud.title} · {hud.sub} · {fmtT(hud.time)}</div>
      {hud.target ? <div style={{ margin: "8px auto 0", width: 320 }}><Bar v={hud.target.hp} max={hud.target.max} color="linear-gradient(90deg,#8a2a2a,#e0584a)" w="100%" h={11} label={hud.target.name + (hud.target.guard ? " · guarding" : "")} /></div> : null}
    </div>
    <div style={{ position: "absolute", left: "50%", top: "50%", width: 6, height: 6, marginLeft: -3, marginTop: -3, borderRadius: 3, background: "rgba(255,255,255,.7)", boxShadow: "0 0 8px rgba(95,212,255,.8)" }} />
    <div style={{ position: "absolute", bottom: 16, left: "50%", transform: "translateX(-50%)", display: "flex", gap: 8 }}>
      {[["LMB", "Swing", true], ["RMB", "Guard", hud.force > 0], ["E", "Push", hud.pushCd <= 0 && hud.force >= 30], ["Space", "Roll", true]].map(([k, n, ok]) => <div key={k} style={{ width: 70, textAlign: "center", opacity: ok ? 1 : 0.4 }}><div className="key" style={{ display: "block", height: 38, lineHeight: "34px", fontSize: 13, borderColor: ok ? C.cy : "#556", color: ok ? C.cy : "#778" }}>{k}</div><div className="dim" style={{ fontSize: 11, marginTop: 3, letterSpacing: ".14em", textTransform: "uppercase" }}>{n}</div></div>)}
    </div>
    {hud.toast ? <div style={{ position: "absolute", top: "22%", left: 0, right: 0, textAlign: "center", fontSize: 28, fontWeight: 800, color: C.am, textShadow: "0 0 20px rgba(0,0,0,.9)", letterSpacing: ".1em", textTransform: "uppercase" }}>{hud.toast}</div> : null}
    {big ? <div style={{ ...bigStyle, color: "#fff" }}>{big}</div> : null}{tip}
  </div>);
}
