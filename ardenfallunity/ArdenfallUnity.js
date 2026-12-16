"use client";

// Ardenfall (Unity): the Unity web build, shown inside a frame. The game itself lives in public/unity-ardenfall.
// It is a separate game from the browser Mirewatch, so both can be switched on or off on their own.
import { useStage, stageBoxStyle } from "@/games/FullscreenStage";

export default function ArdenfallUnity() {
  const stage = useStage();
  const box = stageBoxStyle(stage.isFull, { background: "#0b1210", overflow: "hidden", borderRadius: stage.isFull ? 0 : 12 });
  return (
    <div style={box} data-unity-ardenfall-root>
      <iframe
        src="/unity-ardenfall/index.html"
        title="Ardenfall (Unity)"
        allow="fullscreen; autoplay"
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", border: 0, display: "block" }}
      />
    </div>
  );
}
