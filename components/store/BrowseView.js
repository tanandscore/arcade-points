"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import GameCard from "./GameCard";
import { SearchIcon, CloseIcon } from "./Icons";
import { GENRES, TIERS } from "@/lib/catalog";
import { bestFirst } from "@/lib/banners";

// Every game, with one row of controls: which pass, what kind, search. The choices are kept in the address bar, so a view can be shared.
const PASSES = [["", "All"], ["free", TIERS.free.name], ["power", TIERS.power.name], ["legend", TIERS.legend.name]];

export default function BrowseView({ games, soon, initial = {} }) {
  const [q, setQ] = useState(initial.q || "");
  const [tier, setTier] = useState(initial.tier || "");
  const [genre, setGenre] = useState(initial.genre || "");
  const [sort, setSort] = useState(initial.sort === "new" || initial.sort === "az" ? initial.sort : "");

  const genres = useMemo(() => GENRES.filter((g) => games.some((x) => x.genre === g.id && (!tier || x.tier === tier))), [games, tier]);
  useEffect(() => { if (genre && !genres.some((g) => g.id === genre)) setGenre(""); }, [genres, genre]);
  // a menu link such as /games?tier=power also works while this page is already open
  useEffect(() => { setTier(initial.tier || ""); setGenre(initial.genre || ""); setSort(initial.sort === "new" || initial.sort === "az" ? initial.sort : ""); }, [initial.tier, initial.genre, initial.sort]);

  useEffect(() => {
    try {
      const p = new URLSearchParams();
      if (tier) p.set("tier", tier);
      if (genre) p.set("genre", genre);
      if (q.trim()) p.set("q", q.trim());
      if (sort) p.set("sort", sort);
      const qs = p.toString();
      window.history.replaceState(window.history.state, "", `${window.location.pathname}${qs ? `?${qs}` : ""}`);
    } catch {}
  }, [tier, genre, q, sort]);

  const s = q.trim().toLowerCase();
  const list = games
    .filter((g) => (!tier || g.tier === tier) && (!genre || g.genre === genre) && (!s || [g.name, g.tagline, g.genre, g.style, ...(g.tags || [])].join(" ").toLowerCase().includes(s)))
    .sort((a, b) => (sort === "az" ? a.name.localeCompare(b.name) : sort === "new" ? (b.added || "").localeCompare(a.added || "") || a.order - b.order : bestFirst(a, b)));
  const next = soon.filter((g) => !tier || g.tier === tier);

  return (
    <div>
      <div className="flex flex-wrap items-center gap-3">
        <div className="st-switch" role="group" aria-label="Pass">
          {PASSES.map(([id, label]) => (
            <button key={id} type="button" aria-pressed={tier === id} onClick={() => setTier(id)}>{label.replace(" Pass", "")}<span className="hidden sm:inline">{label.endsWith(" Pass") ? "\u00a0Pass" : ""}</span></button>
          ))}
        </div>
        <label className="relative flex-1 basis-[220px] min-w-0">
          <span className="sr-only">Search games</span>
          <span className="absolute left-3.5 top-1/2 -translate-y-1/2 text-[#8d9bb8] pointer-events-none"><SearchIcon size={18} /></span>
          <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search" className="st-field w-full pl-11 pr-10" />
          {q && <button type="button" onClick={() => setQ("")} aria-label="Clear search" className="absolute right-2 top-1/2 -translate-y-1/2 w-8 h-8 rounded-lg flex items-center justify-center text-[#aab6cf] hover:text-white"><CloseIcon size={16} /></button>}
        </label>
        <select value={genre} onChange={(e) => setGenre(e.target.value)} className="st-field flex-1 sm:flex-none" aria-label="Kind of game">
          <option value="">All kinds</option>
          {genres.map((g) => <option key={g.id} value={g.id}>{g.id}</option>)}
        </select>
        <select value={sort} onChange={(e) => setSort(e.target.value)} className="st-field flex-1 sm:flex-none" aria-label="Order">
          <option value="">Best first</option>
          <option value="new">Newest</option>
          <option value="az">A to Z</option>
        </select>
      </div>

      <p className="sr-only" aria-live="polite">{list.length} games</p>
      {list.length > 0 ? (
        <div className="st-grid mt-7">{list.map((g, i) => <GameCard key={g.slug} game={g} showTier={!tier} priority={i < 6} />)}</div>
      ) : (
        <div className="py-24 text-center">
          <p className="st-h2">No games match that</p>
          <button type="button" onClick={() => { setQ(""); setGenre(""); setTier(""); }} className="st-btn st-btn-ghost mt-5">Show all games</button>
        </div>
      )}
      {next.length > 0 && !s && !genre && (
        <p className="st-muted mt-10 text-[15px]">On the way: {next.map((g, i) => <span key={g.slug}>{i > 0 && ", "}<Link prefetch={false} href={`/games/${g.slug}`} className="text-white hover:underline underline-offset-4">{g.name}</Link></span>)}</p>
      )}
    </div>
  );
}
