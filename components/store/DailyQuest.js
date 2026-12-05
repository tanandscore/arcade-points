"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { readMeta, levelOf, questProgress, FREE_GAMES, TITLES } from "@/lib/playerLevel";

// A slim strip: your level, your streak, today's quest. It works for visitors with no account because it lives in the browser.
export default function DailyQuest({ className = "" }) {
  const [m, setM] = useState(null);
  useEffect(() => { const f = () => setM(readMeta()); f(); window.addEventListener("ts-meta", f); window.addEventListener("storage", f); return () => { window.removeEventListener("ts-meta", f); window.removeEventListener("storage", f); }; }, []);
  if (!m || !FREE_GAMES.length) return null;
  const L = levelOf(m.xp), qp = questProgress(m);
  if (!qp) return null;
  const { quest, have, done } = qp;
  const go = quest.slug ? `/games/${quest.slug}?play=1` : "/games?tier=free";
  return (
    <section className={`st-band px-4 py-3.5 sm:px-5 flex flex-wrap items-center gap-x-6 gap-y-3 ${className}`} aria-label="Your level and today's quest">
      <div className="min-w-[170px]">
        <p className="text-[14px] font-semibold">Level {L.level} <span className="st-muted font-medium">{L.title}</span></p>
        <div className="mt-1.5 h-1.5 rounded-full bg-white/10 overflow-hidden w-44"><i className="block h-full rounded-full" style={{ width: `${Math.round((L.into / L.need) * 100)}%`, background: "#3ee6e0" }} /></div>
      </div>
      {m.streak > 0 && <p className="text-[14px] font-semibold text-accentAmber">{m.streak} day{m.streak === 1 ? "" : "s"} in a row</p>}
      <div className="flex-1 min-w-[220px] flex items-center justify-between gap-3 flex-wrap">
        <p className="text-[14px]"><span className="font-semibold">Today&apos;s quest:</span> <span className="text-[#e6e0ff]">{quest.text}</span> <span className="st-muted">{done ? "Done" : `${have} of ${quest.need}`} · +{quest.xp} XP</span></p>
        {!done && <Link href={go} className="st-btn st-btn-sm st-btn-primary">Do it now</Link>}
      </div>
    </section>
  );
}
