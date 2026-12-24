import Navbar from "@/components/Navbar";
import StoreTabs from "@/components/store/StoreTabs";
import BrowseView from "@/components/store/BrowseView";
import { getGames, getComingSoon } from "@/lib/games";
import { getViewer } from "@/lib/viewer";
import { TIERS } from "@/lib/catalog";
import { PageBanner } from "@/components/store/WideBanner";
import { ART } from "@/lib/banners";

export const metadata = {
  title: "Browse games",
  description: "Every game on Tap & Score: free platformers and physics puzzles, Power Pass action games, and four 3D flagships. Play in your browser, no download.",
  alternates: { canonical: "/games" },
};

const TIER_IDS = ["free", "power", "legend", "retro"];

// The whole catalogue in one place. Public: nobody needs an account to look around.
export default async function BrowsePage({ searchParams }) {
  const sp = await searchParams;
  const tier = TIER_IDS.includes(sp?.tier) ? sp.tier : null;
  const [v, games, soon] = await Promise.all([getViewer(), getGames(), getComingSoon()]);
  const t = tier === "retro" ? { name: "Retro", color: "#e0a458" } : tier ? TIERS[tier] : null;
  const heading = t ? (tier === "free" ? "Free games" : tier === "retro" ? "Retro games" : `${t.name} games`) : "All games";
  const blurb = t
    ? tier === "retro"
      ? "Every 2D game, free for everyone: action, shooters, fighters, RPGs, puzzles and more. No card, no catch."
      : tier === "free"
      ? "Our free 3D games. Play right away. No card, no catch."
      : tier === "power"
      ? "Bigger, deeper games with bosses and many levels. Power Pass also includes every Free game."
      : "The flagship 3D games. Legend Pass also includes every Power Pass and Free game. Laptop or desktop."
    : "Everything on Tap & Score, from quick free games to full 3D flagships.";

  return (
    <div className="min-h-screen bg-bgDeep text-textLight">
      <Navbar username={v.username} points={v.points} isAdmin={v.isAdmin} />
      <main className="st-container pb-16">
        <PageBanner art={{ free: ART.starbreak, power: ART.crew, legend: ART.operationblacksite, retro: ART.retro }[tier] || ART.dustwater} title={heading} sub={blurb} />
        <div className="-mt-4 mb-5"><StoreTabs active={tier || "all"} home={v.user ? "/dashboard" : "/"} /></div>
        <BrowseView
          key={tier || "all"}
          games={games.map(lite)}
          soon={soon.map(lite)}
          tier={tier}
          initial={{ q: str(sp?.q), genre: str(sp?.genre), sort: str(sp?.sort) }}
        />
      </main>
    </div>
  );
}

const str = (v) => (typeof v === "string" ? v.slice(0, 60) : "");
// only what a card needs, so the page does not ship every game's long text to the browser
function lite(g) {
  return { slug: g.slug, name: g.name, icon: g.icon, genre: g.genre, style: g.style, tier: g.tier, retro: g.retro, tierName: g.tierName, status: g.status, isNew: g.isNew, added: g.added, order: g.order, accentColor: g.accentColor, tagline: g.tagline, tags: g.tags, capsule: g.capsule, free: g.free, underMaintenance: g.underMaintenance };
}
