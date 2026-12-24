import Pic from "./Pic";

// A wide picture banner between two rows, or (page) the edge-to-edge banner at the top of an inner page.
export default function WideBanner({ art, children, label }) {
  return (
    <section className="st-banner" aria-label={label}>
      <Pic art={art} />
      <div className="st-banner-shade" />
      <div className="st-banner-body">{children}</div>
    </section>
  );
}

export function PageBanner({ art, title, sub, right }) {
  return (
    <header className="st-banner st-pagebanner">
      <Pic art={art} eager />
      <div className="st-banner-shade" />
      <div className="st-container relative z-[1] pb-7 pt-16 flex flex-wrap items-end justify-between gap-x-8 gap-y-4">
        <div className="min-w-0 max-w-3xl">
          <h1 className="st-h1" style={{ fontSize: "clamp(2.2rem, 5vw, 4rem)" }}>{title}</h1>
          {sub && <p className="mt-3 text-[16px] sm:text-[17.5px] leading-relaxed text-[#dbe3f3] max-w-[60ch]">{sub}</p>}
        </div>
        {right}
      </div>
    </header>
  );
}
