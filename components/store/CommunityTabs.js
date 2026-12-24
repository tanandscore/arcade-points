import Link from "next/link";

// The switch between the two ranking pages. Other pages that still pass a name here simply show nothing.
const TABS = [["leaderboard", "Leaderboard", "/leaderboard"], ["hall", "Hall of Fame", "/hall-of-fame"]];

export default function CommunityTabs({ active }) {
  if (!TABS.some(([k]) => k === active)) return null;
  return (
    <nav aria-label="Rankings" className="st-switch">
      {TABS.map(([key, label, href]) => <Link key={key} href={href} aria-current={active === key ? "page" : undefined}>{label}</Link>)}
    </nav>
  );
}
