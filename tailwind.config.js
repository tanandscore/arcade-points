/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./app/**/*.{js,jsx}",
    "./components/**/*.{js,jsx}",
    // Upgrade 23: the games moved out of components/ into their own
    // folders (so no folder has 100+ files). Tailwind must still scan
    // them or their styling would silently disappear in production.
    // Only the screen files at each folder's top level are scanned —
    // the engine/ sub-folders hold no styling classes.
    "./games/**/*.{js,jsx}",
    // Upgrade 70: the shared 2D game kit (menus, touch buttons) lives here.
    "./arcade2d/**/*.{js,jsx}",
    "./midnightburn/*.{js,jsx}",
    "./blacksite/*.{js,jsx}",
    "./olympus/*.{js,jsx}",
    "./kingdoms/*.{js,jsx}",
  ],
  theme: {
    extend: {
      colors: {
        ink: "#08101d",
        gold: "#ffc233",
        bgDeep: "#0b1220",
        bgPanel: "#131c2e",
        bgPanel2: "#1a2540",
        bgPanel3: "#22304f",
        accentAmber: "#ffb703",
        accentCyan: "#3ee6e0",
        accentMagenta: "#ff3ea5",
        textLight: "#f4f7fd",
        textDim: "#aab6cf",
        lineColor: "rgba(150, 168, 205,0.22)",
      },
      fontFamily: {
        pixel: ["'Press Start 2P'", "cursive"],
        display: ["Archivo", "'Space Grotesk'", "sans-serif"],
        body: ["Archivo", "'Space Grotesk'", "sans-serif"],
        mono: ["'JetBrains Mono'", "monospace"],
      },
      // Two additions for the animated-avatar catalog (lib/avatars.js)
      // — Tailwind only ships spin/pulse/bounce/ping by default, and
      // the avatar set needed a slower spin and a genuine glow pulse
      // neither of those covers.
      animation: {
        "spin-slow": "spin 3s linear infinite",
        glow: "glow 1.8s ease-in-out infinite",
        "announce-pulse": "announce-pulse 2.4s ease-in-out infinite",
      },
      keyframes: {
        glow: {
          "0%, 100%": { filter: "drop-shadow(0 0 2px currentColor)" },
          "50%": { filter: "drop-shadow(0 0 10px currentColor)" },
        },
        "announce-pulse": {
          "0%, 100%": { transform: "scale(1)", boxShadow: "0 0 0px rgba(255,183,3,0.4)" },
          "50%": { transform: "scale(1.015)", boxShadow: "0 0 24px rgba(255,183,3,0.4)" },
        },
      },
    },
  },
  plugins: [],
};
