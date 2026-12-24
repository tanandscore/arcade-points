import { FAQ } from "@/lib/faq";

export default function Faq() {
  return (
    <section aria-labelledby="faq-h">
      <h2 id="faq-h" className="st-h2">Questions</h2>
      <div className="mt-3 grid lg:grid-cols-2 gap-x-12">
        {FAQ.map(([q, a]) => (
          <details key={q} className="group border-b border-white/10 py-4">
            <summary className="cursor-pointer list-none flex items-center justify-between gap-4 font-semibold text-[16.5px] text-white [&::-webkit-details-marker]:hidden">
              {q}
              <span className="text-[#aab6cf] text-2xl leading-none transition-transform group-open:rotate-45" aria-hidden>+</span>
            </summary>
            <p className="st-muted text-[15.5px] mt-2.5 leading-relaxed max-w-[62ch]">{a}</p>
          </details>
        ))}
      </div>
    </section>
  );
}
