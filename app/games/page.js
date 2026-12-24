import Navbar from "@/components/Navbar";
import BrowseView from "@/components/store/BrowseView";
import { getGames, getComingSoon } from "@/lib/games";
import { getViewer } from "@/lib/viewer";

export const metadata = {
  title: "All games",
  description: "Every game on Tap & Score: free games, Power Pass adventures and Legend Pass flagships. Play in your browser, no download.",
  alternates: { canonical: "/games" },
};

const str = (v) => (typeof v === "string" ? v.slice(0, 60) : "");
// "retro" was once a section of its own; those games are part of Free now, so old links still work.
const pass = (v) => (v === "retro" ? "free" : ["free", "power", "legend"].includes(v) ? v : "");

// The whole catalogue in one place. Public: nobody needs an account to look around.
export default async function BrowsePage({ searchParams }) {
  const sp = await searchParams;
  const [v, games, soon] = await Promise.all([getViewer(), getGames(), getComingSoon()]);
  return (
    <div className="min-h-screen bg-bgDeep text-textLight">
      <Navbar username={v.username} points={v.points} isAdmin={v.isAdmin} />
      <main className="st-container pt-9 sm:pt-12 pb-20">
        <h1 className="st-h1 mb-6" style={{ fontSize: "clamp(2.1rem, 4.4vw, 3.4rem)" }}>Games</h1>
        <BrowseView games={games.map(lite)} soon={soon.map(lite)} initial={{ tier: pass(sp?.tier), q: str(sp?.q), genre: str(sp?.genre), sort: str(sp?.sort) }} />
      </main>
    </div>
  );
}

// only what a card needs, so the page does not ship every game's long text to the browser
function lite(g) {
  return { slug: g.slug, name: g.name, icon: g.icon, genre: g.genre, style: g.style, tier: g.tier, retro: g.retro, status: g.status, isNew: g.isNew, added: g.added, order: g.order, accentColor: g.accentColor, tagline: g.tagline, tags: g.tags, capsule: g.capsule, underMaintenance: g.underMaintenance };
}
