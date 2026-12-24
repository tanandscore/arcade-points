import { redirect } from "next/navigation";
import Link from "next/link";
import { getHallOfFame, HALL_OF_FAME_THRESHOLD } from "@/lib/leaderboard";
import { getViewer } from "@/lib/viewer";
import Navbar from "@/components/Navbar";
import CommunityTabs from "@/components/store/CommunityTabs";
import RankMark from "@/components/store/RankMark";
import CountryTag from "@/components/CountryTag";

export const metadata = {
  title: "Hall of Fame",
  alternates: { canonical: "/hall-of-fame" },
};

export default async function HallOfFamePage() {
  const v = await getViewer();
  if (!v.user) redirect("/login?next=/hall-of-fame");
  const members = await getHallOfFame();

  return (
    <div className="min-h-screen bg-bgDeep text-textLight">
      <Navbar username={v.username} points={v.points} isAdmin={v.isAdmin} />
      <main className="st-container pt-9 sm:pt-12 pb-20">
        <div className="flex flex-wrap items-end justify-between gap-x-8 gap-y-5">
          <div>
            <h1 className="st-h1" style={{ fontSize: "clamp(2.1rem, 4.4vw, 3.4rem)" }}>Hall of Fame</h1>
            <p className="st-muted mt-3 text-[17px] max-w-[60ch]">For players who have earned {HALL_OF_FAME_THRESHOLD.toLocaleString("en-US")} points or more over their whole career.</p>
          </div>
          <CommunityTabs active="hall" />
        </div>

        <div className="mt-8 max-w-3xl">
          {members.length === 0 ? (
            <div className="st-band px-6 py-12 text-center">
              <p className="st-h2">The wall is still empty</p>
              <p className="st-muted mx-auto mt-2 max-w-md text-[16px]">Nobody has reached it yet. The first name could be yours.</p>
              <Link href="/leaderboard" className="st-btn st-btn-ghost st-btn-sm mt-5">See the leaderboard</Link>
            </div>
          ) : (
            <ol className="st-panel divide-y divide-white/10 overflow-hidden">
              {members.map((m, i) => (
                <li key={m.id} className="flex items-center gap-3 px-5 py-3.5 text-[15px]">
                  <RankMark rank={i + 1} />
                  <span className="flex min-w-0 flex-1 items-center">
                    <CountryTag code={m.country} />
                    {m.username ? (
                      <Link href={`/players/${encodeURIComponent(m.username)}`} className="truncate font-semibold text-[#f4f7fd] hover:underline">{m.username}</Link>
                    ) : (
                      <span className="truncate font-semibold text-[#f4f7fd]">player</span>
                    )}
                  </span>
                  <span className="font-semibold tabular-nums text-accentAmber">{(Number(m.lifetime_points) || 0).toLocaleString()}</span>
                </li>
              ))}
            </ol>
          )}
        </div>
      </main>
    </div>
  );
}
