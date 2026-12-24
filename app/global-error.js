"use client";

import { useEffect } from "react";

// The last safety net. Almost always this appears for one reason: the site was updated while the page was loading, so the browser asked for
// a file that no longer exists. Loading the page again fixes that, so we do it once by ourselves (at most once a minute, never in a loop).
export default function GlobalError() {
  useEffect(() => {
    try {
      const last = Number(sessionStorage.getItem("ts-reload")) || 0;
      if (Date.now() - last > 60000) { sessionStorage.setItem("ts-reload", String(Date.now())); window.location.reload(); }
    } catch {}
  }, []);
  return (
    <html lang="en">
      <body style={{ margin: 0, minHeight: "100vh", display: "grid", placeItems: "center", background: "#0b1220", color: "#fff", fontFamily: "Archivo, system-ui, sans-serif", textAlign: "center" }}>
        <div style={{ padding: 24 }}>
          <h1 style={{ fontSize: 30, margin: 0 }}>One moment</h1>
          <p style={{ color: "#aab6cf", fontSize: 17 }}>The site was just updated. If this page stays, load it again.</p>
          <button type="button" onClick={() => window.location.reload()} style={{ height: 48, padding: "0 24px", borderRadius: 8, border: 0, background: "#fff", color: "#08101d", font: "700 16px Archivo, system-ui, sans-serif", cursor: "pointer" }}>Load again</button>
        </div>
      </body>
    </html>
  );
}
