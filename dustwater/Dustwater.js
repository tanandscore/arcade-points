"use client";

// Dustwater: a Wild West open-world game shown inside a frame. The game lives in public/dustwater-hd, its source in dustwater-hd-src. (The older Godot build is still in public/godot-dustwater.)
import { useStage, stageBoxStyle } from "@/games/FullscreenStage";

export default function Dustwater() {
  const stage = useStage();
  const box = stageBoxStyle(stage.isFull, { background: "#120d08", overflow: "hidden", borderRadius: stage.isFull ? 0 : 12 });
  return (
    <div style={box} data-dustwater-root>
      <iframe
        src="/dustwater-hd/index.html"
        title="Dustwater"
        allow="fullscreen; autoplay; pointer-lock"
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", border: 0, display: "block" }}
      />
    </div>
  );
}
