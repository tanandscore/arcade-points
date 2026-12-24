"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { ChevronLeft, ChevronRight } from "./Icons";

// A titled row of games that slides sideways. Fingers and trackpads scroll it; the two arrows are for a mouse and only appear when
// there is something more to see. `w` is the width of one card on a computer, `wm` on a phone.
export default function Rail({ id, title, note, href, hrefLabel = "See all", w = "300px", wm = "62vw", children }) {
  const ref = useRef(null);
  const [edge, setEdge] = useState({ l: true, r: true });
  const look = useCallback(() => {
    const e = ref.current;
    if (e) setEdge({ l: e.scrollLeft < 8, r: e.scrollLeft + e.clientWidth > e.scrollWidth - 8 });
  }, []);
  useEffect(() => {
    look();
    window.addEventListener("resize", look);
    return () => window.removeEventListener("resize", look);
  }, [look]);
  const move = (d) => ref.current && ref.current.scrollBy({ left: d * Math.min(ref.current.clientWidth * 0.8, 1200), behavior: "smooth" });

  return (
    <section id={id} className="scroll-mt-24">
      <div className="flex items-end justify-between gap-5 mb-3.5">
        <div className="min-w-0">
          <h2 className="st-h2">{title}</h2>
          {note && <p className="st-muted text-[15px] mt-1.5 max-w-[64ch]">{note}</p>}
        </div>
        <div className="flex items-center gap-2 shrink-0">
          {href && <Link href={href} className="st-link text-[14.5px] mr-2">{hrefLabel}</Link>}
          {!(edge.l && edge.r) && (
            <span className="hidden md:flex gap-2">
              <button type="button" className="st-arrow" onClick={() => move(-1)} disabled={edge.l} aria-label="Back"><ChevronLeft size={20} /></button>
              <button type="button" className="st-arrow" onClick={() => move(1)} disabled={edge.r} aria-label="More"><ChevronRight size={20} /></button>
            </span>
          )}
        </div>
      </div>
      <div ref={ref} onScroll={look} className="st-rail" style={{ "--w": w, "--wm": wm }}>{children}</div>
    </section>
  );
}
