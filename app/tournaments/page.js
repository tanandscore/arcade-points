import Link from "next/link";
import Navbar from "@/components/Navbar";
import TournamentCountdown from "@/components/TournamentCountdown";
import PageHeader from "@/components/store/PageHeader";
import SafeImg from "@/components/store/SafeImg";
import { POSTERS } from "@/lib/banners";
import RankMark from "@/components/store/RankMark";
import { hasAnySubscription } from "@/lib/access";
import { getTournaments, getTournamentStandings, getTournamentWinners, isDuelGame } from "@/lib/tournaments";
import { getGames } from "@/lib/games";
import { getViewer } from "@/lib/viewer";

export const metadata = {
  title: "Tournaments",
  alternates: { canonical: "/tournaments" },
  description: "Weekly and monthly tournaments on Tap & Score — schedule, standings, and announcements.",
};

// Forces this page to always render at request time on the Cloudflare
// Worker, never prerendered as static HTML during the build. This is
// the actual fix for the real build failure this caused: getTournaments()
// and getTournamentStandings() (lib/tournaments.js) use the service-role
// Supabase client, which — unlike the cookie-based client getGames()
// elsewhere uses — gives Next.js no automatic signal that this route
// needs per-request rendering. Without this, Next.js tried to prerender
// the page during `next build`, which meant actually calling those
// functions at BUILD time — and the service-role key isn't available
// during Cloudflare's build step (only at runtime), so the build failed
// with "supabaseKey is required."
export const dynamic = "force-dynamic";

const fmtDay = (iso) => new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });

// Deliberately public, no auth check that blocks access — same
// reasoning as /pricing: people should be able to see what's running
// before they sign up. The viewer lookup below is optional (never
// redirects), used only to power the top bar correctly for a signed-in
// visitor and to know whether to show "Play now" or an upgrade
// prompt next to each tournament's games.
export default async function TournamentsPage() {
  const v = await getViewer();
  let subscribed = false;
  if (v.user) subscribed = v.isAdmin ? true : await hasAnySubscription(v.supabase, v.user.id, v.profile);

  // Deliberately the default getGames() (excludes admin_test_only
  // games) — this page is public, and a test-only game accidentally
  // added to a tournament shouldn't leak its name/icon to visitors
  // who aren't supposed to know it exists yet. It'll just fall back
  // to showing the raw slug, which is a fair signal to the admin to
  // publish the game or remove it from the tournament.
  const [tournaments, games] = await Promise.all([getTournaments(), getGames()]);
  const gameBySlug = Object.fromEntries(games.map((g) => [g.slug, g]));

  const active = tournaments.filter((t) => t.status === "active");
  const upcoming = tournaments.filter((t) => t.status === "upcoming");
  // Capped at the most recent 15, not "every ended tournament ever" —
  // the same reasoning the leaderboard already uses elsewhere: at
  // real scale that becomes an unbounded, ever-growing query and
  // page. Filtered by show_in_winners_list, the admin's per-tournament
  // control over what's public without deleting the underlying data.
  const pastForWinners = tournaments
    .filter((t) => t.status === "ended" && t.show_in_winners_list !== false)
    .slice(-15)
    .reverse();

  const standingsByTournament = {};
  for (const t of [...active, ...pastForWinners]) {
    standingsByTournament[t.id] = await getTournamentStandings(t);
  }

  const live = active.length > 0;

  return (
    <div className="min-h-screen bg-bgDeep text-textLight">
      <Navbar username={v.username} points={v.points} isAdmin={v.isAdmin} />
      <main className="st-container pb-20">
        <PageHeader
          art="soundingglass"
          title="Tournaments"
          sub={live ? `${active.length === 1 ? "One is" : `${active.length} are`} running right now.` : upcoming.length ? "The next one is on its way." : "No tournament is running right now. This is how they work when one starts."}
          right={!subscribed ? <Link href="/pricing" className="st-btn st-btn-primary">Get a pass to play</Link> : null}
        />

        {active.map((t) => <LiveTournament key={t.id} t={t} gameBySlug={gameBySlug} standings={standingsByTournament[t.id]} subscribed={subscribed} me={v.user?.id} />)}

        {upcoming.length > 0 && (
          <section className="mt-14" aria-labelledby="next-h">
            <h2 id="next-h" className="st-h2">Coming up</h2>
            <ul className="mt-5 grid gap-4 lg:grid-cols-2">
              {upcoming.map((t) => (
                <li key={t.id} className="st-panel p-6 sm:p-7 flex flex-wrap items-start justify-between gap-6">
                  <div className="min-w-0 flex-1 basis-[240px]">
                    <h3 className="st-h2">{t.name}</h3>
                    {t.description && <p className="st-muted mt-2 text-[16px]">{t.description}</p>}
                    <p className="mt-3 text-[15px] font-semibold text-white">{(t.game_slugs || []).map((slug) => gameBySlug[slug]?.name || slug).join(", ")}</p>
                  </div>
                  <div><p className="mb-3 text-[14.5px] st-muted">Starts in</p><TournamentCountdown targetIso={t.starts_at} size="md" align="start" /></div>
                </li>
              ))}
            </ul>
          </section>
        )}

        <section className="mt-14" aria-labelledby="how-h">
          <h2 id="how-h" className="st-h2">How it works</h2>
          <ol className="mt-5 grid gap-x-10 gap-y-8 md:grid-cols-3">
            {[
              ["Have a pass", "Power Pass or Legend Pass lets you enter. Watching the standings is free for everyone."],
              ["Play the chosen game", "Open it from this page while the clock is running. Play as many times as you like; only your best score counts."],
              ["Finish on top", "When the clock reaches zero, the best score wins the title and the winner's name stays on this page. There are no cash prizes."],
            ].map(([h, p], i) => (
              <li key={h}>
                <span className="st-num text-[2.6rem] leading-none text-accentCyan">{i + 1}</span>
                <h3 className="st-h3 mt-3 !text-[1.25rem]">{h}</h3>
                <p className="st-muted mt-2 text-[16px] leading-relaxed">{p}</p>
              </li>
            ))}
          </ol>
        </section>

        {pastForWinners.length > 0 && (
          <section className="mt-14 max-w-3xl" aria-labelledby="past-h">
            <h2 id="past-h" className="st-h2">Past winners</h2>
            <ul className="mt-4 divide-y divide-white/10">
              {pastForWinners.map((t) => {
                const winners = getTournamentWinners(standingsByTournament[t.id]);
                const list = (t.game_slugs || []).filter((slug) => winners[slug]);
                return (
                  <li key={t.id} className="py-4 flex flex-wrap items-baseline justify-between gap-x-6 gap-y-2">
                    <span><b className="text-[17px] text-white">{t.name}</b><span className="st-muted ml-3 text-[14.5px]">{fmtDay(t.ends_at)}</span></span>
                    <span className="text-[15.5px] st-muted">
                      {list.length === 0 ? "No scores" : list.map((slug, i) => <span key={slug}>{i > 0 && ", "}<b style={{ color: "#ffb703" }}>{winners[slug].username}</b> in {gameBySlug[slug]?.name || slug}</span>)}
                    </span>
                  </li>
                );
              })}
            </ul>
          </section>
        )}
      </main>
    </div>
  );
}

