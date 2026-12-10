"use client";

// Midnight Burn (Unity): the Unity web build, shown inside a frame. The game itself lives in public/unity-midnightburn.
// It is a separate game from the browser Midnight Burn, so both can be switched on or off on their own.
import { useEffect } from "react";
import { useStage, stageBoxStyle } from "@/games/FullscreenStage";

export default function MidnightBurnUnity({ onExit }) {
  const stage = useStage();
  const box = stageBoxStyle(stage.isFull, { background: "#05060d", overflow: "hidden", borderRadius: stage.isFull ? 0 : 12 });
  useEffect(() => {
    // The game's pause menu has a "Back to Tap & Score" button that tells this page to leave.
    const on = (e) => { if (e && e.data && e.data.type === "mb-exit" && typeof onExit === "function") onExit(); };
    window.addEventListener("message", on);
    return () => window.removeEventListener("message", on);
  }, [onExit]);
  return (
    <div style={box} data-unity-midnightburn-root>
      <iframe
        src="/unity-midnightburn/index.html"
        title="Midnight Burn (Unity)"
        allow="fullscreen; autoplay"
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", border: 0, display: "block" }}
      />
    </div>
  );
}
