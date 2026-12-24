import Link from "next/link";
import { getGames, getPopularGames } from "@/lib/games";
import { getLeaderboardRows, getUserOverallRank, getUserGameRank, LEADERBOARD_DISPLAY_LIMIT as LIMIT } from "@/lib/leaderboard";
import { getViewer } from "@/lib/viewer";
import { TIERS as PASS_TIERS } from "@/lib/catalog";
import Navbar from "@/components/Navbar";
import SafeImg from "@/components/store/SafeImg";
import { POSTERS } from "@/lib/banners";
import CommunityTabs from "@/components/store/CommunityTabs";
import BoardPicker from "@/components/store/BoardPicker";
import CountryTag from "@/components/CountryTag";
import PremiumBadge from "@/components/PremiumBadge";
import ShareRankButton from "@/components/ShareRankButton";
import { NO_BOARD, extraBoardByKey, extraBoardsOf } from "@/lib/boards";

// Always built fresh for every visit — never a saved copy — so scores
// and "Most played" are current the moment the page opens.
export const dynamic = "force-dynamic";
export const revalidate = 0;

export const metadata = {
  title: "Leaderboard",
  description: "Who is on top at Tap & Score: the overall ranking and the best scores in every game.",
  alternates: { canonical: "/leaderboard" },
};

// the boards one game has: its own, plus any extra boards inside it (Midnight Burn: Mumbai Drift and Tokyo Drift)
function boardsOf(g) {
  const extras = extraBoardsOf(g.slug);
  return [{ key: g.slug, label: extras.length ? `${g.name} · ${extras[0].baseName}` : g.name }, ...extras.map((b) => ({ key: b.key, label: `${g.name} · ${b.name}` }))];
}

