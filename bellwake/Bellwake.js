"use client";

// Bellwake: an original turn-based role-playing game shown inside a frame. The game lives in public/bellwake, its source in bellwake-src.
import { useStage, stageBoxStyle } from "@/games/FullscreenStage";

export default function Bellwake() {
  const stage = useStage();
  const box = stageBoxStyle(stage.isFull, { background: "#080b0a", overflow: "hidden", borderRadius: stage.isFull ? 0 : 12 });
  return (
    <div style={box} data-bellwake-root>
      <iframe
        src="/bellwake/index.html"
        title="Bellwake"
        allow="fullscreen; autoplay; pointer-lock; gamepad"
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", border: 0, display: "block" }}
      />
    </div>
  );
}