// A tournament that is running: how long is left, which game, who leads, and one button.
function LiveTournament({ t, gameBySlug, standings, subscribed, me }) {
  return (
    <section className="mt-10 first-of-type:mt-6" aria-label={t.name}>
      <div className="flex flex-wrap items-end justify-between gap-x-10 gap-y-5">
        <div className="min-w-0">
          <p className="text-[15.5px] font-semibold text-accentCyan flex items-center gap-2"><i className="h-2.5 w-2.5 animate-pulse rounded-full bg-accentCyan" aria-hidden />Live now</p>
          <h2 className="st-h1 mt-2" style={{ fontSize: "clamp(1.8rem, 3.6vw, 2.8rem)" }}>{t.name}</h2>
          {(t.announcement || t.description) && <p className="mt-2.5 text-[17px] st-muted max-w-[60ch]">{t.announcement || t.description}</p>}
        </div>
        <div><p className="mb-3 text-[14.5px] st-muted">Ends in</p><TournamentCountdown targetIso={t.ends_at} size="lg" align="start" /></div>
      </div>
      <div className="mt-7 grid gap-4 lg:grid-cols-2">
        {(t.game_slugs || []).map((slug) => {
          const g = gameBySlug[slug];
          const rows = standings?.[slug] || [];
          const mine = me ? rows.findIndex((r) => r.userId === me) : -1;
          return (
            <article key={slug} className="st-panel overflow-hidden flex">
              {g && <div className="relative w-[34%] max-w-[210px] shrink-0 bg-[#1a2540]"><SafeImg src={POSTERS.has(slug) ? `/posters/${slug}.webp` : g.capsule} alt="" className="absolute inset-0 w-full h-full object-cover" fallback={null} /></div>}
              <div className="min-w-0 flex-1 p-5 sm:p-6 flex flex-col">
                <h3 className="st-h2">{g?.name || slug}</h3>
                <p className="st-muted mt-1 text-[14.5px]">{isDuelGame(slug) ? "Most wins takes it" : "Best score takes it"}</p>
                {rows.length === 0 ? <p className="mt-4 text-[16px] text-white">No scores yet. The first one leads.</p> : (
                  <ol className="mt-3 space-y-0.5">
                    {rows.slice(0, 5).map((r, i) => (
                      <li key={r.userId} className="flex items-center gap-3 py-1 text-[15.5px]"><RankMark rank={i + 1} /><span className="min-w-0 flex-1 truncate font-semibold text-white">{r.username}{i === mine ? " (you)" : ""}</span><span className="tabular-nums st-muted">{r.value.toLocaleString()}</span></li>
                    ))}
                  </ol>
                )}
                {mine >= 5 && <p className="mt-2 text-[15px] text-accentCyan font-semibold">You are number {mine + 1} with {rows[mine].value.toLocaleString()}</p>}
                {g && <div className="mt-auto pt-5"><Link href={subscribed ? `/games/${slug}?via=tournament` : "/pricing"} className="st-btn st-btn-primary">{subscribed ? "Play now" : "Get a pass to play"}</Link></div>}
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}
