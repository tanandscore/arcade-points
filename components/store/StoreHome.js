import Link from "next/link";
import { TIERS, GENRES, tierCovers } from "@/lib/catalog";
import { ART, BANNERS, HERO } from "@/lib/banners";
import HeroBanner from "./HeroBanner";
import StoreTabs from "./StoreTabs";
import GameCard from "./GameCard";
import Rail from "./Rail";
import WideBanner from "./WideBanner";
import SafeImg from "./SafeImg";
import RankMark from "./RankMark";
import DailyQuest from "./DailyQuest";
import CountdownTimer from "@/components/CountdownTimer";
import { CheckIcon, BoltIcon } from "./Icons";

export const STORE_FAQ = [
  ["Is it really free?", "Yes. The Free games need no account at all. An account is free too, and it keeps your scores and saves. The passes are optional and every game says clearly which pass it belongs to."],
  ["Do I need to download anything?", "No. Every game runs in your browser on a phone, tablet or computer. The big 3D games need a laptop or desktop with a keyboard."],
  ["What does a pass include?", "Power Pass adds the Power Pass games on top of everything Free. Legend Pass adds the flagship games on top of everything else. Both renew monthly or yearly and can be cancelled any time."],
  ["Is my progress saved?", "Yes. Your levels, stars and scores are saved to your account, so you can carry on from another device."],
  ["How do leaderboards work?", "Your best score in each game counts. Scores add up into an overall ranking, and every game has its own top list."],
];

// Who is looking: null when signed out, otherwise { tier: "power" | "legend" | null, isAdmin }.
const canPlay = (viewer, game) => !!viewer && (viewer.isAdmin || tierCovers(viewer.tier || "free", game.tier));

// The home banner: the games named in lib/banners.js (HERO), in that order. A game switched off in Admin is not in `games`, so it is
// skipped. If none of them is available the first few games in the store stand in, using their ordinary picture.
export function buildSlides(games, viewer) {
  const by = Object.fromEntries(games.map((g) => [g.slug, g]));
  let list = HERO.map((s) => by[s]).filter(Boolean);
  if (!list.length) list = games.filter((g) => g.capsule).slice(0, 5);
  return list.slice(0, 6).map((g) => {
    const play = `/games/${g.slug}?play=1`;
    let cta;
    if (canPlay(viewer, g) || g.free) cta = { label: viewer ? "Play now" : "Play free", href: play };
    else if (g.tier === "legend") cta = { label: "Try free for 10 minutes", href: play };
    else cta = { label: `Get it with ${g.tierName}`, href: `/games/${g.slug}`, locked: true };
    return { slug: g.slug, name: g.name, tier: g.tier, genre: g.style || g.genre, tagline: g.tagline, isNew: g.isNew, art: BANNERS[g.slug] || { src: g.capsule, small: g.capsule, pos: "50% 50%" }, cta, details: `/games/${g.slug}` };
  });
}

// games with a banner of their own lead their row; the rest keep the store's order
const lead = (list) => [...list].sort((a, b) => (BANNERS[b.slug] ? 1 : 0) - (BANNERS[a.slug] ? 1 : 0) || a.order - b.order);

