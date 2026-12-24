"use client";

import { useState } from "react";
import SafeImg from "./SafeImg";
import { ChevronLeft, ChevronRight } from "./Icons";

// The game's own pictures: one large, the rest as a strip under it.
export default function Shots({ shots, name }) {
  const [i, setI] = useState(0);
  const n = shots.length;
  if (!n) return null;
  const go = (k) => setI(((k % n) + n) % n);
  const s = shots[Math.min(i, n - 1)];
  return (
    <section aria-label={`${name} pictures`} onKeyDown={(e) => { if (n < 2) return; if (e.key === "ArrowRight") { e.preventDefault(); go(i + 1); } else if (e.key === "ArrowLeft") { e.preventDefault(); go(i - 1); } }}>
      <div className="relative aspect-video overflow-hidden rounded-[14px] bg-[#131c2e]">
        <SafeImg key={s.src} src={s.src} alt={s.alt || name} decoding="async" draggable="false" className="absolute inset-0 w-full h-full object-cover" fallback={null} />
        {n > 1 && (
          <div className="absolute right-4 bottom-4 flex gap-2">
            <button type="button" onClick={() => go(i - 1)} aria-label="Previous picture" className="st-arrow !bg-black/60 hover:!bg-black/80"><ChevronLeft size={20} /></button>
            <button type="button" onClick={() => go(i + 1)} aria-label="Next picture" className="st-arrow !bg-black/60 hover:!bg-black/80"><ChevronRight size={20} /></button>
          </div>
        )}
      </div>
      {n > 1 && (
        <ul className="mt-3 grid grid-cols-5 gap-2.5 sm:gap-3">
          {shots.slice(0, 5).map((x, k) => (
            <li key={x.src}>
              <button type="button" onClick={() => setI(k)} aria-label={`Show picture ${k + 1}${x.cap ? `: ${x.cap}` : ""}`} aria-current={k === i} className="relative block w-full aspect-video overflow-hidden rounded-lg bg-[#131c2e] transition-opacity" style={{ opacity: k === i ? 1 : 0.5 }}>
                <SafeImg src={x.src} alt="" loading="lazy" decoding="async" className="absolute inset-0 w-full h-full object-cover" fallback={null} />
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
