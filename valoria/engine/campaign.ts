// Valoria campaign data: contracts, dialogue, forge tiers, 3-slot save with milestone auto-save and JSON export / import.
export const VERSION = 1, SLOTS = 3, KEY = (i) => "shadow_of_valoria_slot_" + i;

export const GEAR = {
  stiletto: { name: "Phantom Stiletto", icon: "dagger", desc: ["Fast, silent, and one stab from the shadows.", "Longer reach on stealth kills and more damage in open fights."], tiers: [{ n: "Initiate's Stiletto", dmg: 1, reach: 1.7 }, { n: "Veiled Edge", dmg: 1.25, reach: 1.9 }, { n: "Ashen Fang", dmg: 1.55, reach: 2.1 }, { n: "Whisper of Valoria", dmg: 1.9, reach: 2.3 }, { n: "The Quiet Verdict", dmg: 2.4, reach: 2.6 }] },
  rapier: { name: "Order Rapier", icon: "sword", desc: ["Your open-fight blade. Wider parry window and stronger counters.", "At Tier 3 a counter-kill drops any guard, even a Praetorian."], tiers: [{ n: "Order Rapier", par: 0.3, dmg: 1 }, { n: "Duelist's Rapier", par: 0.36, dmg: 1.2 }, { n: "Concord Breaker", par: 0.42, dmg: 1.45 }, { n: "Sentinel's Song", par: 0.48, dmg: 1.75 }, { n: "Valorian Sabre", par: 0.55, dmg: 2.1 }] },
  armor: { name: "Veiled Armor", icon: "shield", desc: ["More health and less damage taken."], tiers: [{ n: "Hooded Robes", hp: 100, red: 0 }, { n: "Quilted Cowl", hp: 120, red: 0.08 }, { n: "Reinforced Leathers", hp: 145, red: 0.16 }, { n: "Shadowplate", hp: 175, red: 0.24 }, { n: "Mantle of the Order", hp: 210, red: 0.32 }] },
  pouch: { name: "Utility Pouch", icon: "pouch", desc: ["Carry more knives, smoke bombs, vials, darts and medicine."], tiers: [{ n: "Belt Pouch", cap: 3 }, { n: "Satchel", cap: 5 }, { n: "Bandolier", cap: 7 }, { n: "Alchemist's Case", cap: 9 }, { n: "Order Quartermaster Kit", cap: 12 }] },
};
export const GEAR_COST = [0, 250, 600, 1200, 2400]; // cost to reach tier index+1 (index 1 = Tier 2)
export const TIER_GATE = [0, 0, 0, 1, 2]; // acts that must be finished before buying that tier index: Tier 4 needs Act I, Tier 5 needs Act II
export const ACT_UNLOCKED = 3; // all three acts ship
export const tierLocked = (t, s?) => { const need = TIER_GATE[t] || 0; if (!need || !s) return null; return actDone(s, need) ? null : "Finish Act " + (need === 1 ? "I" : "II") + " to unlock"; }; // t is the tier index being bought (3 = Tier 4)
export function gearStat(save, k) { return GEAR[k].tiers[Math.min(4, save.gear[k])]; }

