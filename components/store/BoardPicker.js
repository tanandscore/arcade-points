"use client";

import { useRouter } from "next/navigation";

// Which leaderboard am I looking at? One ordinary drop-down: "All games" first, then every game under the pass it belongs to.
// groups = [{ label, items: [{ key, label }] }]  (label is null for the first group)
export default function BoardPicker({ groups, active }) {
  const router = useRouter();
  return (
    <label className="block">
      <span className="sr-only">Choose a leaderboard</span>
      <select className="st-field !h-[52px] w-full sm:w-[320px] !text-[17px] font-semibold" value={active} onChange={(e) => router.push(e.target.value === "overall" ? "/leaderboard" : `/leaderboard?game=${encodeURIComponent(e.target.value)}`)}>
        {groups.map((g, i) => (g.label
          ? <optgroup key={g.label} label={g.label}>{g.items.map((it) => <option key={it.key} value={it.key}>{it.label}</option>)}</optgroup>
          : g.items.map((it) => <option key={it.key} value={it.key}>{it.label}</option>)))}
      </select>
    </label>
  );
}
