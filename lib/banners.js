// The wide pictures used for the big banners (home page, wide banners between rows, tops of inner pages).
// Each picture is a real in-game capture in /public/banners: NAME.webp (1920 wide) and NAME-m.webp (960 wide, for phones).
// To put a game in the home banner: add its picture here and its slug to HERO. A game that is switched off in Admin is skipped by itself.
//   pos  : which part of the picture must stay visible when the screen is a different shape (CSS object-position)
const pic = (name, pos = "50% 50%") => ({ src: `/banners/${name}.webp`, small: `/banners/${name}-m.webp`, pos });

export const BANNERS = {
  rainhold: pic("rainhold", "74% 40%"),
  dustwater: pic("dustwater", "50% 60%"),
  midnightburnunity: pic("midnightburnunity", "72% 60%"),
  midnightburn: pic("midnightburn", "50% 60%"),
  bellwake: pic("bellwake", "60% 30%"),
  valoria: pic("valoria", "50% 35%"),
  operationblacksite: pic("operationblacksite", "68% 50%"),
  syndicate: pic("syndicate", "85% 60%"),
  kingdomsofash: pic("kingdomsofash", "72% 60%"),
  starbreak: pic("starbreak", "60% 50%"),
};

// Extra art that is not tied to one game's own slot.
export const ART = {
  crew: pic("rainhold-2", "80% 45%"),
  glass: pic("soundingglass", "52% 40%"), // Sounding Glass: used on the tournament page, not in the home banner
  choir: pic("rainhold-3", "50% 60%"),
  ...BANNERS,
};

// The order of the home banner. The first six that are switched on are shown.
export const HERO = ["rainhold", "midnightburnunity", "dustwater", "bellwake", "operationblacksite", "kingdomsofash", "starbreak"];

// Games that have a tall poster in /public/posters/SLUG.webp (600 x 800, no text on it: the name is written over it by the page).
// A game that is not in this list uses its ordinary store picture, cropped.
export const POSTERS = new Set(["ardenfall", "bellwake", "blastgrid", "bramblerush", "cinderline", "cratecourier", "dustwater", "emberdeck", "emberwatch", "fireflyjars", "fluffapult", "gardenguards", "gemgarden", "gloamreach", "hollowdeep", "hushwell", "ironbloomclash", "kikoleap", "kingdomsofash", "lumentrail", "midnightburn", "midnightburnunity", "mirewatch", "nightrun", "operationblacksite", "puttplanet", "rainhold", "saltfall", "skyguard", "skylinesiege", "snipdrop", "soundingglass", "spellwright", "starbreak", "starlinevanguard", "syndicate", "threefold", "tidebound", "tiptoe", "valoria", "wrathofolympus"]);

// The order used everywhere a list of games says "best first": games with a banner, then the other 3D games, then the small 2D ones.
const place = (g) => (HERO.includes(g.slug) ? HERO.indexOf(g.slug) : g.retro ? 200 : 100);
export const bestFirst = (a, b) => place(a) - place(b) || (a.order || 0) - (b.order || 0);
