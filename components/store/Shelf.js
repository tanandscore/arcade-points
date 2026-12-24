import Link from "next/link";

// A titled row of games.
export default function Shelf({ id, title, note, href, hrefLabel = "See all", children, className = "" }) {
  return (
    <section id={id} className={`scroll-mt-24 ${className}`}>
      <div className="flex items-end justify-between gap-4 mb-4">
        <div className="min-w-0">
          <h2 className="st-h2">{title}</h2>
          {note && <p className="st-muted text-[15.5px] mt-1.5 max-w-[60ch]">{note}</p>}
        </div>
        {href && (
          <Link href={href} className="st-textlink shrink-0">
            {hrefLabel}
          </Link>
        )}
      </div>
      <div className="st-grid">{children}</div>
    </section>
  );
}
