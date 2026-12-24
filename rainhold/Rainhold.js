"use client";

// Rainhold: an original story-driven action role-playing game shown inside a frame. The game lives in public/rainhold, its source in rainhold-src.
import { useStage, stageBoxStyle } from "@/games/FullscreenStage";

export default function Rainhold() {
  const stage = useStage();
  const box = stageBoxStyle(stage.isFull, { background: "#070a10", overflow: "hidden", borderRadius: stage.isFull ? 0 : 12 });
  return (
    <div style={box} data-rainhold-root>
      <iframe
        src="/rainhold/index.html"
        title="Rainhold"
        allow="fullscreen; autoplay; pointer-lock; gamepad"
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", border: 0, display: "block" }}
      />
    </div>
  );
}
