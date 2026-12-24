import Link from "next/link";
import { TIERS, TIER_ORDER } from "@/lib/catalog";
import { POSTERS, bestFirst } from "@/lib/banners";

// "Three ways to play", in one glance: what each pass opens and what it costs. Used on the home page; every card leads to the passes page.
const LINE = {
  free: "Start playing now. No card and no account needed.",
  power: "Everything free, plus the big story and action games.",
  legend: "Everything on the site, flagship games included.",
};

export default function PassCards({ games, plans, tier = null }) {
  const have = tier ? TIERS[tier].rank : 0;
  return (
    <section aria-labelledby="ways-h">
      <h2 id="ways-h" className="st-h2">Three ways to play</h2>
      <ul className="mt-5 grid gap-4 lg:grid-cols-3">
        {TIER_ORDER.map((id) => {
          const t = TIERS[id];
          const mine = games.filter((g) => g.tier === id).sort(bestFirst);
          const art = mine.filter((g) => POSTERS.has(g.slug)).slice(0, 3);
          const mineAlready = tier && have >= t.rank;
          const free = id === "free";
          return (
            <li key={id}>
              <Link href={free ? "/games?tier=free" : "/pricing"} prefetch={false} className="st-way">
                <span className="st-way-text">
                  <b style={{ color: t.color }}>{t.name}</b>
                  <span className="st-way-price">{free ? "$0" : plans?.[id]?.monthly || t.name}{!free && plans?.[id]?.monthly && <small> a month</small>}</span>
                  <span className="st-way-line">{mineAlready && !free ? "Included in your plan." : LINE[id]}</span>
                </span>
                <span className="st-way-art" aria-hidden>
                  {art.map((g) => <img key={g.slug} src={`/posters/${g.slug}.webp`} alt="" loading="lazy" decoding="async" />)}
                </span>
              </Link>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
