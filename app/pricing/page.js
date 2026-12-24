import Link from "next/link";
import Navbar from "@/components/Navbar";
import PassCompare from "@/components/store/PassCompare";
import Faq from "@/components/store/Faq";
import { FAQ } from "@/lib/faq";
import { bestFirst } from "@/lib/banners";
import { getGames, getPassPlans } from "@/lib/games";
import { getViewer } from "@/lib/viewer";

export const metadata = {
  title: "Passes and pricing",
  alternates: { canonical: "/pricing" },
  description: "Tap & Score passes: free games for everyone, Power Pass for the big story and action games, and Legend Pass for every game on the site. Cancel any time.",
};

const FAQ_LD = { "@context": "https://schema.org", "@type": "FAQPage", mainEntity: FAQ.map(([q, a]) => ({ "@type": "Question", name: q, acceptedAnswer: { "@type": "Answer", text: a } })) };

// Deliberately public, with no login wall: payment providers (and good manners) require that what each plan costs and includes is
// visible before anyone creates an account. A signed-in player gets real checkout buttons; a visitor is sent to sign up first.
export default async function PricingPage() {
  const [v, games, plans] = await Promise.all([getViewer(), getGames(), getPassPlans()]);
  const lite = [...games].sort(bestFirst).map((g) => ({ slug: g.slug, name: g.name, tier: g.tier }));

  return (
    <div className="min-h-screen bg-bgDeep text-textLight">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(FAQ_LD) }} />
      <Navbar username={v.username} points={v.points} isAdmin={v.isAdmin} />
      <main className="st-container pt-12 sm:pt-16 pb-20">
        <header className="text-center mb-8">
          <h1 className="st-h1" style={{ fontSize: "clamp(2.4rem, 5.6vw, 4.4rem)" }}>Pick your pass</h1>
          <p className="st-muted mt-4 text-[17px] sm:text-[18.5px]">Each pass includes everything before it.</p>
        </header>
        <PassCompare games={lite} plans={plans} userId={v.user?.id || null} current={v.isAdmin ? "legend" : v.tier} />
        <div className="mt-16"><Faq /></div>
        <p className="st-muted text-[14.5px] mt-10">
          Anything else? Email <a href="mailto:info@tapandscore.com" className="st-link">info@tapandscore.com</a>, or read the <Link href="/refund-policy" className="st-link">refund policy</Link> and <Link href="/terms" className="st-link">terms</Link>.
        </p>
      </main>
    </div>
  );
}
