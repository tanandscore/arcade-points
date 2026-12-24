"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { sendMetric } from "@/lib/telemetry";
import GameRunner from "@/games/GameRunner";
import FavButton from "./Favs";
import SafeImg from "./SafeImg";
import { BANNERS, POSTERS } from "@/lib/banners";
import { UPDATES } from "@/lib/updates";
import { PlayIcon } from "./Icons";

// The top of a game page: the game's art across the whole screen, its name, one sentence, one big button and one line that says what it
// costs you. Press Play and the game takes this whole space, so there is nothing between the player and the game.
//   canPlay  true  → the big button starts the game here
//   action   (for everything else) a ready-made box from the server: get the pass, "updating", countdown, …
//   autoPlay true  → the page was opened with ?play=1 and the player is allowed in, so the game starts straight away
//   access   { text, color }  the line under the button
export default function GameHero({ game, canPlay, demo = false, guest = false, signupHref = "/signup", loginHref = "/login", autoPlay = false, action = null, access = null, passPrice = null, related = [], best = 0, cleared = null }) {
  const router = useRouter();
  const [playing, setPlaying] = useState(!!(canPlay && autoPlay));
  const top = useRef(null);
  const soon = game.status === "soon";

  const clearPlayParam = () => { try { window.history.replaceState(null, "", window.location.pathname); } catch {} };
  // Anonymous funnel counts (no personal data) so the owner can see where visitors drop off: viewed -> pressed play -> finished a run -> clicked sign up.
  useEffect(() => { if (!soon) sendMetric(`/games/${game.slug}`, "funnel_view", guest ? 1 : 0); }, [soon, game.slug, guest]);
  const start = useCallback(() => {
    sendMetric(`/games/${game.slug}`, "funnel_play", guest ? 1 : 0);
    setPlaying(true);
    clearPlayParam();
    requestAnimationFrame(() => window.scrollTo({ top: 0 }));
  }, [game.slug, guest]);
  const leave = useCallback(() => {
    setPlaying(false);
    clearPlayParam();
    router.refresh(); // the leaderboard and "your best" on this page pick up what was just played
    requestAnimationFrame(() => window.scrollTo({ top: 0 }));
  }, [router]);

  useEffect(() => { if (autoPlay && canPlay) {
    if (game.slug === "valoria" && new URLSearchParams(window.location.search).get("unity") === "1") return;
    clearPlayParam();
  } }, [autoPlay, canPlay, game.slug]);

  if (playing && canPlay) {
    return (
      <div ref={top} className="st-container pt-5" id="play">
        <h1 className="sr-only">{game.name}</h1>
        <GameRunner demo={demo} guest={guest} signupHref={signupHref} slug={game.slug} name={game.name} accentColor={game.accentColor} icon={game.icon} tagline={game.tagline} related={related} onExit={leave} />
      </div>
    );
  }

  const wide = BANNERS[game.slug];
  const poster = POSTERS.has(game.slug) ? `/posters/${game.slug}.webp` : null;
  const again = best > 0 || (cleared && cleared.done > 0);
  return (
    <section ref={top} className="st-gamehead" aria-label={game.name}>
      {wide ? (
        <picture><source media="(max-width: 767px)" srcSet={poster || wide.small} /><img src={wide.src} alt="" decoding="async" className="st-gamehead-art" style={{ "--pos": wide.pos }} /></picture>
      ) : (
        <SafeImg src={poster || game.shots?.[0]?.src || game.capsule} alt="" decoding="async" className="st-gamehead-soft" fallback={null} />
      )}
      <div className="st-gamehead-shade" />
      <div className="st-container relative z-[1] flex items-end justify-between gap-12 pt-16 pb-10 sm:pb-14 min-h-[inherit]">
        <div className="min-w-0 w-full max-w-[640px]">
          <h1 className="st-h1 st-hero-name" style={{ fontSize: "clamp(2.6rem, 6vw, 5.4rem)" }}>{game.name}</h1>
          <p className="mt-4 text-[17px] sm:text-[19px] leading-[1.5] text-[#e6ecf8] max-w-[46ch]">{game.tagline}</p>
          <div className="mt-7">
            {canPlay && !soon ? (
              <div className="flex flex-wrap items-center gap-x-6 gap-y-3.5">
                <button type="button" onClick={start} className="st-btn st-btn-primary !h-[56px] !px-9 !text-[18px]"><PlayIcon size={19} /> {demo ? "Try free for 10 minutes" : again ? "Continue" : guest ? "Play free" : "Play now"}</button>
                {demo && <a href="/pricing" className="st-textlink">Get {game.tierName}{passPrice ? `, ${passPrice} a month` : ""}</a>}
                {game.slug === "valoria" && <a href="/games/valoria?play=1&unity=1" className="st-textlink">Play the Unity version</a>}
              </div>
            ) : action}
          </div>
          <p className="mt-5 flex flex-wrap items-center gap-x-5 gap-y-2 text-[15.5px]">
            {access && <b className="font-semibold" style={{ color: access.color }}>{access.text}</b>}
            <span className="text-[#c3cee3]">{game.style || game.genre}</span>
            <span className="text-[#c3cee3]">{game.desktopOnly ? "Laptop or desktop" : "Phone, tablet or computer"}</span>
          </p>
          {guest && canPlay && <p className="mt-3 text-[15px] text-[#c3cee3]"><a href={signupHref} className="text-white underline underline-offset-4">Create a free account</a> to keep your score, or <a href={loginHref} className="text-white underline underline-offset-4">log in</a>.</p>}
          {cleared && cleared.total > 0 && cleared.done > 0 ? (
            <div className="mt-5 max-w-[320px]">
              <p className="flex justify-between text-[15px]"><span className="text-white">{cleared.done} of {cleared.total} levels cleared</span>{best > 0 && <span className="st-muted tabular-nums">Best {best.toLocaleString()}</span>}</p>
              <div className="mt-2 h-1.5 rounded-full bg-white/15 overflow-hidden"><i className="block h-full bg-white" style={{ width: `${Math.min(100, (cleared.done / cleared.total) * 100)}%` }} /></div>
            </div>
          ) : best > 0 ? <p className="mt-3 text-[15.5px] text-white">Your best: <b className="tabular-nums">{best.toLocaleString()}</b></p> : null}
          {UPDATES[game.slug] && <p className="mt-6 max-w-[52ch] border-l-[3px] pl-4 text-[16px] leading-relaxed text-[#dbe3f3]" style={{ borderColor: "#ffffff" }}><b className="block text-white">New update coming</b>{UPDATES[game.slug]}</p>}
          {!soon && <div className="mt-5"><FavButton slug={game.slug} name={game.name} /></div>}
        </div>
        {!wide && poster && <div className="hidden lg:block w-[300px] shrink-0"><div className="st-poster !cursor-default"><img src={poster} alt="" /></div></div>}
      </div>
    </section>
  );
}
