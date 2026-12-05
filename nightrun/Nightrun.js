"use client";
import { useEffect, useRef } from "react";
import { useStage, stageBoxStyle } from "@/games/FullscreenStage";

// Nightrun — open-city street racing and police chases. The game itself is a standalone page in /public/games/nightrun/;
// this wrapper shows it in the game page and passes the final cash score to the leaderboard when a race or chase ends.
export default function Nightrun({ onFinish, accentColor = "#ffb23a" }) {
  const stage = useStage();
  const best = useRef(0);
  useEffect(() => {
    const onMsg = (e) => {
      const d = e.data;
      if (!d || d.type !== "nightrun:result" || typeof d.score !== "number") return;
      if (d.score > best.current) { best.current = d.score; if (onFinish) onFinish(d.score); }
    };
    window.addEventListener("message", onMsg);
    return () => window.removeEventListener("message", onMsg);
  }, [onFinish]);
  return (
    <div style={stageBoxStyle(stage.isFull, { background: "#05060a", overflow: "hidden", borderRadius: stage.isFull ? 0 : 12 })}>
      <iframe title="Nightrun" src="/games/nightrun/index.html" allow="autoplay; fullscreen; gamepad" style={{ position: "absolute", inset: 0, width: "100%", height: "100%", border: 0, background: "#05060a" }} />
    </div>
  );
}
