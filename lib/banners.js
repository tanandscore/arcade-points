// The wide pictures used for the big banners (home page, wide banners between rows, tops of inner pages).
// Each picture is a real in-game capture in /public/banners: NAME.webp (1920 wide) and NAME-m.webp (960 wide, for phones).
// To put a game in the home banner: add its picture here and its slug to HERO. A game that is switched off in Admin is skipped by itself.
//   pos  : which part of the picture must stay visible when the screen is a different shape (CSS object-position)
const pic = (name, pos = "50% 50%") => ({ src: `/banners/${name}.webp`, small: `/banners/${name}-m.webp`, pos });

export const BANNERS = {
  rainhold: pic("rainhold", "74% 40%"),
  dustwater: pic("dustwater", "50% 60%"),
  midnightburn: pic("midnightburn", "50% 60%"),
  valoria: pic("valoria", "50% 35%"),
  operationblacksite: pic("operationblacksite", "68% 50%"),
  syndicate: pic("syndicate", "85% 60%"),
  kingdomsofash: pic("kingdomsofash", "72% 60%"),
  starbreak: pic("starbreak", "60% 50%"),
};

// Extra art that is not tied to one game's own slot.
export const ART = {
  crew: pic("rainhold-2", "80% 45%"),
  retro: pic("retro", "60% 60%"),
  choir: pic("rainhold-3", "50% 60%"),
  ...BANNERS,
};

// The order of the home banner. The first six that are switched on are shown.
export const HERO = ["rainhold", "dustwater", "midnightburn", "valoria", "operationblacksite", "kingdomsofash", "starbreak", "syndicate"];
