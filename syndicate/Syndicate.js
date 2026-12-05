"use client";
import { useEffect, useRef, useState, useCallback } from "react";
import { useStage, stageBoxStyle } from "@/games/FullscreenStage";
import { Game } from "./engine/game";
import { loadSave, writeSave, totalScore, PARTS, PART_PRICE, TUNE_KEYS } from "./engine/save";
import { RIVALS, rivalByRank, progress, dealCards, bodyName, specFor } from "./engine/ladder";
import { carLabel } from "./engine/art";
import { EVENTS, RIVAL_EVENTS } from "./engine/modes";
import { fmtTime, fmtMoney } from "./engine/util";

// HEATLINE: free 3D open-world street racing and police pursuit game. The engine lives in ./engine; this file is the menus around it.
const HEAT = "linear-gradient(90deg,#ffb02e,#ff4d2e)", AMBER = "#ffb02e", RED = "#ff4d2e", STEEL = "#5aa9ff", GREEN = "#5dffa0", DIM = "rgba(226,232,244,0.6)";
const SWATCH = ["#1b3ea8", "#d6191f", "#f0b323", "#111317", "#e9eaec", "#1e8a5a", "#7a2fa8", "#e8651a", "#c7357d", "#13a3a3", "#5a6a2a", "#8a8f99"];
const FIN = ["gloss", "metallic", "pearl", "matte"];
const TIPS = ["Hide from the police: break line of sight, then stay out of sight to escape.", "Bounty is lost if you get busted. Cash it in by escaping.", "Nitrous recharges when you drift, draft and near-miss traffic.", "Speedbreaker slows time when the bar is full. Press Q.", "Win a Pink Slip card and you keep the rival's car.", "Race wins come from side events. Bounty comes from pursuits."];
const ICON = { flame: "M12 2c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3-1-4 0-7 1-10z", flag: "M5 3v18M5 4h12l-2 4 2 4H5", bolt: "M13 2 4 14h7l-1 8 9-12h-7z", clock: "M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM12 8v4l3 2", wrench: "M14 4a4 4 0 0 0-4 5L4 15l3 3 6-6a4 4 0 0 0 5-4l-3 2-2-2z", gear: "M12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6zM12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M5.6 18.4l2.1-2.1M16.3 7.7l2.1-2.1", list: "M5 6h14M5 12h14M5 18h14", road: "M8 3 5 21M16 3l3 18M12 4v3M12 10v4M12 17v3", file: "M7 3h8l4 4v14H7zM15 3v4h4M10 12h6M10 16h6", exit: "M10 4H5v16h5M14 8l4 4-4 4M18 12H9" };
const Ico = ({ n, s = 20, c = "currentColor" }) => <svg width={s} height={s} viewBox="0 0 24 24" fill="none" stroke={c} strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" style={{ flex: "none" }}><path d={ICON[n]} /></svg>;
const TYPEICO = { circuit: "flag", sprint: "road", drag: "bolt", toll: "clock", trap: "bolt" };