export const CONTRACTS = {
  docks: { id: "docks", act: 1, n: 1, name: "Whispers at the Docks", giver: "Mistress Isolde", reward: 400, desc: "Free the informant Pia Marlowe from the Dockwatch cells and get her to the safe cart.",
    brief: [["Isolde", "Pia Marlowe saw the Concordat ledger before they took her. She is held in the cages on the east quay."], ["Kaelen", "How many guards?"], ["Isolde", "Four on foot and a marksman watching the rooftops. Synchronize the Dockwatch Spire first. From the top you will see every patrol."], ["Isolde", "Take her to the hay cart at the west quay. No one follows you home."]],
    steps: ["Synchronize the Dockwatch Spire", "Free the informant Pia Marlowe", "Escort Pia to the safe cart on the west quay"], opt: "Ghost: finish without ever being seen" },
  clerk: { id: "clerk", act: 1, n: 2, name: "The Clerk of Ledgers", giver: "Mistress Isolde", reward: 650, desc: "Silence Ottavio Brenn, keeper of the Concordat's black book, and take the Ashen Ledger from him.",
    brief: [["Isolde", "Ottavio Brenn counts the Concordat's coin. He crosses the plaza every day with two bodyguards and the ledger under his arm."], ["Kaelen", "A public place."], ["Isolde", "So blend into the crowd. Use Chrono-Sense to mark him, then strike where no one can see."], ["Isolde", "Take the ledger from his body. Then vanish."]],
    steps: ["Synchronize the Millhouse Spire", "Find and assassinate Ottavio Brenn", "Take the Ashen Ledger from his body", "Escape the quarter"], opt: "Silent: Brenn dies without an alarm" },
  cassian: { id: "cassian", act: 1, n: 3, name: "Gala Aboard the Cassian", giver: "Mistress Isolde", reward: 1200, desc: "Board the galleon Cassian and end Magistrate Cassian Vane, who signed the writ against the Order.",
    brief: [["Isolde", "The Magistrate hosts a gala on his galleon tonight. Half the Concordat will be on deck."], ["Kaelen", "And Vane himself?"], ["Isolde", "He is no ordinary guard. Parry his blows and counter. Do not trade steel with him head on."], ["Isolde", "End him, and Act One of the Ashen Ledger is closed."]],
    steps: ["Synchronize the Customs Spire", "Reach the galleon Cassian at the east pier", "Defeat Magistrate Cassian Vane"], opt: "Unbroken: win without using medicine" },
  courier: { id: "courier", act: 1, n: 4, side: true, name: "Courier Intercept", giver: "A dockside whisper", reward: 180, desc: "A Concordat courier carries sealed orders. Catch him before he reaches the quay.", steps: ["Catch the courier", "Take the sealed orders"] },
  rooftop: { id: "rooftop", act: 1, n: 5, side: true, name: "Rooftop Run", giver: "A jaded runner", reward: 220, desc: "Touch all five rooftop flags and reach the Dockwatch Spire in 90 seconds.", steps: ["Touch the five flags in time"] },
  tax: { id: "tax", act: 1, n: 6, side: true, name: "The Tax Collector", giver: "A hungry baker", reward: 300, desc: "Official Garrick Vell squeezes the poor. Remove him quietly and your Notoriety is wiped clean.", steps: ["Assassinate Garrick Vell"] },
  // ---- Act II: Ashwood Hollow ------------------------------------------------------------------------------------------------------------------
  hollowgate: { id: "hollowgate", act: 2, n: 7, name: "Through the Ashwood", giver: "Mistress Isolde", reward: 900, desc: "Cross the Ashwood Hollow, steal the Concordat's route map from the quartermaster's lodge and bring it home.",
    brief: [["Isolde", "The ledger names three men who still protect the Concordat. They hide in the Ashwood Hollow, north of the city wall."], ["Kaelen", "The wood is crawling with hunters."], ["Isolde", "Which is why the quartermaster keeps a route map of every path through it. Without that map we will walk blind."], ["Isolde", "Climb the Gatewatch Spire, then take the map from his lodge. Come back the way you came."]],
    steps: ["Synchronize the Gatewatch Spire", "Steal the route map from the quartermaster's lodge", "Return through the north gate"], opt: "Ghost: finish without ever being seen" },
  warden: { id: "warden", act: 2, n: 8, name: "The Warden's Hounds", giver: "Mistress Isolde", reward: 1400, desc: "Warden Rook hunts the Order's runners with hounds and hooded riders. End him and take his signet.",
    brief: [["Isolde", "Warden Rook has put thirty of our runners in the ground. He walks the old mill road every night with his two best hunters."], ["Kaelen", "Hounds?"], ["Isolde", "Only men tonight. The dogs died of the poison I left at his kennel. Strike from above and take his signet. Without it his hunters take no orders."]],
    steps: ["Synchronize the Millwheel Spire", "Assassinate Warden Rook", "Take Rook's signet from his body", "Escape the Hollow's hunters"], opt: "Silent: Rook dies without an alarm" },
  beacons: { id: "beacons", act: 2, n: 9, name: "Sever the Signal", giver: "Mistress Isolde", reward: 1700, desc: "The Concordat calls reinforcements by beacon fire. Douse all four signal fires before dawn.",
    brief: [["Isolde", "Four beacons ring the Hollow. When one is lit, the Cathedral Guard marches. When all four burn, the road to the north is shut for good."], ["Kaelen", "Then I put them out."], ["Isolde", "Quietly. Every beacon has a watch, and each watch shares one horn. Do not let them blow it."]],
    steps: ["Synchronize the Cairn Spire", "Douse the four signal beacons", "Return to the Hollow road"], opt: "Unbroken: win without using medicine" },
  heirloom: { id: "heirloom", act: 2, n: 10, side: true, name: "The Woodcutter's Locket", giver: "An old woodcutter", reward: 320, desc: "A hunter took an old man's locket. Find it in the camp and return it.",
    steps: ["Find the locket in the hunters' camp", "Return the locket to the woodcutter"] },
  hunt: { id: "hunt", act: 2, n: 11, side: true, name: "The Silent Hunt", giver: "A hunted runner", reward: 450, desc: "Take down five Concordat hunters in the Hollow without raising an alarm.",
    steps: ["Silently take down five hunters in the Hollow"] },
  // ---- Act III: The Sunken Sanctum ---------------------------------------------------------------------------------------------------------------
  ascent: { id: "ascent", act: 3, n: 12, name: "The Pilgrim's Ascent", giver: "Mistress Isolde", reward: 1800, desc: "Climb three bell spires around the Sunken Sanctum so we can see how the Concordat's temple is guarded.",
    brief: [["Isolde", "Beyond the Hollow stands the Sunken Sanctum, where the Concordat prays and plots. We have never seen its courtyard from above."], ["Kaelen", "Three towers?"], ["Isolde", "The pilgrim, censer and reliquary spires. Ring them all and I will know where each guard stands."]],
    steps: ["Synchronize the Pilgrim Spire", "Synchronize the Censer Spire", "Synchronize the Reliquary Spire", "Reach the Sanctum terrace"], opt: "Ghost: finish without ever being seen" },
  confessor: { id: "confessor", act: 3, n: 13, name: "The Confessor", giver: "Mistress Isolde", reward: 2400, desc: "Confessor Maren holds the key to the Sanctum. Silence her and take it.",
    brief: [["Isolde", "Confessor Maren keeps the only key to the inner doors. She walks the outer ring each night, praying aloud, with a pair of Praetorians at her back."], ["Kaelen", "Praetorians."], ["Isolde", "Blend with the pilgrims, strike from the walls, and take the key. After that there is only the Archon."]],
    steps: ["Synchronize the Choir Spire", "Assassinate Confessor Maren", "Take the Sanctum Key from her body", "Slip away from the temple guard"], opt: "Silent: Maren dies without an alarm" },
  archon: { id: "archon", act: 3, n: 14, name: "The Last Verdict", giver: "Mistress Isolde", reward: 5000, desc: "High Archon Severin signed the Ashen Ledger. End him on the Sanctum dais and close the book on the Concordat.",
    brief: [["Isolde", "The Archon waits on the dais in the heart of the Sanctum. Everything the Concordat did, he ordered."], ["Kaelen", "And when he is gone?"], ["Isolde", "Then Valoria wakes from its long night. Parry what you can, counter when he is stunned, and do not trade blows with him head on."], ["Isolde", "Make it quick, Kaelen. And come home."]],
    steps: ["Synchronize the Sunless Spire", "Enter the Sanctum dais", "Defeat High Archon Severin"], opt: "Unbroken: win without using medicine" },
  bellrun: { id: "bellrun", act: 3, n: 15, side: true, name: "The Bellringer's Dash", giver: "A pilgrim guide", reward: 650, desc: "Touch all five prayer flags around the Sanctum in 100 seconds.",
    steps: ["Touch the five prayer flags in time"] },
};
export const ACT1 = ["docks", "clerk", "cassian"], ACT2 = ["hollowgate", "warden", "beacons"], ACT3 = ["ascent", "confessor", "archon"], MAINS = [...ACT1, ...ACT2, ...ACT3];
export const SIDES = ["courier", "rooftop", "tax"], SIDES2 = ["heirloom", "hunt"], SIDES3 = ["bellrun"], ALL_SIDES = [...SIDES, ...SIDES2, ...SIDES3];
export const ACT_LISTS = [ACT1, ACT2, ACT3];
export const actDone = (s, a) => ACT_LISTS[a - 1].every((c) => s.done[c]);
export const NSPIRES = 15, NCHESTS = 48;

