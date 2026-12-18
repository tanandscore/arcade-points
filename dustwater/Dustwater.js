"use client";

// Dustwater: a Wild West open-world game built in the Godot engine, shown inside a frame. The game itself lives in public/godot-dustwater.
import { useStage, stageBoxStyle } from "@/games/FullscreenStage";

export default function Dustwater() {
  const stage = useStage();
  const box = stageBoxStyle(stage.isFull, { background: "#120d08", overflow: "hidden", borderRadius: stage.isFull ? 0 : 12 });
  return (
    <div style={box} data-godot-dustwater-root>
      <iframe
        src="/godot-dustwater/index.html"
        title="Dustwater"
        allow="fullscreen; autoplay"
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", border: 0, display: "block" }}
      />
    </div>
  );
}
