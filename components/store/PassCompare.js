import Link from "next/link";
import { TIERS, TIER_ORDER } from "@/lib/catalog";
import FungiesSubscribeButton from "@/components/account/FungiesSubscribeButton";
import { CheckIcon } from "./Icons";

const PERKS = {
  free: ["Cloud saves on every device", "Leaderboards, daily challenges and streaks"],
  power: ["Animated avatars and premium themes", "New Power Pass games as they launch"],
  legend: ["Animated avatars and premium themes", "Built for laptop and desktop"],
};
const LEAD = { free: null, power: "Everything in Free", legend: "Everything in Power Pass" };
const TAGLINE = {
  free: "Start playing in seconds. No card, no catch.",
  power: "Bigger adventures with stories, bosses and cloud saves.",
  legend: "The flagship games: 3D racing, shooting and strategy.",
};

// The full side-by-side comparison for the pricing page. Server component: it only needs data, no hooks.
//   games / soon : live and announced games     plans : getPassPlans()
//   userId       : null when signed out         current : "legend" | "power" | null (what the player already has)
export default function PassCompare({ games, soon, plans, userId = null, current = null }) {
  const cols = TIER_ORDER.map((id) => {
    const t = TIERS[id];
    const live = games.filter((g) => g.tier === id);
    const upcoming = soon.filter((g) => g.tier === id);
    return { id, t, live, upcoming, plan: plans?.[id] || null };
  });
  const nextQuery = userId ? "" : "?next=/pricing";
  // "$0" written with the same currency symbol the paid passes use, so the three prices read as one family
  const sym = ((plans?.power?.monthly || plans?.legend?.monthly || "").match(/^[^\d\s]+/) || ["$"])[0];

  return (
    <div className="grid lg:grid-cols-3 gap-4 sm:gap-5 items-stretch">
      {cols.map(({ id, t, live, upcoming, plan }) => {
        const rank = t.rank;
        const have = current ? TIERS[current].rank : -1;
        const owned = have >= rank && id !== "free";
        return (
          <section key={id} className="st-panel flex flex-col p-6 sm:p-7 relative overflow-hidden" style={{ boxShadow: `inset 0 3px 0 ${t.color}` }} aria-labelledby={`pass-${id}`}>
            <h2 id={`pass-${id}`} className="st-h2" style={{ color: t.color }}>{t.name}</h2>
            <div className="mt-3 flex items-baseline gap-1.5">
              {id === "free" ? (
                <>
                  <span className="st-h1" style={{ fontSize: "2.6rem" }}>{sym}0</span>
                  <span className="st-muted text-sm">forever</span>
                </>
              ) : (
                <>
                  <span className="st-h1" style={{ fontSize: "2.6rem" }}>{plan?.monthly || "-"}</span>
                  <span className="st-muted text-sm">per month</span>
                </>
              )}
            </div>
            <p className="st-muted text-sm mt-1 min-h-[1.25rem]">
              {id === "free" ? "No card needed." : plan?.annual ? `or ${plan.annual} a year` : "Cancel any time."}
            </p>
            <p className="mt-4 text-[15px] leading-relaxed text-[#dbe3f3]">{TAGLINE[id]}</p>

            <div className="mt-5 pt-5 border-t border-white/10 flex-1">
              {LEAD[id] && (
                <p className="flex items-center gap-2 text-[14px] font-semibold mb-3" style={{ color: t.color }}>
                  <CheckIcon size={16} /> {LEAD[id]}
                </p>
              )}
              <ul className="space-y-2.5">
                {live.slice(0, 10).map((g) => (
                  <li key={g.slug}>
                    <Link prefetch={false} href={`/games/${g.slug}`} className="flex items-center gap-2.5 text-[14.5px] hover:underline underline-offset-4">
                      <span className="w-6 text-center" aria-hidden>{g.icon}</span>
                      <span className="font-semibold">{g.name}</span>
                      <span className="st-muted text-[12.5px] ml-auto shrink-0">{g.style}</span>
                    </Link>
                  </li>
                ))}
                {live.length > 10 && <li><Link href={`/games?tier=${id}`} className="st-link text-[14.5px] pl-[34px]">and {live.length - 10} more</Link></li>}
                {upcoming.slice(0, live.length > 10 ? 0 : 2).map((g) => (
                  <li key={g.slug} className="flex items-center gap-2.5 text-[14.5px] opacity-60">
                    <span className="w-6 text-center" aria-hidden>{g.icon}</span>
                    <span className="font-semibold">{g.name}</span>
                    <span className="st-chip ml-auto !h-5 !text-[11px] !px-2">Coming soon</span>
                  </li>
                ))}
              </ul>
              <ul className="mt-5 space-y-2 text-[13.5px] st-muted">
                {PERKS[id].map((p) => (
                  <li key={p} className="flex items-start gap-2"><span className="mt-[3px]" style={{ color: t.color }}><CheckIcon size={14} /></span>{p}</li>
                ))}
              </ul>
            </div>

            <div className="mt-6" style={{ "--acc": t.color }}>
              {id === "free" ? (
                userId ? (
                  <Link href="/games?tier=free" className="st-btn st-btn-ghost w-full">Browse free games</Link>
                ) : (
                  <Link href="/signup" className="st-btn st-btn-primary w-full">Create a free account</Link>
                )
              ) : owned ? (
                <div className="st-btn st-btn-ghost w-full is-off !opacity-100 !pointer-events-none" style={{ borderColor: t.color, color: t.color }}>
                  <CheckIcon size={17} /> {current === id ? "Your plan" : `Included in ${TIERS[current].name}`}
                </div>
              ) : userId ? (
                <FungiesSubscribeButton
                  fungiesCheckoutUrlMonthly={plan?.checkoutMonthly}
                  fungiesCheckoutUrlAnnual={plan?.checkoutAnnual}
                  priceDisplayMonthly={plan?.monthly}
                  priceDisplayAnnual={plan?.annual}
                  planId={plan?.id}
                  planName={t.name}
                  userId={userId}
                  accent={t.color}
                />
              ) : (
                <Link href={`/signup${nextQuery}`} className="st-btn st-pass w-full" style={{ "--tc": t.color }}>Sign up to get {t.name}</Link>
              )}
            </div>
          </section>
        );
      })}
    </div>
  );
}