export function newSave(name = "Kaelen") {
  return { v: VERSION, name, created: Date.now(), saved: Date.now(), act: 1, playtime: 0, gold: 150, notor: 0, hp: 100,
    gear: { stiletto: 0, rapier: 0, armor: 0, pouch: 0 }, inv: { knives: 3, smoke: 2, vial: 1, med: 2, dart: 2 },
    spires: Array(NSPIRES).fill(false), chests: [], done: {}, active: null, step: 0, side: {}, stats: { kills: 0, silent: 0, seen: 0, parries: 0, falls: 0, posters: 0, dives: 0, deaths: 0, ledgers: 0 },
    pos: [-2, 0.5, 115, Math.PI], flags: {}, lastMilestone: "The Harbor Quarter" };
}
export function normalize(s) { const b = newSave(s && s.name); const o = { ...b, ...s, gear: { ...b.gear, ...(s.gear || {}) }, inv: { ...b.inv, ...(s.inv || {}) }, stats: { ...b.stats, ...(s.stats || {}) } }; if (!Array.isArray(o.spires)) o.spires = []; o.spires = Array.from({ length: NSPIRES }, (_, i) => !!o.spires[i]); if (!Array.isArray(o.chests)) o.chests = []; return o; }
const store = () => { try { return typeof localStorage !== "undefined" ? localStorage : null; } catch { return null; } };
export function readSlot(i) { const st = store(); if (!st) return null; try { const t = st.getItem(KEY(i)); return t ? normalize(JSON.parse(t)) : null; } catch { return null; } }
export function writeSlot(i, s) { const st = store(); if (!st) return false; try { s.saved = Date.now(); st.setItem(KEY(i), JSON.stringify(s)); return true; } catch { return false; } }
export function deleteSlot(i) { const st = store(); try { st && st.removeItem(KEY(i)); } catch {} }
export const exportJSON = (s) => JSON.stringify({ game: "shadow-of-valoria", ...s }, null, 1);
export function importJSON(text) { const o = JSON.parse(text); if (!o || o.game !== "shadow-of-valoria") throw new Error("This is not a Shadow of Valoria save file."); const { game, ...rest } = o; return normalize(rest); }
export const fmtPlay = (t) => { t = Math.floor(t); const h = Math.floor(t / 3600), m = Math.floor((t % 3600) / 60); return h ? `${h}h ${m}m` : `${m}m ${t % 60}s`; };
export const progressPct = (s) => { let p = 0; p += s.spires.filter(Boolean).length * 1.2; p += MAINS.filter((c) => s.done[c]).length * 7; p += ALL_SIDES.filter((c) => s.done[c]).length * 2; p += Math.min(NCHESTS, s.chests.length) * 0.15; return Math.min(100, Math.round(p)); };
