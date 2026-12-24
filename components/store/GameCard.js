import Link from "next/link";
import SafeImg from "./SafeImg";
import { DrawnArt } from "./Capsule";
import { POSTERS } from "@/lib/banners";
import { TIERS } from "@/lib/catalog";

// One game, shown as a tall poster with its name on the picture. That is all a shelf needs; anything extra has to earn its place:
//   showTier   the small pass label (hidden inside a row that already is "Power Pass")
//   progress   0..1, a bar along the bottom (continue playing, library)
//   note       one line under the name instead of the kind of game ("Best 12,400")
export default function GameCard({ game: g, showTier = true, progress = null, note = null, priority = false, href, showNew = true }) {
  const soon = g.status === "soon";
  const t = TIERS[g.tier];
  const art = POSTERS.has(g.slug) ? `/posters/${g.slug}.webp` : soon ? null : g.capsule;
  const drawn = <DrawnArt accent={g.accentColor} icon={g.icon} />;
  return (
    <Link prefetch={false} href={href || `/games/${g.slug}`} className="st-poster">
      {art ? <SafeImg src={art} alt="" loading={priority ? "eager" : "lazy"} decoding="async" width="600" height="800" draggable="false" fallback={drawn} /> : drawn}
      <span className="st-poster-shade" />
      {soon ? <span className="st-label st-label-new">Coming soon</span>
        : g.underMaintenance ? <span className="st-label" style={{ background: "#ffb703" }}>Updating</span>
        : showTier ? <span className="st-label" style={{ background: t.color }}>{t.name}</span>
        : g.isNew && showNew ? <span className="st-label st-label-new">New</span> : null}
      <span className="st-poster-text">
        <b>{g.name}</b>
        <small>{note || g.style || g.genre}</small>
      </span>
      {progress != null && <span className="st-progress" aria-hidden><i style={{ width: `${Math.max(0, Math.min(1, progress)) * 100}%` }} /></span>}
    </Link>
  );
}
