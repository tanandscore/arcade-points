"use client";

// Wrath of Olympus (Unity): the Unity web build, shown inside a frame. The game itself lives in public/unity-olympus.
// It is a separate game from the browser Wrath of Olympus, so both can be switched on or off on their own.
import { useStage, stageBoxStyle } from "@/games/FullscreenStage";

export default function WrathOfOlympusUnity() {
  const stage = useStage();
  const box = stageBoxStyle(stage.isFull, { background: "#0b0906", overflow: "hidden", borderRadius: stage.isFull ? 0 : 12 });
  return (
    <div style={box} data-unity-olympus-root>
      <iframe
        src="/unity-olympus/index.html"
        title="Wrath of Olympus (Unity)"
        allow="fullscreen; autoplay"
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", border: 0, display: "block" }}
      />
    </div>
  );
}
