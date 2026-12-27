import dynamic from "next/dynamic";
import GameLoadingInline from "./GameLoadingInline";

// Every game component receives these props:
//   onFinish(score: number) — call once when a run ends (the flagship games use this)
//   onScore(score: number) -> Promise<{ isNewBest, best, xpGained, error }> — optional, used by the 2D games: it saves a score
//                             quietly after every level, without opening the result overlay
//   onExit() — optional, asks the page to leave the game
//   accentColor: string — the game's theme color
// The keys here must match a game's slug in lib/catalog.js.
//
// Each entry is a next/dynamic() import, NOT a static import — this is what makes visiting one game only download that game's
// code, instead of every game bundled together on every single game page. ssr: false because every game touches
// canvas/window/audio APIs that don't exist during server rendering.
//
// Upgrade 70: the store now holds the 4 Legend Pass flagships plus the new 2D games. The older arcade games were retired from
// the store; their files are still in this folder but are no longer loaded by anything.
export const GAME_COMPONENTS = {
  soundingglass: () => <iframe title="Sounding Glass" src="/api/soundingglass" allowFullScreen style={{display:"block",width:"100%",height:"auto",aspectRatio:"16 / 9",maxHeight:"100dvh",border:0}} />,
  saltfall: () => <iframe title="Saltfall" src="/api/saltfall" allowFullScreen style={{display:"block",width:"100%",height:"auto",aspectRatio:"16 / 9",maxHeight:"100dvh",border:0}} />,
  emberwatch: () => <iframe title="Emberwatch" src="/api/powerworlds?game=emberwatch" allowFullScreen style={{display:"block",width:"100%",height:"auto",aspectRatio:"16 / 9",maxHeight:"100dvh",border:0}} />,
  tidebound: () => <iframe title="Tidebound" src="/api/powerworlds?game=tidebound" allowFullScreen style={{display:"block",width:"100%",height:"auto",aspectRatio:"16 / 9",maxHeight:"100dvh",border:0}} />,
  // Legend Pass — the four flagships
  midnightburn: dynamic(() => import("@/midnightburn/MidnightBurn"), { ssr: false, loading: GameLoadingInline }),
  operationblacksite: dynamic(() => import("@/blacksite/OperationBlacksite"), { ssr: false, loading: GameLoadingInline }),
  kingdomsofash: dynamic(() => import("@/kingdoms/KingdomsOfAsh"), { ssr: false, loading: GameLoadingInline }),
  wrathofolympus: dynamic(() => import("@/olympus/WrathOfOlympus"), { ssr: false, loading: GameLoadingInline }),
  midnightburnunity: dynamic(() => import("@/midnightburnunity/MidnightBurnUnity"), { ssr: false, loading: GameLoadingInline }),
  ardenfallunity: dynamic(() => import("@/ardenfallunity/ArdenfallUnity"), { ssr: false, loading: GameLoadingInline }),
  bellwake: dynamic(() => import("@/bellwake/Bellwake"), { ssr: false, loading: GameLoadingInline }),
  rainhold: dynamic(() => import("@/rainhold/Rainhold"), { ssr: false, loading: GameLoadingInline }),
  dustwater: dynamic(() => import("@/dustwater/Dustwater"), { ssr: false, loading: GameLoadingInline }),
  mirewatchunity: dynamic(() => import("@/mirewatchunity/MirewatchUnity"), { ssr: false, loading: GameLoadingInline }),
  wrathofolympusunity: dynamic(() => import("@/olympusunity/WrathOfOlympusUnity"), { ssr: false, loading: GameLoadingInline }),

  // Power Pass
  skylinesiege: dynamic(() => import("@/arcade2d/games/SkylineSiege"), { ssr: false, loading: GameLoadingInline }),

  // Free
  kikoleap: dynamic(() => import("@/arcade2d/games/KikoLeap"), { ssr: false, loading: GameLoadingInline }),
  gemgarden: dynamic(() => import("@/arcade2d/games/GemGarden"), { ssr: false, loading: GameLoadingInline }),
  blastgrid: dynamic(() => import("@/arcade2d/games/BlastGrid"), { ssr: false, loading: GameLoadingInline }),
  puttplanet: dynamic(() => import("@/arcade2d/games/PuttPlanet"), { ssr: false, loading: GameLoadingInline }),
  snipdrop: dynamic(() => import("@/arcade2d/games/SnipDrop"), { ssr: false, loading: GameLoadingInline }),
  cratecourier: dynamic(() => import("@/arcade2d/games/CrateCourier"), { ssr: false, loading: GameLoadingInline }),
  fireflyjars: dynamic(() => import("@/arcade2d/games/FireflyJars"), { ssr: false, loading: GameLoadingInline }),
  gardenguards: dynamic(() => import("@/arcade2d/games/GardenGuards"), { ssr: false, loading: GameLoadingInline }),
  starlinevanguard: dynamic(() => import("@/arcade2d/games/StarlineVanguard"), { ssr: false, loading: GameLoadingInline }),
  emberdeck: dynamic(() => import("@/arcade2d/games/EmberDeck"), { ssr: false, loading: GameLoadingInline }),
  hushwell: dynamic(() => import("@/arcade2d/games/Hushwell"), { ssr: false, loading: GameLoadingInline }),
  tiptoe: dynamic(() => import("@/arcade2d/games/Tiptoe"), { ssr: false, loading: GameLoadingInline }),
  bramblerush: dynamic(() => import("@/arcade2d/games/Bramble"), { ssr: false, loading: GameLoadingInline }),
  ironbloomclash: dynamic(() => import("@/arcade2d/games/Brawl"), { ssr: false, loading: GameLoadingInline }),
  lumentrail: dynamic(() => import("@/arcade2d/games/Lumen"), { ssr: false, loading: GameLoadingInline }),
  gloamreach: dynamic(() => import("@/arcade2d/games/Gloam"), { ssr: false, loading: GameLoadingInline }),
  hollowdeep: dynamic(() => import("@/arcade2d/games/HollowDeep"), { ssr: false, loading: GameLoadingInline }),
  syndicate: dynamic(() => import("@/syndicate/Syndicate"), { ssr: false, loading: GameLoadingInline }),
  cinderline: dynamic(() => import("@/cinderline/Cinderline"), { ssr: false, loading: GameLoadingInline }),
  nightrun: dynamic(() => import("@/nightrun/Nightrun"), { ssr: false, loading: GameLoadingInline }),
  ardenfall: dynamic(() => import("@/ardenfall/Ardenfall"), { ssr: false, loading: GameLoadingInline }),
  mirewatch: dynamic(() => import("@/mirewatch/Mirewatch"), { ssr: false, loading: GameLoadingInline }),
  valoria: dynamic(() => import("@/shadowvaloria/ShadowValoria"), { ssr: false, loading: GameLoadingInline }),
  starbreak: dynamic(() => import("@/starbreak/Starbreak"), { ssr: false, loading: GameLoadingInline }),
  skyguard: dynamic(() => import("@/skyguard/Skyguard"), { ssr: false, loading: GameLoadingInline }),
  threefold: dynamic(() => import("@/threefold/Threefold"), { ssr: false, loading: GameLoadingInline }),
  spellwright: dynamic(() => import("@/spellwright/Spellwright"), { ssr: false, loading: GameLoadingInline }),
  fluffapult: dynamic(() => import("@/arcade2d/games/Fluffapult"), { ssr: false, loading: GameLoadingInline }),
};
