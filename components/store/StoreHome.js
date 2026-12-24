import Link from "next/link";
import { TIERS, tierCovers } from "@/lib/catalog";
import { UPDATES } from "@/lib/updates";
import { BANNERS, HERO, bestFirst } from "@/lib/banners";
import HeroBanner from "./HeroBanner";
import GameCard from "./GameCard";
import Rail from "./Rail";
import WideBanner from "./WideBanner";
import PassCards from "./PassCards";
import CompeteBand from "./CompeteBand";
import DailyQuest from "./DailyQuest";
import CountdownTimer from "@/components/CountdownTimer";
import { CheckIcon, BoltIcon } from "./Icons";

// Who is looking: null when signed out, otherwise { tier: "power" | "legend" | null, isAdmin }.
const canPlay = (viewer, game) => !!viewer && (viewer.isAdmin || tierCovers(viewer.tier || "free", game.tier));

// The home banner: the games named in lib/banners.js (HERO), in that order. A game switched off in Admin is not in `games`, so it is
// skipped. If none of them is available the first few games in the store stand in, using their ordinary picture.
export function buildSlides(games, viewer, plans) {
  const price = (id, name) => (plans?.[id]?.monthly ? `In ${name}, ${plans[id].monthly} a month` : `In ${name}`);
  const by = Object.fromEntries(games.map((g) => [g.slug, g]));
  let list = HERO.map((s) => by[s]).filter(Boolean);
  if (!list.length) list = games.filter((g) => g.capsule).slice(0, 5);
  return list.slice(0, 6).map((g) => {
    const play = `/games/${g.slug}?play=1`;
    let cta, how;
    if (canPlay(viewer, g) || g.free) { cta = { label: viewer ? "Play now" : "Play free", href: play }; how = g.free ? "Free for everyone" : "Included in your pass"; }
    else if (g.tier === "legend") { cta = { label: "Try free for 10 minutes", href: play }; how = price("legend", "Legend Pass"); }
    else { cta = { label: `Get ${g.tierName}`, href: "/pricing", locked: true }; how = price("power", "Power Pass"); }
    return { slug: g.slug, name: g.name, tier: g.tier, genre: g.style || g.genre, tagline: g.tagline, update: !!UPDATES[g.slug], how, color: TIERS[g.tier].color, art: BANNERS[g.slug] || { src: g.capsule, small: g.capsule, pos: "50% 50%" }, cta, details: `/games/${g.slug}` };
  });
}