function Welcome() {
  return (
    <section className="flex flex-col lg:flex-row lg:items-end justify-between gap-x-12 gap-y-6" aria-label="Welcome">
      <div className="min-w-0">
        <h1 className="st-h1" style={{ fontSize: "clamp(1.9rem, 3.8vw, 3.2rem)" }}>Big 3D games that open in your browser</h1>
        <p className="st-muted mt-3.5 text-[16.5px] leading-relaxed max-w-[62ch]">Nothing to download. Free games start straight away without an account. Make one when you want to keep your scores and saves.</p>
      </div>
      <div className="flex flex-wrap gap-3 shrink-0">
        <Link href="/games?tier=free" className="st-btn st-btn-primary">Play free games</Link>
        <Link href="/signup" className="st-btn st-btn-ghost">Create an account</Link>
      </div>
    </section>
  );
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

// The banner for a pass the player does not have yet: what it is, what it costs, and the way to it.
function PassBanner({ id, plan, art, games }) {
  const t = TIERS[id];
  const names = games.slice(0, 4).map((g) => g.name);
  const text = {
    power: "The bigger adventures, with stories, bosses and saved progress. Every free game stays yours to play.",
    legend: "The flagship racers, shooters and strategy games, plus everything in Power Pass.",
  }[id];
  if (!names.length) return null;
  return (
    <WideBanner art={art} label={t.name}>
      <h2 className="st-h1" style={{ fontSize: "clamp(2.1rem, 4.4vw, 3.8rem)" }}>{t.name}</h2>
      <p className="mt-3.5 text-[16px] sm:text-[17.5px] leading-relaxed text-[#dbe3f3] max-w-[46ch]">{text}</p>
      <p className="mt-3 text-[15px] font-semibold text-white max-w-[46ch]">Play {names.slice(0, -1).join(", ")}{names.length > 1 ? " and " : ""}{names[names.length - 1]}.</p>
      <div className="mt-6 flex flex-wrap items-center gap-x-5 gap-y-3">
        <Link href="/pricing" className="st-btn st-pass" style={{ "--tc": t.color }}>Get {t.name}</Link>
        {plan?.monthly && <span className="text-[16px]"><b className="st-num text-[1.35rem]">{plan.monthly}</b> <span className="st-muted">a month</span></span>}
      </div>
    </WideBanner>
  );
}

// "Browse by type": one picture tile for each kind of game that has something to play.
function Genres({ games }) {
  const used = new Set();
  const tiles = GENRES.map((g) => {
    const all = lead(games.filter((x) => x.genre === g.id && x.capsule));
    const pick = all.find((x) => !used.has(x.slug));
    if (!pick) return null;
    used.add(pick.slug);
    return { id: g.id, n: games.filter((x) => x.genre === g.id).length, img: BANNERS[pick.slug]?.small || pick.capsule };
  }).filter(Boolean);
  if (tiles.length < 3) return null;
  return (
    <Rail id="genres" title="Browse by type" w="236px" wm="44vw">
      {tiles.map((t) => (
        <Link prefetch={false} key={t.id} href={`/games?genre=${encodeURIComponent(t.id)}`} className="st-genre">
          <SafeImg src={t.img} loading="lazy" decoding="async" draggable="false" fallback={null} />
          <span><b className="st-h3 block">{t.id}</b><small className="text-[13px] text-[#c3cee3]">{t.n} {t.n === 1 ? "game" : "games"}</small></span>
        </Link>
      ))}
    </Rail>
  );
}

function TopPlayers({ board }) {
  if (!board?.length) return null;
  return (
    <section className="st-panel p-5 sm:p-6" aria-label="Top players">
      <div className="flex items-baseline justify-between gap-4">
        <h2 className="st-h2">Top players</h2>
        <Link href="/leaderboard" className="st-link text-[14.5px]">Leaderboard</Link>
      </div>
      <p className="st-muted mt-1 text-[13px]">Points from every game added together.</p>
      <ol className="mt-4 grid divide-y divide-white/10 sm:grid-cols-2 sm:gap-x-10 sm:gap-y-1 sm:divide-y-0 lg:grid-cols-5 lg:gap-x-6">
        {board.slice(0, 5).map((r, i) => (
          <li key={r.userId || r.username} className="flex items-center gap-3 py-2.5">
            <RankMark rank={i + 1} />
            <span className="flex min-w-0 flex-1 items-center justify-between gap-3 lg:block">
              <span className="block truncate font-semibold text-[14.5px]">{r.username}</span>
              <span className="block text-[14px] font-semibold tabular-nums text-accentAmber">{r.total.toLocaleString()}</span>
            </span>
          </li>
        ))}
      </ol>
    </section>
  );
}

function Faq() {
  return (
    <section aria-labelledby="faq-h" className="grid lg:grid-cols-[minmax(0,1fr)_minmax(0,2fr)] gap-x-12 gap-y-5">
      <h2 id="faq-h" className="st-h2">Questions people ask</h2>
      <div className="space-y-2.5">
        {STORE_FAQ.map(([q, a]) => (
          <details key={q} className="st-band group px-5 py-4">
            <summary className="cursor-pointer list-none flex items-center justify-between gap-4 font-semibold text-[16px]">
              {q}
              <span className="text-accentCyan text-xl leading-none transition-transform group-open:rotate-45" aria-hidden>+</span>
            </summary>
            <p className="st-muted text-[14.5px] mt-3 leading-relaxed">{a}</p>
          </details>
        ))}
      </div>
    </section>
  );
}

// The store front page. The public home (/) and the signed-in home (/dashboard) are this same page: signed-out visitors get a short
// welcome and the questions at the bottom; signed-in players get their streak, today's challenges and the games they were playing.
// A full-width banner on top, then rows of games you slide sideways, with a wide pass banner between them.
export default function StoreHome({ games, soon, viewer = null, recent = [], challenges = [], streakDays = 0, countdown = null, tournament = null, plans, board = [], home = "/" }) {
  const slides = buildSlides(games, viewer);
  const of = (tier) => lead(games.filter((g) => g.tier === tier && !g.retro));
  const power = of("power"), legend = of("legend"), free = of("free"), retro = games.filter((g) => g.retro && g.tier === "free");
  const fresh = [...games].filter((g) => g.isNew).sort((a, b) => (BANNERS[b.slug] ? 1 : 0) - (BANNERS[a.slug] ? 1 : 0) || (b.added || "").localeCompare(a.added || "")).slice(0, 8);
  const has = (tier) => !!viewer && (viewer.isAdmin || tierCovers(viewer.tier || "free", tier));
  const cards = (list, extra = {}) => list.map((g) => <GameCard key={g.slug} game={g} showTier={false} {...extra} />);

  return (
    <>
      <HeroBanner slides={slides} />
      <div className="st-container pb-16 sm:pb-20">
        <StoreTabs active="featured" home={home} />
        <div className="mt-7 sm:mt-9 space-y-12 sm:space-y-16">
          {!viewer && <Welcome />}
          {(countdown || tournament || viewer) && (
            <div className="space-y-4">
              {countdown && (
                <Band color="#3ee6e0">
                  <div>
                    <p className="font-bold text-[16px]">{countdown.label || "Launching soon"}</p>
                    <p className="st-muted text-[14.5px]">Browse everything now. Playing opens when the clock reaches zero.</p>
                  </div>
                  <CountdownTimer targetIso={countdown.at} size="md" />
                </Band>
              )}
              {tournament && (
                <Band color="#ffb703">
                  <div>
                    <p className="font-bold text-[16px]">{tournament.name} is live</p>
                    <p className="st-muted text-[14.5px]">Compete on the tournament board while it lasts.</p>
                  </div>
                  <Link href="/tournaments" className="st-btn st-btn-sm st-btn-ghost">Open tournaments</Link>
                </Band>
              )}
              {viewer && <TodayStrip streakDays={streakDays} challenges={challenges} />}
              {viewer && <DailyQuest />}
            </div>
          )}

          {recent.length > 0 && (
            <Rail id="continue" title="Continue playing" w="300px">
              {recent.map((r) => <GameCard key={r.game.slug} game={r.game} showTier={false} progress={r.progress} note={r.note} href={`/games/${r.game.slug}?play=1`} />)}
            </Rail>
          )}
          {fresh.length > 2 && <Rail id="new" title="Just added" href="/games?sort=new" w="420px" wm="80vw">{fresh.map((g) => <GameCard key={g.slug} game={g} showNew={false} />)}</Rail>}

          {!has("power") && <PassBanner id="power" plan={plans?.power} art={ART.crew} games={power} />}
          {power.length > 0 && <Rail id="power-pass" title="Power Pass games" note={has("power") ? "Included in your plan." : undefined} href="/games?tier=power">{cards([...power, ...soon.filter((g) => g.tier === "power")])}</Rail>}
          {free.length > 0 && <Rail id="free" title="Free to play" note="No card and no account needed." href="/games?tier=free">{cards(free)}</Rail>}
          <Genres games={games} />

          {!has("legend") && <PassBanner id="legend" plan={plans?.legend} art={ART.operationblacksite} games={legend} />}
          {legend.length > 0 && <Rail id="legend-pass" title="Legend Pass games" note={has("legend") ? "Included in your plan." : "Try any of these free for 10 minutes."} href="/games?tier=legend">{cards([...legend, ...soon.filter((g) => g.tier === "legend")])}</Rail>}
          {retro.length > 0 && <Rail id="retro" title="Retro" note="Our smaller 2D games, free for everyone." href="/games?tier=retro" w="236px" wm="48vw">{cards(retro)}</Rail>}

          <TopPlayers board={board} />
          {!viewer && <DailyQuest />}
          {!viewer && <Faq />}
        </div>
      </div>
    </>
  );
}
