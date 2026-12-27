"use client";

// Shadow of Valoria (Dec 2026, built from scratch): third-person acrobatic adventure shown inside a frame. The game lives in public/shadow-valoria, its source in valoria-src.
// The first Shadow of Valoria (folder valoria/) stays in the project: threeplay uses its figures, and its Unity preview still opens with ?unity=1.
import { useEffect, useState } from "react";
import dynamic from "next/dynamic";
import { useStage, stageBoxStyle } from "@/games/FullscreenStage";

const Older = dynamic(() => import("@/valoria/Valoria"), { ssr: false });

function Frame() {
  const stage = useStage();
  const box = stageBoxStyle(stage.isFull, { background: "#140c14", overflow: "hidden", borderRadius: stage.isFull ? 0 : 12 });
  return (
    <div style={box} data-shadowvaloria-root>
      <iframe
        src="/shadow-valoria/index.html"
        title="Shadow of Valoria"
        allow="fullscreen; autoplay; pointer-lock; gamepad"
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", border: 0, display: "block" }}
      />
    </div>
  );
}

export default function ShadowValoria(props) {
  const [unity, setUnity] = useState(null);
  useEffect(() => { setUnity(new URLSearchParams(window.location.search).get("unity") === "1"); }, []);
  if (unity === null) return null;
  return unity ? <Older {...props} /> : <Frame />;
}
