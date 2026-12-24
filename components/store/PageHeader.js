import { PageBanner } from "./WideBanner";
import { ART } from "@/lib/banners";

// The banner every inner page opens with (Leaderboard, Hall of Fame, Tournaments, ...): a picture, a big plain title, one line under it,
// and room on the right for a button. `art` names a picture in lib/banners.js.
export default function PageHeader({ title, sub, right, art = "dustwater" }) {
  return <PageBanner art={ART[art] || ART.dustwater} title={title} sub={sub} right={right} />;
}
