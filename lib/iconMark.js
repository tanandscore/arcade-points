import { ImageResponse } from "next/og";

// The app icon, drawn from the same mark as components/store/Logo.js. No outside fonts or pictures, so it can never fail to build.
export function iconResponse(px, headers) {
  return new ImageResponse(
    (
      <div style={{ width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center", background: "#3ee6e0" }}>
        <svg width={px} height={px} viewBox="0 0 28 28" fill="none">
          <circle cx="14" cy="14" r="4.1" fill="#08101d" />
          <path d="M14 5.2a8.8 8.8 0 1 0 8.8 8.8" stroke="#08101d" strokeWidth="2.6" strokeLinecap="round" />
        </svg>
      </div>
    ),
    { width: px, height: px, ...(headers ? { headers } : {}) }
  );
}
