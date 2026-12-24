import Link from "next/link";
import RankMark from "./RankMark";
import { ART } from "@/lib/banners";
import TournamentCountdown from "@/components/TournamentCountdown";

// "Compete": the leaderboard and the tournament side by side, each with one sentence that says how it works.
export default function CompeteBand({ board = [], tournament = null }) {
  const live = tournament?.status === "active";
  return (
    <section aria-labelledby="compete-h">
      <h2 id="compete-h" className="st-h2">Compete</h2>
      <div className="mt-5 grid gap-4 lg:grid-cols-2">
        <div className="st-panel p-6 sm:p-8 flex flex-col">
          <h3 className="st-h2">Leaderboard</h3>
          <p className="st-muted mt-2 text-[16px] leading-relaxed">Your best score in every game, added together.</p>
          {board.length > 0 && (
            <ol className="mt-5 space-y-1">
              {board.slice(0, 5).map((r, i) => (
                <li key={r.userId || r.username} className="flex items-center gap-3.5 py-1.5 text-[16px]">
                  <RankMark rank={i + 1} />
                  <span className="min-w-0 flex-1 truncate font-semibold text-white">{r.username}</span>
                  <span className="tabular-nums st-muted">{r.total.toLocaleString()}</span>
                </li>
              ))}
            </ol>
          )}
          <div className="mt-auto pt-6"><Link href="/leaderboard" className="st-btn st-btn-ghost">See the full board</Link></div>
        </div>
        <div className="st-panel relative overflow-hidden isolate p-6 sm:p-8 flex flex-col min-h-[330px]">
          <img src={ART.soundingglass.small} alt="" loading="lazy" decoding="async" className="absolute inset-0 -z-20 w-full h-full object-cover" style={{ objectPosition: "60% 50%" }} />
          <span className="absolute inset-0 -z-10" style={{ background: "linear-gradient(90deg, rgba(11,18,32,.94) 0%, rgba(11,18,32,.78) 45%, rgba(11,18,32,.2) 100%)" }} />
          <h3 className="st-h2">Tournaments</h3>
          <p className="mt-2 max-w-[38ch] text-[16px] leading-relaxed text-[#dbe3f3]">Play the chosen game before the clock runs out. The best score wins the title.</p>
          {tournament ? (
            <div className="mt-6">
              <p className="text-[15px] font-semibold" style={{ color: live ? "#3ee6e0" : "#ffb703" }}>{live ? "Live now, ends in" : "Next one starts in"}</p>
              <p className="st-h2 mt-1 mb-4">{tournament.name}</p>
              <TournamentCountdown targetIso={live ? tournament.ends_at : tournament.starts_at} size="lg" align="start" />
            </div>
          ) : (
            <p className="mt-6 text-[17px] text-white">No tournament is running today.</p>
          )}
          <div className="mt-auto pt-6"><Link href="/tournaments" className="st-btn st-btn-ghost">{live ? "Join the tournament" : "How tournaments work"}</Link></div>
        </div>
      </div>
    </section>
  );
}