const CSS = `
.hl{--cut:12px;font-family:Bahnschrift,'Segoe UI Variable Display','Segoe UI',system-ui,sans-serif;color:#eef2fa;letter-spacing:.2px}
.hl *{box-sizing:border-box}
.hl .pn{background:linear-gradient(160deg,rgba(18,22,31,.9),rgba(9,11,16,.92));clip-path:polygon(0 0,calc(100% - var(--cut)) 0,100% var(--cut),100% 100%,var(--cut) 100%,0 calc(100% - var(--cut)));position:relative}
.hl .pn::before{content:"";position:absolute;left:0;top:0;bottom:var(--cut);width:3px;background:${HEAT}}
.hl .wm{font-style:italic;font-weight:800;letter-spacing:3px;background:${HEAT};-webkit-background-clip:text;background-clip:text;color:transparent;line-height:.95}
.hl .btn{font:inherit;font-weight:700;font-size:15px;color:#eef2fa;background:rgba(255,255,255,.07);border:0;padding:11px 20px;cursor:pointer;clip-path:polygon(0 0,calc(100% - 9px) 0,100% 9px,100% 100%,9px 100%,0 calc(100% - 9px));transition:background .15s,transform .15s;text-align:left;display:inline-flex;align-items:center;gap:10px}
.hl .btn:hover:not(:disabled){background:rgba(255,255,255,.16);transform:translateX(3px)}
.hl .btn.pri{background:${HEAT};color:#190b02}.hl .btn.pri:hover:not(:disabled){filter:brightness(1.12)}
.hl .btn.sm{padding:6px 12px;font-size:13px}.hl .btn.on{background:rgba(90,169,255,.28);box-shadow:inset 0 -2px 0 ${STEEL}}
.hl .btn:disabled{opacity:.38;cursor:not-allowed}.hl .btn:focus-visible,.hl .card:focus-visible{outline:2px solid ${STEEL};outline-offset:2px}
.hl .mi{font:inherit;display:flex;align-items:center;gap:14px;background:none;border:0;color:#eef2fa;padding:9px 18px 9px 14px;font-size:20px;font-weight:700;font-style:italic;cursor:pointer;border-left:3px solid transparent;text-align:left;width:100%;transition:all .15s;text-shadow:0 2px 10px rgba(0,0,0,.7)}
.hl .mi:hover,.hl .mi:focus-visible{background:linear-gradient(90deg,rgba(255,138,46,.28),transparent);border-left-color:${AMBER};padding-left:24px;outline:0}
.hl .mi.big{font-size:26px;color:${AMBER}}
.hl .lbl{font-size:12px;letter-spacing:2.5px;color:${DIM};text-transform:uppercase}
.hl .num{font-variant-numeric:tabular-nums;font-weight:800}
.hl .meter{height:7px;background:rgba(255,255,255,.12);overflow:hidden;transform:skewX(-20deg)}.hl .meter i{display:block;height:100%;background:${HEAT};transition:width .3s}
.hl .row{display:flex;justify-content:space-between;gap:20px;padding:6px 0;border-bottom:1px solid rgba(255,255,255,.07);font-size:14px}
.hl .key{display:inline-block;min-width:26px;padding:2px 8px;margin:0 3px 0 0;background:#262c3b;border-bottom:3px solid #0a0c12;border-radius:5px;font-size:12px;font-weight:700;text-align:center}
.hl .card{border:0;font:inherit;color:inherit;background:rgba(255,255,255,.05);cursor:pointer;text-align:left;padding:12px 14px;display:block;width:100%;transition:background .15s}
.hl .card:hover{background:rgba(255,255,255,.1)}.hl .card.sel{background:rgba(255,176,46,.14);box-shadow:inset 3px 0 0 ${AMBER}}
.hl .scr{position:absolute;inset:0;display:flex;padding:3.5%;background:linear-gradient(90deg,rgba(4,5,9,.92),rgba(4,5,9,.55));animation:hlin .25s ease-out}
@keyframes hlin{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.hl .flip{perspective:900px;height:150px}.hl .flip>div{position:relative;width:100%;height:100%;transition:transform .55s cubic-bezier(.3,1.3,.5,1);transform-style:preserve-3d}.hl .flip.up>div{transform:rotateY(180deg)}
.hl .face{position:absolute;inset:0;backface-visibility:hidden;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:10px;font-weight:700}
.hl .back{transform:rotateY(180deg);background:rgba(255,176,46,.16);box-shadow:inset 0 0 0 2px ${AMBER}}
.hl .front{background:repeating-linear-gradient(135deg,#171c28,#171c28 10px,#1e2432 10px,#1e2432 20px);box-shadow:inset 0 0 0 1px rgba(255,255,255,.18)}
.hl .busted{background:linear-gradient(160deg,rgba(40,8,8,.94),rgba(14,5,6,.95))}.hl .busted::before{background:linear-gradient(#ff4d2e,#a30f1a)}
.hl ::-webkit-scrollbar{width:8px}.hl ::-webkit-scrollbar-thumb{background:rgba(255,255,255,.2)}
@media(max-width:820px){.hl .grid2{grid-template-columns:1fr!important}}
@media(prefers-reduced-motion:reduce){.hl *{transition:none!important;animation:none!important}}
`;

const evFor = (rival) => { const l = RIVAL_EVENTS[rival.event]; return l[rival.rank % l.length]; };
const ordinal = (n) => (["1st", "2nd", "3rd", "4th", "5th", "6th"][n - 1] || n + "th");
const Meter = ({ v, max, w }) => <div className="meter" style={{ width: w || "100%" }}><i style={{ width: `${Math.max(0, Math.min(1, v / max)) * 100}%` }} /></div>;
const Row = ({ k, v }) => <div className="row"><span style={{ color: DIM }}>{k}</span><b className="num">{v}</b></div>;
const Screen = ({ title, sub, onBack, children, wide, center, cls = "" }) => (<div className="scr" style={{ alignItems: "center", justifyContent: center ? "center" : "flex-start" }}><div className={"pn " + cls} style={{ width: `min(${wide ? 1120 : 780}px,100%)`, maxHeight: "100%", overflow: "auto", padding: "22px 26px 26px 30px" }}>
  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 16, gap: 12 }}><div><div className="wm" style={{ fontSize: 30 }}>{title}</div>{sub && <div className="lbl" style={{ marginTop: 6 }}>{sub}</div>}</div>{onBack && <button className="btn sm" onClick={onBack}>Back <span className="key" style={{ margin: 0 }}>Esc</span></button>}</div>{children}</div></div>);

