"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import TierBadge from "./TierBadge";
import Pic from "./Pic";
import { PlayIcon, LockIcon } from "./Icons";

const SLIDE_MS = 8000;

// The home page's banner: one game fills the screen edge to edge, and the names under it move between games. It moves on by itself
// every 8 seconds, waits while the pointer or keyboard is on it or it is scrolled away, and never moves by itself if the visitor
// asked their device for less motion. Phones swipe.
export default function HeroBanner({ slides }) {
  const [i, setI] = useState(0);
  const [seen, setSeen] = useState(1); // how many slides have been shown or are next, so later pictures download only when needed
  const [hold, setHold] = useState(false);
  const [reduced, setReduced] = useState(false);
  const [inView, setInView] = useState(true);
  const [ready, setReady] = useState({}); // which pictures have arrived; the banner never moves on by itself to one that has not
  const [due, setDue] = useState(false);
  const root = useRef(null);
  const touch = useRef(null);
  const n = slides.length;

  useEffect(() => {
    try {
      const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
      setReduced(mq.matches);
      const on = (e) => setReduced(e.matches);
      mq.addEventListener("change", on);
      return () => mq.removeEventListener("change", on);
    } catch { return undefined; }
  }, []);
  useEffect(() => {
    if (!root.current || typeof IntersectionObserver === "undefined") return undefined;
    const io = new IntersectionObserver(([e]) => setInView(e.isIntersecting), { threshold: 0.3 });
    io.observe(root.current);
    return () => io.disconnect();
  }, []);
  useEffect(() => { const t = setTimeout(() => setSeen((s) => Math.max(s, i + 2)), 1500); return () => clearTimeout(t); }, [i]);

  const go = useCallback((k) => { const x = ((k % n) + n) % n; setSeen((s) => Math.max(s, x + 1)); setDue(false); setI(x); }, [n]);
  const next = useCallback(() => go(i + 1), [go, i]);
  const prev = useCallback(() => go(i - 1), [go, i]);
  const got = useCallback((k) => setReady((r) => (r[k] ? r : { ...r, [k]: true })), []);
  useEffect(() => { if (due && ready[(i + 1) % n]) next(); }, [due, ready, i, n, next]);
  if (!n) return null;
  const paused = hold || !inView;

  return (
    <section
      ref={root}
      className="st-hero"
      aria-roledescription="carousel"
      aria-label="Featured games"
      onFocus={() => setHold(true)}
      onBlur={(e) => { if (!e.currentTarget.contains(e.relatedTarget)) setHold(false); }}
      onKeyDown={(e) => { if (e.key === "ArrowRight") { e.preventDefault(); next(); } else if (e.key === "ArrowLeft") { e.preventDefault(); prev(); } }}
      onTouchStart={(e) => { touch.current = [e.touches[0].clientX, e.touches[0].clientY]; }}
      onTouchEnd={(e) => {
        const t = touch.current; touch.current = null;
        if (!t) return;
        const dx = e.changedTouches[0].clientX - t[0], dy = e.changedTouches[0].clientY - t[1];
        if (Math.abs(dx) > 48 && Math.abs(dx) > Math.abs(dy)) (dx < 0 ? next : prev)();
      }}
    >
      {slides.map((s, k) => {
        const on = k === i;
        return (
          <div key={s.slug} className="st-hero-slide" data-on={on ? "1" : "0"} role="group" aria-roledescription="slide" aria-label={`${k + 1} of ${n}: ${s.name}`} aria-hidden={!on}>
            {k < seen && <Pic art={s.art} eager={k === 0} onLoad={() => got(k)} imgRef={(e) => { if (e && e.complete && e.naturalWidth) got(k); }} />}
            <div className="st-hero-shade" />
            <div className="st-hero-body">
              <div className="st-container">
                <div className="max-w-[720px]" onMouseEnter={() => setHold(true)} onMouseLeave={() => setHold(false)}>
                  <h2 className="st-h1 st-hero-name">{s.name}</h2>
                  <p className="mt-4 sm:mt-5 text-[16px] sm:text-[19px] leading-[1.5] text-[#e6ecf8] max-w-[44ch]">{s.tagline}</p>
                  <div className="mt-6 sm:mt-7 flex flex-wrap items-center gap-3">
                    <Link prefetch={false} href={s.cta.href} className="st-btn st-btn-primary sm:!h-[54px] sm:!px-8 sm:!text-[17px]" tabIndex={on ? 0 : -1}>
                      {s.cta.locked ? <LockIcon size={18} /> : <PlayIcon size={18} />} {s.cta.label}
                    </Link>
                    <Link prefetch={false} href={s.details} className="st-btn st-btn-ghost sm:!h-[54px] sm:!px-7 sm:!text-[17px]" tabIndex={on ? 0 : -1}>More about it</Link>
                    <span className="flex items-center gap-2 sm:ml-2"><TierBadge tier={s.tier} />{s.isNew && <span className="st-flag">New</span>}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        );
      })}

      {n > 1 && (
        <div className="st-hero-thumbs">
          <div className="st-container">
            <ul style={{ "--n": n }}>
              {slides.map((s, k) => (
                <li key={s.slug}>
                  <button type="button" className="st-thumb" onClick={() => go(k)} aria-current={k === i} aria-label={`Show ${s.name}`}>
                    <span>{k === i && (reduced ? <i /> : <i key={i} className="st-fill" style={{ "--dur": `${SLIDE_MS}ms`, animationPlayState: paused ? "paused" : "running" }} onAnimationEnd={() => setDue(true)} />)}</span>
                    <span className="block truncate">{s.name}<small className="truncate">{s.genre}</small></span>
                  </button>
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </section>
  );
}
