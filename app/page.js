import { redirect } from "next/navigation";
import Navbar from "@/components/Navbar";
import StoreHome from "@/components/store/StoreHome";
import { getGames, getComingSoon, getPassPlans } from "@/lib/games";
import { getLeaderboardRows } from "@/lib/leaderboard";
import { getTournaments, pickTournament } from "@/lib/tournaments";
import { getViewer } from "@/lib/viewer";

// The public front page: the same storefront a signed-in player sees, with a short welcome strip on top.
// Signed-in players never see this page; they go straight to their store.
export default async function LandingPage() {
  const v = await getViewer();
  if (v.user) redirect("/dashboard");

  const [games, soon, plans, board, tournaments, { data: siteSettings }] = await Promise.all([
    getGames(),
    getComingSoon(),
    getPassPlans(),
    getLeaderboardRows("overall", 5).catch(() => []),
    getTournaments().catch(() => []),
    v.supabase.from("site_settings").select("launch_countdown_at, launch_countdown_label").eq("id", 1).maybeSingle(),
  ]);
  const countdown = siteSettings?.launch_countdown_at && new Date(siteSettings.launch_countdown_at) > new Date()
    ? { at: siteSettings.launch_countdown_at, label: siteSettings.launch_countdown_label }
    : null;

  return (
    <div className="min-h-screen bg-bgDeep text-textLight">
      <Navbar username={null} points={0} isAdmin={false} />
      <StoreHome games={games} soon={soon} viewer={null} countdown={countdown} tournament={pickTournament(tournaments)} plans={plans} board={board} />
    </div>
  );
}