export default function Syndicate({ onFinish, accentColor = AMBER }) {
  const stage = useStage(), mount = useRef(null), gameRef = useRef(null), saveRef = useRef(null), screenRef = useRef("loading");
  const [screen, setScreenS] = useState("loading"), [load, setLoad] = useState({ p: 0, t: "Starting" }), [fail, setFail] = useState(null), [, bump] = useState(0), [data, setData] = useState(null), [cards, setCards] = useState(null), [busy, setBusy] = useState(null), [tip] = useState(() => TIPS[Math.floor(Math.random() * TIPS.length)]);
  const setScreen = useCallback((s) => { screenRef.current = s; setScreenS(s); }, []);
  const g = gameRef.current, sv = saveRef.current, refresh = () => bump((n) => n + 1);
  useEffect(() => {
    let dead = false, game = null;
    try { const c = document.createElement("canvas"); if (!(c.getContext("webgl2") || c.getContext("webgl"))) throw new Error("WebGL is not available in this browser."); } catch (e) { setFail(e.message); return; }
    const save = loadSave(); saveRef.current = save;
    game = new Game(mount.current, { save, onSave: () => {} }); gameRef.current = game; if (typeof window !== "undefined" && window.__QA_UNLOCK) window.__hl = { game, setScreen: (x) => setScreen(x) };
    game.bus.on("pause", () => { const s = screenRef.current; if (s === "play") { game.paused = true; setScreen("pause"); } else if (s === "pause") { game.paused = false; setScreen("play"); } });
    game.bus.on("raceResult", (res) => { setData(res); setTimeout(() => { if (!dead) { game.paused = true; setScreen("result"); } }, 2600); });
    game.bus.on("busted", (b) => { setData(b); setTimeout(() => { if (!dead) setScreen("busted"); }, 1400); });
    game.init((p, t) => !dead && setLoad({ p, t })).then(() => { if (!dead) { setScreen("hub"); refresh(); } }).catch((e) => { console.error(e); setFail(String((e && e.message) || e)); });
    return () => { dead = true; try { game.dispose(); } catch (e) {} };
  }, []);
  useEffect(() => { const k = (e) => { if (e.code !== "Escape") return; const s = screenRef.current; if (["ladder", "events", "garage", "rap"].includes(s)) setScreen("hub"); else if (s === "settings") setScreen(gameRef.current && gameRef.current.mode === "menu" ? "hub" : "pause"); }; window.addEventListener("keydown", k); return () => window.removeEventListener("keydown", k); }, []);
  const save = () => { if (!saveRef.current) return; writeSave(saveRef.current); refresh(); };
  const play = (fn) => { fn(); g.paused = false; setScreen("play"); stage.enter && !stage.isFull && stage.enter(); };
  const launch = async (evId, rank, challenge) => { setBusy("Warming up the rival's car"); try { await g.prepRace(rank); } catch (e) {} setBusy(null); play(() => g.startRace(evId, rank, challenge)); };
  const exitGame = () => { if (saveRef.current) { writeSave(saveRef.current); onFinish && onFinish(totalScore(saveRef.current)); } };
  if (fail) return (<div className="text-center max-w-md mx-auto p-6"><p className="font-pixel text-xs mb-3" style={{ color: accentColor }}>HEATLINE</p><p className="text-textDim text-sm">This game needs 3D graphics (WebGL) and a laptop or desktop. {fail}</p></div>);
  const rival = sv && rivalByRank(sv.rival), done = sv && sv.rival < 1, pr = sv && rival && progress(sv, rival);
  const closeToHub = () => { if (g) { g.paused = false; g.toMenu(); } setScreen("hub"); };
  const back = () => setScreen("hub");

  return (
    <div className="hl" style={stageBoxStyle(stage.isFull, { background: "#05060a", overflow: "hidden", borderRadius: stage.isFull ? 0 : 12, userSelect: "none", position: "relative" })}>
      <style>{CSS}</style>
      <div ref={mount} style={{ position: "absolute", inset: 0 }} />
      {screen === "loading" && (<div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", background: "radial-gradient(ellipse at 50% 55%,#3a1c0e 0%,#0a0b10 70%)" }}>
        <div className="wm" style={{ fontSize: "clamp(48px,11vw,110px)", paddingRight: 24 }}>HEATLINE</div><div className="lbl" style={{ margin: "10px 0 30px" }}>Open-world street racing</div>
        <div style={{ width: "min(360px,70%)" }}><Meter v={load.p} max={1} /></div><div style={{ marginTop: 14, color: DIM, fontSize: 14 }}>{load.t}...</div><div style={{ marginTop: 34, maxWidth: 420, textAlign: "center", color: "rgba(226,232,244,.45)", fontSize: 13, padding: "0 16px" }}>{tip}</div></div>)}
      {screen !== "loading" && screen !== "play" && (<div style={{ position: "absolute", top: 12, right: 12, zIndex: 5 }}><button className="btn sm" onClick={() => (stage.isFull ? stage.exit() : stage.enter())}>{stage.isFull ? "Exit full screen" : "Full screen"}</button></div>)}
      {busy && (<div style={{ position: "absolute", inset: 0, zIndex: 9, display: "flex", alignItems: "center", justifyContent: "center", background: "rgba(4,5,9,.7)" }}><div className="pn" style={{ padding: "20px 30px" }}><div className="wm" style={{ fontSize: 24 }}>GRID UP</div><div style={{ color: DIM, marginTop: 6 }}>{busy}...</div></div></div>)}

      {screen === "hub" && sv && (<div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", justifyContent: "space-between", padding: "3% 4%", background: "linear-gradient(90deg,rgba(4,5,9,.92) 0%,rgba(4,5,9,.4) 42%,rgba(4,5,9,0) 70%),linear-gradient(0deg,rgba(4,5,9,.7),transparent 30%)" }}>
        <div style={{ display: "flex", gap: 10, flexWrap: "wrap", maxWidth: "70%" }}>
          {[["Cash", fmtMoney(sv.cash), GREEN], ["Bounty", fmtMoney(sv.stats.bounty), AMBER], ["Strikes", sv.stats.strikes + " / 3", sv.stats.strikes > 1 ? RED : "#eef2fa"], ["Wins", sv.stats.raceWins, STEEL]].map(([k, v, c]) => <div key={k} className="pn" style={{ padding: "7px 16px 7px 18px", "--cut": "8px" }}><div className="lbl" style={{ fontSize: 10 }}>{k}</div><div className="num" style={{ fontSize: 20, color: c }}>{v}</div></div>)}</div>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", gap: 16, flexWrap: "wrap" }}>
          <div style={{ width: "min(460px,100%)" }}>
            <div className="wm" style={{ fontSize: "clamp(40px,6.2vw,72px)", marginBottom: 4, paddingRight: 18, whiteSpace: "nowrap" }}>HEATLINE</div><div className="lbl" style={{ marginBottom: 14 }}>The Top 15 Syndicate</div>
            <button className="mi big" autoFocus onClick={() => play(() => g.startRoam(sv.seen ? undefined : g.spawnPt))}><Ico n="flame" s={26} />{sv.seen ? "Hit the streets" : "Start: hit the streets"}</button>
            <button className="mi" onClick={() => setScreen("ladder")}><Ico n="list" />Top 15 ladder</button><button className="mi" onClick={() => setScreen("events")}><Ico n="flag" />Side events</button><button className="mi" onClick={() => setScreen("garage")}><Ico n="wrench" />Garage</button><button className="mi" onClick={() => setScreen("rap")}><Ico n="file" />Rap sheet</button><button className="mi" onClick={() => setScreen("settings")}><Ico n="gear" />Settings and controls</button><button className="mi" onClick={exitGame}><Ico n="exit" />Exit game</button></div>
          {rival && !done ? (<div className="pn" style={{ width: "min(330px,100%)", padding: "14px 18px 16px 22px" }}><div className="lbl">Next target</div><div style={{ fontSize: 22, fontWeight: 800, fontStyle: "italic" }}>#{rival.rank} {rival.name}</div><div style={{ color: DIM, fontSize: 13, marginBottom: 10 }}>{rival.territory} · {carLabel(rival.body, rival.rank)}</div>
            <div style={{ fontSize: 12, display: "grid", gap: 6 }}><div style={{ display: "flex", justifyContent: "space-between" }}><span>Race wins</span><b className="num">{pr.wins.have}/{pr.wins.need}</b></div><Meter v={pr.wins.have} max={pr.wins.need} /><div style={{ display: "flex", justifyContent: "space-between" }}><span>Bounty</span><b className="num">{fmtMoney(pr.bounty.have)}</b></div><Meter v={pr.bounty.have} max={pr.bounty.need} /></div>
            <div style={{ marginTop: 10, color: pr.ready ? GREEN : DIM, fontSize: 13, fontWeight: 700 }}>{pr.ready ? "Ready to challenge" : "Not ready yet"}</div></div>) : <div className="pn" style={{ padding: "14px 22px" }}><div className="wm" style={{ fontSize: 24 }}>TOP OF THE LINE</div></div>}
        </div></div>)}

      {screen === "ladder" && sv && <Ladder sv={sv} done={done} onBack={back} onChallenge={(r) => launch(evFor(r), r.rank, true)} />}
      {screen === "events" && sv && (<Screen title="SIDE EVENTS" sub="Practice runs · wins count toward the ladder · best times are saved" onBack={back} wide><div className="grid2" style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
        {Object.values(EVENTS).map((e) => (<div key={e.id} className="card" style={{ cursor: "default", display: "flex", gap: 14, alignItems: "center" }}><div style={{ color: AMBER }}><Ico n={TYPEICO[e.type] || "flag"} s={30} /></div><div style={{ flex: 1, minWidth: 0 }}><div style={{ fontWeight: 800, fontSize: 17, fontStyle: "italic" }}>{e.name}</div><div style={{ color: DIM, fontSize: 13 }}>{e.desc}</div><div className="lbl" style={{ fontSize: 11, marginTop: 4 }}>{e.type}{e.laps ? " · " + e.laps + " laps" : ""}{sv.best[e.id] ? " · best " + fmtTime(sv.best[e.id]) : ""}</div></div><button className="btn pri sm" onClick={() => launch(e.id, (done ? RIVALS[RIVALS.length - 1] : rival).rank, false)}>Race</button></div>))}</div></Screen>)}
      {screen === "garage" && sv && <Garage sv={sv} g={g} save={save} onBack={back} />}
      {screen === "rap" && sv && (<Screen title="RAP SHEET" sub="Your record across the city" onBack={back}><div className="grid2" style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 30 }}><div>
        <Row k="Pursuits started" v={sv.stats.pursuits} /><Row k="Pursuits escaped" v={sv.stats.evaded} /><Row k="Times busted" v={sv.stats.busts} /><Row k="Strikes (3 = impound)" v={sv.stats.strikes + " / 3"} /><Row k="Longest pursuit" v={fmtTime(sv.stats.longestPursuit)} /><Row k="Total bounty" v={fmtMoney(sv.stats.bounty)} /><Row k="Cost to the state" v={fmtMoney(sv.stats.costToState)} /></div><div>
        <Row k="Cop cars wrecked" v={Math.floor(sv.stats.copsTagged)} /><Row k="Paint traded with cops" v={Math.floor(sv.stats.tradePaint)} /><Row k="Pursuit breakers" v={sv.stats.breakers} /><Row k="Near misses" v={sv.stats.nearMisses} /><Row k="Race wins" v={sv.stats.raceWins} /><Row k="Top speed" v={Math.round(sv.stats.topSpeed) + " km/h"} /><Row k="Best radar" v={Math.round(sv.stats.radarMax) + " km/h"} /><Row k="Distance driven" v={(sv.stats.distance / 1000).toFixed(1) + " km"} /></div></div>
        <p style={{ color: DIM, fontSize: 13 }}>Passes: {sv.passes.jail} get-out-of-jail, {sv.passes.impound} impound.</p></Screen>)}
      {screen === "settings" && sv && <Settings sv={sv} g={g} save={save} onBack={() => setScreen(g && g.mode === "menu" ? "hub" : "pause")} />}
      {screen === "pause" && sv && (<Screen title="PAUSED" sub="Heatline" center><div style={{ display: "flex", flexDirection: "column", gap: 8, width: 320 }}>
        <button className="btn pri" onClick={() => { g.paused = false; setScreen("play"); }}>Resume</button>
        {g.mode === "race" && <button className="btn" onClick={() => { const r = g.race; g.paused = false; launch(r.ev.id, r.rival.rank, r.challenge); }}>Restart event</button>}
        {g.mode === "race" && <button className="btn" onClick={() => { g.paused = false; g.abortRace(); setScreen("play"); }}>Quit event, back to the streets</button>}
        <button className="btn" onClick={() => setScreen("settings")}>Settings and controls</button><button className="btn" onClick={closeToHub}>Safehouse (menu)</button><button className="btn" onClick={exitGame}>Exit game</button></div></Screen>)}
      {screen === "result" && data && sv && (<Result res={data} sv={sv} g={g} save={save} cards={cards} setCards={setCards} onDone={(again) => { setCards(null); if (again) { g.paused = false; const r = g.race; launch(r.ev.id, r.rival.rank, r.challenge); } else { g.endRace(true); g.paused = false; setScreen("play"); } }} onHub={() => { setCards(null); g.endRace(false); setScreen("hub"); }} />)}
      {screen === "busted" && data && sv && (<Screen title="BUSTED" sub={"Boxed in after " + fmtTime(data.time) + " at Heat " + data.heat} center cls="busted"><div style={{ width: 420, maxWidth: "100%" }}><Row k="Fine paid" v={fmtMoney(data.fine)} /><Row k="Strikes" v={data.strikes + " / 3"} />{data.impounded && <p style={{ color: "#ff8a7a" }}>Third strike: your car was impounded.{sv.garage.owned.length > 0 ? " You are back in your starter car." : ""}</p>}<p style={{ color: DIM, fontSize: 13 }}>Pursuit bounty is lost when you are busted. Break line of sight and hide to escape instead.</p><button className="btn pri" onClick={() => { g.afterBusted(); setScreen("play"); }}>Back to the streets</button></div></Screen>)}
    </div>
  );
}