function TodayStrip({ streakDays, challenges }) {
  const list = challenges || [];
  if (!streakDays && !list.length) return null;
  const done = list.filter((c) => c.completed).length;
  return (
    <section className="st-band px-4 py-3.5 sm:px-5 flex flex-wrap items-center gap-x-6 gap-y-3" aria-label="Today">
      {streakDays > 0 && (
        <p className="text-[14px] font-semibold flex items-center gap-2 text-accentAmber">
          <BoltIcon size={16} /> {streakDays} day{streakDays === 1 ? "" : "s"} in a row
        </p>
      )}
      {list.length > 0 && (
        <>
          <p className="text-[14px] font-semibold">Today&apos;s challenges <span className="st-muted font-medium">{done} of {list.length}</span></p>
          <ul className="flex flex-wrap gap-2">
            {list.map((c) => (
              <li key={c.id} className="st-chip !h-auto !py-1" style={c.completed ? { background: "rgba(62,230,224,.14)", borderColor: "rgba(62,230,224,.5)", color: "#3ee6e0" } : undefined}>
                {c.completed ? <CheckIcon size={13} /> : <span className="w-[13px] h-[13px] rounded-full border border-current opacity-60 inline-block" aria-hidden />}
                <span className="ml-1.5">{c.description}</span>
                <span className="ml-1.5 opacity-70 font-mono text-[11px]">+{c.xpReward} XP</span>
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  );
}

function Band({ children, color = "#3ee6e0" }) {
  return (
    <section className="rounded-[14px] px-5 py-4 flex flex-wrap items-center justify-between gap-3" style={{ background: `${color}14`, boxShadow: `inset 0 0 0 1px ${color}55` }}>
      {children}
    </section>
  );
}

// One game, given the whole width: a pause between the rows.
function Spotlight({ slide }) {
  if (!slide) return null;
  return (
    <WideBanner art={slide.art} label={slide.name}>
      <h2 className="st-h1" style={{ fontSize: "clamp(2.1rem, 4.6vw, 4rem)" }}>{slide.name}</h2>
      <p className="mt-3.5 text-[17px] sm:text-[18.5px] leading-relaxed text-[#e6ecf8] max-w-[44ch]">{slide.tagline}</p>
      <div className="mt-6 flex flex-wrap items-center gap-x-5 gap-y-3">
        <Link prefetch={false} href={slide.cta.locked ? slide.details : slide.cta.href} className="st-btn st-btn-primary">{slide.cta.locked ? "See the game" : slide.cta.label}</Link>
        <span className="text-[15.5px] font-semibold" style={{ color: slide.color }}>{slide.how}</span>
      </div>
    </WideBanner>
  );
}

// The front page. The public home (/) and the signed-in home (/dashboard) are this same page. Its order is its message:
// the games themselves, what they cost, what is new, each pass in turn, then the ways to compete.
export default function StoreHome({ games, soon, viewer = null, recent = [], challenges = [], streakDays = 0, countdown = null, tournament = null, plans, board = [] }) {
  const slides = buildSlides(games, viewer, plans);
  const of = (tier) => games.filter((g) => g.tier === tier).sort(bestFirst);
  const power = of("power"), legend = of("legend"), free = of("free");
  const fresh = [...games].filter((g) => g.isNew).sort((a, b) => (b.added || "").localeCompare(a.added || "") || bestFirst(a, b)).slice(0, 8);
  const full = !!viewer && (viewer.isAdmin || viewer.tier === "legend");
  const cards = (list) => list.map((g) => <GameCard key={g.slug} game={g} showTier={false} />);

  return (
    <>
      <HeroBanner slides={slides} />
      <div className="st-container pt-4 sm:pt-6 pb-20 space-y-14 sm:space-y-20">
        {!viewer && <h1 className="sr-only">Tap &amp; Score: big 3D games that open in your browser</h1>}
        {countdown && (
          <Band color="#3ee6e0">
            <div>
              <p className="font-bold text-[17px]">{countdown.label || "Launching soon"}</p>
              <p className="st-muted text-[15px]">Browse everything now. Playing opens when the clock reaches zero.</p>
            </div>
            <CountdownTimer targetIso={countdown.at} size="md" />
          </Band>
        )}
        {recent.length > 0 && (
          <Rail id="continue" title="Continue playing">
            {recent.map((r) => <GameCard key={r.game.slug} game={r.game} showTier={false} showNew={false} progress={r.progress} note={r.note} href={`/games/${r.game.slug}?play=1`} />)}
          </Rail>
        )}
        {!full && <PassCards games={games} plans={plans} tier={viewer?.tier || null} />}
        {fresh.length > 3 && <Rail id="new" title="New" href="/games?sort=new">{fresh.map((g) => <GameCard key={g.slug} game={g} />)}</Rail>}
        <Rail id="free" title="Free games" href="/games?tier=free">{cards(free)}</Rail>
        <Rail id="power-pass" title="Power Pass" href="/games?tier=power">{cards(power)}</Rail>
        <Spotlight slide={slides.find((s) => s.tier === "legend") || slides[1]} />
        <Rail id="legend-pass" title="Legend Pass" href="/games?tier=legend">{cards(legend)}</Rail>
        <CompeteBand board={board} tournament={tournament} />
        {viewer && <div className="space-y-4"><TodayStrip streakDays={streakDays} challenges={challenges} /><DailyQuest /></div>}
      </div>
    </>
  );
}