export default async function LeaderboardPage({ searchParams }) {
  const { game: gameParam } = await searchParams;
  const activeGame = gameParam || "overall";

  const v = await getViewer();
  const { user } = v; // anyone may look; only "your place" needs an account

  const [games, rows, popularGames, myRankResult] = await Promise.all([
    getGames(),
    getLeaderboardRows(activeGame),
    getPopularGames(5),
    !user ? null : activeGame === "overall" ? getUserOverallRank(user.id) : getUserGameRank(user.id, activeGame),
  ]);

  // "Overall" first, then the games grouped by pass in the same order as the store (Free, Power Pass, Legend Pass)
  const groups = [
    { label: null, items: [{ key: "overall", label: "All games" }] },
    ...["free", "power", "legend"]
      .map((k) => ({ label: PASS_TIERS[k].name, color: PASS_TIERS[k].color, items: games.filter((g) => g.tier === k && !NO_BOARD.has(g.slug)).flatMap(boardsOf) }))
      .filter((g) => g.items.length > 0),
  ];

  const activeGameDef = games.find((g) => g.slug === activeGame);
  const activeExtra = extraBoardByKey(activeGame);
  const extraParent = activeExtra && games.find((g) => g.slug === activeExtra.base);
  const baseExtras = activeGameDef ? extraBoardsOf(activeGameDef.slug) : [];
  const title = activeGame === "overall" ? "All games" : activeExtra ? `${extraParent?.name || activeExtra.base} · ${activeExtra.name}` : baseExtras.length ? `${activeGameDef.name} · ${baseExtras[0].baseName}` : activeGameDef?.name || activeGame;
  const playSlug = activeGameDef?.slug || extraParent?.slug || null;
  // A dedicated rank lookup, not a search through the displayed rows — this is what keeps "your rank" accurate even when you're
  // outside the top 100 shown below.
  const myRank = myRankResult?.rank || null;
  const myTotal = myRankResult ? (myRankResult.total ?? myRankResult.score) : null;

  const here = activeGame === "overall" ? "/leaderboard" : `/leaderboard?game=${activeGame}`;
  const top = rows.slice(0, 3), rest = rows.slice(3, LIMIT);

  return (
    <div className="min-h-screen bg-bgDeep text-textLight">
      <Navbar username={v.username} points={v.points} isAdmin={v.isAdmin} />
      <main className="st-container pt-9 sm:pt-12 pb-20">
        <div className="flex flex-wrap items-end justify-between gap-x-8 gap-y-5">
          <div>
            <h1 className="st-h1" style={{ fontSize: "clamp(2.1rem, 4.4vw, 3.4rem)" }}>Leaderboard</h1>
            <p className="st-muted mt-3 text-[17px]">{activeGame === "overall" ? "Your best score in every game, added together." : `The best score each player has made in ${title}.`}</p>
          </div>
          <CommunityTabs active="leaderboard" />
        </div>

        <div className="mt-8 grid gap-x-12 gap-y-12 lg:grid-cols-[minmax(0,1fr)_320px] items-start">
          <div className="min-w-0">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <BoardPicker groups={groups} active={activeGame} />
              {playSlug && <Link href={`/games/${playSlug}`} className="st-btn st-btn-ghost">Play this game</Link>}
            </div>

            <div className="mt-4 flex flex-wrap items-center justify-between gap-x-6 gap-y-3 rounded-[14px] px-5 py-4" style={{ background: "rgba(62, 230, 224, 0.1)" }}>
              {!user ? (
                <>
                  <p className="text-[16px] text-white">Want your name here? A free account saves your scores.</p>
                  <span className="flex gap-3"><Link href={`/signup?next=${encodeURIComponent(here)}`} className="st-btn st-btn-primary st-btn-sm">Create an account</Link><Link href={`/login?next=${encodeURIComponent(here)}`} className="st-btn st-btn-ghost st-btn-sm">Log in</Link></span>
                </>
              ) : myRank ? (
                <>
                  <p className="text-[17px] text-white">You are <b className="st-num text-[1.35rem] mx-1" style={{ color: "#3ee6e0" }}>number {myRank.toLocaleString()}</b> with <span className="tabular-nums font-semibold">{Number(myTotal).toLocaleString()}</span></p>
                  <ShareRankButton rank={myRank} total={myTotal} boardName={title} />
                </>
              ) : (
                <p className="text-[16px] text-white">You have no score here yet. Finish one round and you are on the board.</p>
              )}
            </div>

            {rows.length === 0 ? (
              <div className="py-20 text-center">
                <p className="st-h2">Nobody has scored here yet</p>
                <p className="st-muted mt-2 text-[16px]">The first score takes number one.</p>
              </div>
            ) : (
              <>
                <ol className="st-podium" aria-label="Top three">
                  {top.map((r, i) => (
                    <li key={r.userId} data-place={i + 1}>
                      <span className="st-num st-podium-n">{i + 1}</span>
                      <span className="flex items-center justify-center max-w-full"><CountryTag code={r.country} /><Name row={r} me={v.username} className="truncate text-[17px] sm:text-[19px] font-bold" /></span>
                      <span className="tabular-nums text-[15px] st-muted">{r.total.toLocaleString()}</span>
                    </li>
                  ))}
                </ol>
                {rest.length > 0 && (
                  <ol className="mt-4" start={4}>
                    {rest.map((r, i) => (
                      <li key={r.userId} className="flex items-center gap-4 px-4 py-3 text-[16px] rounded-[10px]" style={r.username === v.username ? { background: "rgba(62, 230, 224, 0.1)" } : i % 2 ? undefined : { background: "#0f1828" }}>
                        <span className="w-8 text-right tabular-nums st-muted">{i + 4}</span>
                        <span className="flex min-w-0 flex-1 items-center"><CountryTag code={r.country} />{r.isPremium && <PremiumBadge />}<Name row={r} me={v.username} className="truncate font-semibold" /></span>
                        <span className="tabular-nums font-semibold text-white">{r.total.toLocaleString()}</span>
                      </li>
                    ))}
                  </ol>
                )}
              </>
            )}
          </div>

          {popularGames.length > 0 && (
            <aside aria-labelledby="pop-h">
              <h2 id="pop-h" className="st-h2">Most played</h2>
              <ul className="mt-4 space-y-1">
                {popularGames.map((g) => (
                  <li key={g.slug}>
                    <Link prefetch={false} href={`/games/${g.slug}`} className="flex items-center gap-4 rounded-[10px] p-2 -mx-2 hover:bg-white/5">
                      <span className="relative block w-[52px] h-[68px] shrink-0 overflow-hidden rounded-md bg-[#1a2540]"><SafeImg src={POSTERS.has(g.slug) ? `/posters/${g.slug}.webp` : g.capsule} alt="" loading="lazy" className="absolute inset-0 w-full h-full object-cover" fallback={null} /></span>
                      <span className="min-w-0"><b className="block truncate text-[16px] text-white">{g.name}</b><span className="st-muted text-[14px]">{Number(g.plays).toLocaleString()} {g.plays === 1 ? "play" : "plays"}</span></span>
                    </Link>
                  </li>
                ))}
              </ul>
            </aside>
          )}
        </div>
      </main>
    </div>
  );
}

function Name({ row, me, className }) {
  const you = me && row.username === me ? " (you)" : "";
  return row.username && row.username !== "player"
    ? <Link prefetch={false} href={`/players/${encodeURIComponent(row.username)}`} className={`${className} text-white hover:underline underline-offset-4`}>{row.username}{you}</Link>
    : <span className={`${className} text-white`}>{row.username}</span>;
}
