"use client";

// Mirewatch (Unity): the Unity web build, shown inside a frame. The game itself lives in public/unity-mirewatch.
// It is a separate game from the browser Mirewatch, so both can be switched on or off on their own.
import { useStage, stageBoxStyle } from "@/games/FullscreenStage";

export default function MirewatchUnity() {
  const stage = useStage();
  const box = stageBoxStyle(stage.isFull, { background: "#0a0f0f", overflow: "hidden", borderRadius: stage.isFull ? 0 : 12 });
  return (
    <div style={box} data-unity-mirewatch-root>
      <iframe
        src="/unity-mirewatch/index.html"
        title="Mirewatch (Unity)"
        allow="fullscreen; autoplay"
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", border: 0, display: "block" }}
      />
    </div>
  );
}