function Ladder({ sv, done, onBack, onChallenge }) {
  const [sel, setSel] = useState(done ? 1 : sv.rival), r = rivalByRank(sel), pr = progress(sv, r), beaten = sv.beaten.includes(r.rank), cur = r.rank === sv.rival;
  return (<Screen title="THE TOP 15" sub="Beat them from #15 up to #1" onBack={onBack} wide><div className="grid2" style={{ display: "grid", gridTemplateColumns: "minmax(260px,1fr) 1.2fr", gap: 22 }}>
    <div style={{ display: "grid", gap: 4, maxHeight: "62vh", overflow: "auto", alignContent: "start" }}>{RIVALS.map((x) => { const b = sv.beaten.includes(x.rank), c = x.rank === sv.rival; return (<button key={x.rank} className={"card" + (sel === x.rank ? " sel" : "")} style={{ opacity: !b && !c ? 0.6 : 1, display: "flex", alignItems: "center", gap: 12, padding: "8px 12px" }} onClick={() => setSel(x.rank)}><span className="num wm" style={{ fontSize: 24, width: 62, paddingRight: 8 }}>#{x.rank}</span><span style={{ flex: 1, fontWeight: 700 }}>{x.name}</span><span style={{ fontSize: 12, color: b ? GREEN : c ? AMBER : DIM }}>{b ? "Beaten" : c ? "Next" : "Locked"}</span></button>); })}</div>
    <div className="pn" style={{ padding: "18px 22px 20px 26px", "--cut": "10px" }}>
      <div className="lbl">{r.territory}</div><div className="wm" style={{ fontSize: 34, margin: "4px 0 6px", paddingRight: 8 }}>{r.name.toUpperCase()}</div><div style={{ color: DIM, fontSize: 14, marginBottom: 14 }}>{carLabel(r.body, r.rank)} · {EVENTS[evFor(r)].name} · reward {fmtMoney(r.reward)}</div>
      {cur && !done ? (<><div style={{ display: "grid", gap: 10 }}>
        <div><div className="row" style={{ border: 0 }}><span>Race wins</span><b className="num">{pr.wins.have} / {pr.wins.need}</b></div><Meter v={pr.wins.have} max={pr.wins.need} /></div>
        <div><div className="row" style={{ border: 0 }}><span>Bounty</span><b className="num">{fmtMoney(pr.bounty.have)} / {fmtMoney(pr.bounty.need)}</b></div><Meter v={pr.bounty.have} max={pr.bounty.need} /></div>
        {pr.milestones.map((m) => <div key={m.key}><div className="row" style={{ border: 0 }}><span>{m.label}</span><b className="num" style={{ color: m.done ? GREEN : "inherit" }}>{m.have} / {m.need}</b></div><Meter v={m.have} max={m.need} /></div>)}</div>
        <button className="btn pri" style={{ marginTop: 18 }} disabled={!pr.ready} onClick={() => onChallenge(r)}><Ico n="flag" />{pr.ready ? "Challenge now" : "Not ready yet"}</button>
        {!pr.ready && <div style={{ color: DIM, fontSize: 12, marginTop: 8 }}>Race wins come from side events. Bounty and milestones come from police pursuits in the open city.</div>}</>) : <div style={{ color: beaten ? GREEN : DIM, fontWeight: 700 }}>{beaten ? "You beat them. Their territory is yours." : "Beat the rivals below them first."}</div>}
    </div></div></Screen>);
}

function Result({ res, sv, g, save, cards, setCards, onDone, onHub }) {
  const [picked, setPicked] = useState([]);
  const deal = () => { const c = dealCards(sv, res.rival, sv.stats.races + sv.wins); setCards(c); };
  const apply = (c) => { if (c.t === "cash") sv.cash += c.v; else if (c.t === "slip") { const id = res.rival.body + ":" + res.rival.rank; if (!sv.garage.owned.includes(id)) sv.garage.owned.push(id); sv.garage.liveryBy = sv.garage.liveryBy || {}; sv.garage.liveryBy[id] = { paint: res.rival.paint, stripe: { on: false }, rims: { style: 1, color: "#c9ccd2" }, tint: 1, kit: 1, wing: null }; sv.garage.slipBonus = sv.garage.slipBonus || {}; sv.garage.slipBonus[res.rival.body] = Math.max(sv.garage.slipBonus[res.rival.body] || 0, 5); } else if (c.t === "jail") sv.passes.jail++; else if (c.t === "impound") sv.passes.impound++; else if (c.t === "part") sv.garage.parts[c.v] = Math.min(4, (sv.garage.parts[c.v] || 0) + 1); };
  const pick = (i) => { if (picked.length >= 2 || picked.includes(i)) return; apply(cards[i]); setPicked([...picked, i]); save(); g.refreshCar && picked.length === 1 && g.refreshCar(); };
  const title = res.win ? (res.beat ? "RIVAL BEATEN" : "VICTORY") : res.type === "toll" || res.type === "trap" ? "TIME" : "DEFEAT";
  return (<Screen title={title} sub={res.ev.name} wide={!!res.beat} center>
    {!cards && (<div style={{ width: 460, maxWidth: "100%" }}>
      {(res.type === "circuit" || res.type === "sprint" || res.type === "drag") && <Row k="Finishing position" v={ordinal(res.place)} />}{res.time > 0 && <Row k="Time" v={fmtTime(res.time)} />}{res.bestLap > 0 && <Row k="Best lap" v={fmtTime(res.bestLap)} />}{res.type === "toll" && <Row k="Gates" v={res.cps + " / " + res.total} />}{res.type === "trap" && <Row k="Average speed" v={Math.round(res.avg) + " km/h"} />}{res.record && <p style={{ color: AMBER, fontWeight: 700 }}>New personal best.</p>}<Row k="Cash earned" v={fmtMoney(res.cash)} />
      {res.challenge && res.win && !res.beat && <p style={{ color: DIM, fontSize: 13 }}>You won, but #{res.rival.rank} wants more first: finish the pursuit milestones and bounty on the ladder screen, then challenge again.</p>}
      <div style={{ display: "flex", gap: 8, marginTop: 16, flexWrap: "wrap" }}>{res.beat ? <button className="btn pri" onClick={deal}>Claim your Post-Race Bonus</button> : <button className="btn pri" onClick={() => onDone(false)}>Back to the streets</button>}<button className="btn" onClick={() => onDone(true)}>Race again</button><button className="btn" onClick={onHub}>Safehouse</button></div></div>)}
    {cards && (<><p style={{ marginTop: 0, color: DIM }}>{res.rival.name} is out of the Syndicate. Flip two cards.</p><div style={{ display: "grid", gridTemplateColumns: "repeat(3,1fr)", gap: 12 }}>{cards.map((c, i) => { const up = picked.includes(i); return (<button key={i} className={"flip" + (up ? " up" : "")} onClick={() => pick(i)} style={{ background: "none", border: 0, padding: 0, color: "#fff", cursor: "pointer", font: "inherit" }}><div><div className="face front"><span style={{ fontSize: 40, color: DIM }}>?</span></div><div className="face back">{c.label}{c.t === "cash" ? <div className="num" style={{ fontSize: 24, color: GREEN }}>{fmtMoney(c.v)}</div> : null}</div></div></button>); })}</div>
      <div style={{ marginTop: 16 }}><button className="btn pri" disabled={picked.length < 2} onClick={() => picked.length >= 2 && onDone(false)}>{picked.length >= 2 ? "Continue" : `Pick ${2 - picked.length} more`}</button></div></>)}
  </Screen>);
}

const nrm = (v) => Math.max(0.12, Math.min(1, 0.3 + (v - 1) * 2.6));
function Garage({ sv, g, save, onBack }) {
  const [tab, setTab] = useState("perf"), car = sv.garage.car, body = car.split(":")[0];
  useEffect(() => { g.menuView = "garage"; return () => { g.menuView = "hub"; }; }, []);
  const lv = sv.garage.liveryBy && sv.garage.liveryBy[car] ? sv.garage.liveryBy[car] : sv.garage.livery, setLv = (patch) => { const n = { ...lv, ...patch }; if (sv.garage.liveryBy && sv.garage.liveryBy[car]) sv.garage.liveryBy[car] = n; else sv.garage.livery = n; save(); g.refreshCar(); };
  const buy = (k) => { const t = sv.garage.parts[k]; if (t >= 4) return; const price = PART_PRICE[t + 1]; if (sv.cash < price) return; sv.cash -= price; sv.garage.parts[k] = t + 1; save(); g.refreshCar(); };
  const tune = (k, d) => { sv.garage.tune[k] = Math.max(-5, Math.min(5, sv.garage.tune[k] + d)); save(); g.refreshCar(); };
  const choose = async (id) => { try { await g.ensureCar(id); } catch (e) {} sv.garage.car = id; save(); g.refreshCar(); };
  const sp = specFor(sv, body), rk = car.includes(":") ? +car.split(":")[1] : 0;
  const stats = [["Acceleration", nrm(sp.accel)], ["Top speed", nrm(sp.top)], ["Grip", nrm(sp.grip)], ["Braking", nrm(sp.brake)], ["Nitrous", nrm(sp.nos)]];
  return (<div className="scr" style={{ background: "linear-gradient(90deg,rgba(4,5,9,.92),rgba(4,5,9,.2) 60%,rgba(4,5,9,0)),linear-gradient(0deg,rgba(4,5,9,.7),transparent 25%)", justifyContent: "space-between", gap: 20, alignItems: "stretch", flexWrap: "wrap" }}>
    <div style={{ width: "min(270px,100%)", display: "flex", flexDirection: "column", gap: 10, overflow: "auto" }}>
      <div><div className="wm" style={{ fontSize: 34 }}>GARAGE</div><div className="num" style={{ color: GREEN, fontSize: 22 }}>{fmtMoney(sv.cash)}</div></div>
      <div style={{ display: "grid", gap: 4 }}>{sv.garage.owned.map((id) => <button key={id} className={"card" + (id === car ? " sel" : "")} onClick={() => choose(id)}><div style={{ fontWeight: 800, fontStyle: "italic" }}>{carLabel(id.split(":")[0], id.includes(":") ? +id.split(":")[1] : 0)}</div><div style={{ color: DIM, fontSize: 12 }}>{bodyName(id.split(":")[0])}{id.includes(":") ? " · pink slip from " + ((rivalByRank(+id.split(":")[1]) || {}).name || "a rival") : " · starter"}</div></button>)}</div>
      <div className="pn" style={{ padding: "14px 16px 16px 20px", "--cut": "9px" }}><div className="lbl" style={{ marginBottom: 8 }}>{carLabel(body, rk)}</div>{stats.map(([k, v]) => <div key={k} style={{ marginBottom: 7 }}><div style={{ display: "flex", justifyContent: "space-between", fontSize: 12 }}><span>{k}</span><b className="num">{Math.round(v * 100)}</b></div><Meter v={v} max={1} /></div>)}</div>
      <button className="btn" onClick={onBack}>Back <span className="key" style={{ margin: 0 }}>Esc</span></button>
    </div>
    <div className="pn" style={{ width: "min(330px,100%)", padding: "16px 20px 20px 24px", overflow: "auto", alignSelf: "flex-start", maxHeight: "100%" }}>
      <div style={{ display: "flex", gap: 6, marginBottom: 14 }}>{[["perf", "Performance"], ["tune", "Tuning"], ["paint", "Paint"]].map(([k, n]) => <button key={k} className={"btn sm" + (tab === k ? " on" : "")} onClick={() => setTab(k)}>{n}</button>)}</div>
      {tab === "perf" && PARTS.map(([k, n]) => { const t = sv.garage.parts[k], ok = t < 4 && sv.cash >= PART_PRICE[t + 1]; return <div key={k} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, padding: "8px 0", borderBottom: "1px solid rgba(255,255,255,.07)" }}><div><div style={{ fontWeight: 700 }}>{n}</div><div style={{ display: "flex", gap: 3, marginTop: 4 }}>{[0, 1, 2, 3].map((i) => <i key={i} style={{ width: 22, height: 6, transform: "skewX(-20deg)", background: i < t ? HEAT : "rgba(255,255,255,.15)" }} />)}</div></div><button className="btn sm" disabled={!ok} onClick={() => buy(k)}>{t >= 4 ? "Maxed" : fmtMoney(PART_PRICE[t + 1])}</button></div>; })}
      {tab === "tune" && (<><div style={{ color: DIM, fontSize: 12, marginBottom: 6 }}>Fine tune how the car feels. Changes apply at once.</div>{TUNE_KEYS.map(([k, n]) => <div key={k} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "7px 0", borderBottom: "1px solid rgba(255,255,255,.07)" }}><span style={{ fontWeight: 700 }}>{n}</span><span style={{ display: "flex", alignItems: "center", gap: 8 }}><button className="btn sm" onClick={() => tune(k, -1)}>-</button><b className="num" style={{ width: 34, textAlign: "center" }}>{sv.garage.tune[k] > 0 ? "+" : ""}{sv.garage.tune[k]}</b><button className="btn sm" onClick={() => tune(k, 1)}>+</button></span></div>)}</>)}
      {tab === "paint" && (<><div className="lbl" style={{ marginBottom: 8 }}>Colour</div><div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>{SWATCH.map((c) => <button key={c} aria-label={c} onClick={() => setLv({ paint: { ...lv.paint, color: c } })} style={{ width: 34, height: 34, background: c, border: lv.paint.color === c ? `2px solid ${AMBER}` : "1px solid rgba(255,255,255,.3)", cursor: "pointer", clipPath: "polygon(0 0,80% 0,100% 20%,100% 100%,20% 100%,0 80%)" }} />)}</div>
        <div className="lbl" style={{ margin: "16px 0 8px" }}>Finish</div><div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>{FIN.map((f) => <button key={f} className={"btn sm" + (lv.paint.finish === f ? " on" : "")} onClick={() => setLv({ paint: { ...lv.paint, finish: f } })}>{f}</button>)}</div>
        <div className="lbl" style={{ margin: "16px 0 8px" }}>Window tint</div><div style={{ display: "flex", gap: 6 }}>{[0, 1, 2].map((i) => <button key={i} className={"btn sm" + (lv.tint === i ? " on" : "")} onClick={() => setLv({ tint: i })}>{["Clear", "Light", "Dark"][i]}</button>)}</div></>)}
    </div></div>);
}

function Settings({ sv, g, save, onBack }) {
  const s = sv.settings, set = (k, v) => { s[k] = v; save(); }, Seg = ({ k, opts }) => <span style={{ display: "flex", gap: 4, flexWrap: "wrap" }}>{opts.map(([v, n]) => <button key={String(v)} className={"btn sm" + (s[k] === v ? " on" : "")} onClick={() => { set(k, v); if (k === "weather") g.setWeather(v); if (k === "auto") g.refreshCar(); }}>{n}</button>)}</span>;
  const Opt = ({ n, children, note }) => <div style={{ padding: "8px 0", borderBottom: "1px solid rgba(255,255,255,.07)" }}><div className="lbl" style={{ marginBottom: 6 }}>{n}</div>{children}{note && <div style={{ color: DIM, fontSize: 12, marginTop: 4 }}>{note}</div>}</div>;
  const KEYS = [["W", "Throttle"], ["S", "Brake, reverse"], ["A D", "Steer"], ["Space", "Handbrake (drift)"], ["Shift N Alt", "Nitrous"], ["G", "Change weather"], ["Q Tab", "Speedbreaker (bar full)"], ["C", "Change camera"], ["V", "Hood camera"], ["R", "Reset to the road"], ["M", "Mute"], ["H", "Performance readout"], ["Esc", "Pause"]];
  return (<Screen title="SETTINGS" sub="Options and controls" onBack={onBack} wide><div className="grid2" style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 30 }}><div>
    <Opt n="Quality" note="Quality applies the next time you open the game."><Seg k="quality" opts={[["auto", "Auto"], ["low", "Low"], ["med", "Medium"], ["high", "High"]]} /></Opt>
    <Opt n="Weather"><Seg k="weather" opts={[["clear", "Golden hour"], ["overcast", "Overcast"], ["shower", "Rain"]]} /></Opt><Opt n="Speed units"><Seg k="unit" opts={[["kmh", "km/h"], ["mph", "mph"]]} /></Opt><Opt n="Gearbox"><Seg k="auto" opts={[[true, "Automatic"], [false, "Manual (E up, F down)"]]} /></Opt><Opt n="HUD"><Seg k="hud" opts={[[true, "On"], [false, "Off"]]} /></Opt>
    <Opt n="Volume"><span style={{ display: "flex", alignItems: "center", gap: 10 }}><input type="range" min="0" max="1" step="0.05" defaultValue={s.vol} onChange={(e) => { g.setVolume(+e.target.value); save(); }} style={{ accentColor: AMBER, flex: 1 }} /><button className="btn sm" onClick={() => { s.mute = !s.mute; g.audio.setMuted(s.mute); save(); }}>{s.mute ? "Unmute" : "Mute"}</button></span></Opt></div>
    <div><div className="lbl" style={{ marginBottom: 8 }}>Keyboard</div>{KEYS.map(([k, v]) => <div key={k} className="row"><span>{k.split(" ").map((x) => <span key={x} className="key">{x}</span>)}</span><span style={{ color: DIM }}>{v}</span></div>)}<div style={{ color: DIM, fontSize: 12, marginTop: 8 }}>Gamepad: triggers drive, stick steers, A nitrous, B handbrake, RB Speedbreaker.</div></div></div></Screen>);
}
