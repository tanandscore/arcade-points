"use client";

import { useState } from "react";
import Link from "next/link";
import { TIERS, TIER_ORDER } from "@/lib/catalog";
import { POSTERS } from "@/lib/banners";
import { withFields } from "@/components/account/FungiesSubscribeButton";
import { CheckIcon } from "./Icons";

const LINE = {
  free: "Every free game, straight away.",
  power: "Adds the big story and action games.",
  legend: "Adds the flagship games. Everything on the site.",
};
const num = (s) => { const n = parseFloat(String(s || "").replace(/[^\d.]/g, "")); return Number.isFinite(n) ? n : null; };
const sign = (s) => (String(s || "").match(/^[^\d\s]+/) || ["$"])[0];

// The passes page. One switch (monthly or yearly), three cards, then one plain table that answers "what do I get".
//   games   live games, only { slug, name, tier }      plans  getPassPlans()
//   userId  null when signed out                       current "legend" | "power" | null (what the player already has)
export default function PassCompare({ games, plans, userId = null, current = null }) {
  const [yearly, setYearly] = useState(false);
  const of = (id) => games.filter((g) => g.tier === id);
  const have = current ? TIERS[current].rank : -1;
  const n = { free: of("free").length, power: of("power").length, legend: of("legend").length };

  const rows = [
    [`${n.free} free games`, true, true, true],
    [`${n.power} Power Pass games`, false, true, true],
    [`${n.legend} Legend Pass games`, "10 minutes free", "10 minutes free", true],
    ["Saved progress and leaderboards", "With a free account", true, true],
    ["Play in tournaments", false, true, true],
    ["Animated avatars and themes", false, true, true],
  ];

  return (
    <>
      <div className="flex justify-center">
        <div className="st-switch" role="group" aria-label="Pay monthly or yearly">
          <button type="button" aria-pressed={!yearly} onClick={() => setYearly(false)}>Monthly</button>
          <button type="button" aria-pressed={yearly} onClick={() => setYearly(true)}>Yearly</button>
        </div>
      </div>

      <div className="mt-8 grid gap-4 sm:gap-5 lg:grid-cols-3">
        {TIER_ORDER.map((id) => {
          const t = TIERS[id];
          const plan = plans?.[id] || null;
          const free = id === "free";
          const m = num(plan?.monthly), y = num(plan?.annual);
          const save = m && y && m * 12 > y ? Math.round(m * 12 - y) : 0;
          const price = free ? `${sign(plans?.power?.monthly)}0` : (yearly ? plan?.annual : plan?.monthly) || "–";
          const href = withFields(yearly ? plan?.checkoutAnnual : plan?.checkoutMonthly, userId, plan?.id);
          const owned = !free && have >= t.rank;
          const list = of(id);
          const art = list.filter((g) => POSTERS.has(g.slug)).slice(0, 4);
          return (
            <section key={id} className="st-plan" style={{ "--tc": t.color }} aria-labelledby={`pass-${id}`}>
              <div className="st-plan-art" aria-hidden>
                {art.map((g) => <img key={g.slug} src={`/posters/${g.slug}.webp`} alt="" decoding="async" />)}
              </div>
              <div className="p-6 sm:p-7 flex flex-col flex-1">
                <h2 id={`pass-${id}`} className="st-h2" style={{ color: t.color }}>{t.name}</h2>
                <p className="mt-3 flex items-baseline gap-2">
                  <span className="st-num text-[3.2rem] leading-none text-white">{price}</span>
                  <span className="st-muted text-[15px]">{free ? "always" : yearly ? "a year" : "a month"}</span>
                </p>
                <p className="mt-2 text-[14.5px] min-h-[1.4em]" style={{ color: yearly && save ? t.color : "#aab6cf" }}>
                  {free ? "No card needed" : yearly ? (save ? `You save ${sign(plan?.annual)}${save} a year` : "") : "Cancel any time"}
                </p>
                <p className="mt-4 text-[17px] leading-snug text-white">{LINE[id]}</p>
                <p className="mt-2.5 text-[14.5px] leading-relaxed st-muted">
                  {list.slice(0, 4).map((g) => g.name).join(", ")}{list.length > 4 && <> and <Link href={`/games?tier=${id}`} className="st-link">{list.length - 4} more</Link></>}
                </p>
                <div className="mt-auto pt-6">
                  {free ? (
                    <Link href="/games?tier=free" className="st-btn st-btn-ghost w-full !h-[52px]">Play free games</Link>
                  ) : owned ? (
                    <p className="st-btn w-full !h-[52px] !cursor-default" style={{ color: t.color }}><CheckIcon size={18} /> {current === id ? "This is your plan" : `Included in ${TIERS[current].name}`}</p>
                  ) : !userId ? (
                    <Link href="/signup?next=/pricing" className="st-btn st-pass w-full !h-[52px]">Get {t.name}</Link>
                  ) : href ? (
                    <a href={href} target="_blank" rel="noopener" className="st-btn st-pass w-full !h-[52px]">Get {t.name}</a>
                  ) : (
                    <p className="st-muted text-[14.5px]">Checkout for this choice is not available right now.</p>
                  )}
                </div>
              </div>
            </section>
          );
        })}
      </div>

      <section className="mt-16" aria-labelledby="cmp-h">
        <h2 id="cmp-h" className="st-h2">What you get</h2>
        <div className="mt-4 overflow-x-auto">
          <table className="st-cmp">
            <thead>
              <tr><th scope="col"><span className="sr-only">Feature</span></th>{TIER_ORDER.map((id) => <th key={id} scope="col" style={{ color: TIERS[id].color }}>{TIERS[id].name.replace(" Pass", "")}<span className="hidden sm:inline">{id === "free" ? "" : " Pass"}</span></th>)}</tr>
            </thead>
            <tbody>
              {rows.map(([label, ...cells]) => (
                <tr key={label}>
                  <th scope="row">{label}</th>
                  {cells.map((c, i) => (
                    <td key={i}>{c === true ? <span style={{ color: TIERS[TIER_ORDER[i]].color }}><CheckIcon size={20} /><span className="sr-only">Yes</span></span> : c || <span className="text-[#5d6c8a]" aria-label="No">–</span>}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </>
  );
}
