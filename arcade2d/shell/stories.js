// Story text for the 2D games: a prologue, one card before each chapter (intro), a line after its last level (outro) and an ending.
// Each game lists its chapters in the same order as its worlds.
const ch = (title, intro, outro) => ({ title, intro, outro });
export const STORIES = {
  kikoleap: {
    prologue: ["Kiko is a quick, sharp-eyed duelist from the hill country. One morning the Star Seeds that keep the four lands bright were stolen by the Ash Cult, one land at a time."],
    chapters: [
      ch("Sunny Meadow", ["The meadow went dull overnight. Mudge, the Cult's Iron Warden, carried the Meadow Seed into his stronghold.", "Run, leap and stomp your way to the flag."], "The Warden's armour clangs to the grass. The meadow glows green again."),
      ch("Crystal Caves", ["Under the hills the crystals have gone dark. Weavett, the Shade Witch, is binding the Cave Seed with dark magic.", "Watch for spikes, and for the drifting lights overhead."], "The dark threads snap and the crystals light up one by one."),
      ch("Cloud Kingdom", ["The sky islands are drifting apart. Queen Nimbra rides a thunderhead with the Cloud Seed locked inside it.", "Don't look down. Keep jumping."], "The storm clears. The islands drift back together."),
      ch("Ember Peak", ["The last seed burns at the top of the mountain, guarded by Ignar the Ember Warlock.", "Lava, crumbling stone and a man made of fire."], "Ignar's flames gutter out. The mountain stops shaking."),
    ],
    epilogue: ["All four Star Seeds are back where they belong, and every land is bright again.", "Kiko sits on the hill and watches the sun rise. There are still hidden stars in every level. Go and find them."],
    epilogueTitle: "The Lands Are Bright",
  },
  hushwell: {
    prologue: ["The pump station has been silent for years. A small kid walks in anyway, because something at the very bottom is still humming, and it sounds like a voice."],
    chapters: [
      ch("The Pump Hall", ["Cold pipes. Heavy doors. Crates that can hold a switch down.", "No one is here. That does not mean you are alone."], "A door grinds open below. The humming gets louder."),
      ch("The Drowned Floor", ["The water came up and never left. It is dark down here.", "Stay near the light, and watch your step."], "You climb out of the water, soaked and shaking. Something above hums again."),
      ch("The Bright Ward", ["Guards walk the lit corridors. Keys hang where only the careful can reach them.", "The hum is right under your feet now."], "The last door opens."),
    ],
    epilogue: ["At the bottom there is one small machine, still running, still calling for someone to come and turn it off.", "You press the switch. The building breathes out, the lights fade, and for the first time in years the Hushwell is quiet."],
    epilogueTitle: "Quiet at Last",
  },
  fluffapult: {
    prologue: ["The Fluffs lived on the green hills until the Sprockets, tiny clockwork pests, built forts around every field.", "The Fluffs can't fight. But they can fly."],
    chapters: [
      ch("Sunny Meadow", ["Wooden huts and glass houses. A good place to learn how to aim.", "Pull back, let go, and pop every Sprocket."], "The meadow is free. Smoke drifts away from the hills."),
      ch("Frosty Peaks", ["Ice is slippery, and a Trio will split in the air. Use the cold to your advantage.", "Break the posts and the towers will do the rest."], "The Sprockets' snow forts melt into puddles."),
      ch("Stone Quarry", ["Heavy stone and hidden TNT. Time to bring Boomer and Boulder.", "One good hit can bring the whole fort down."], "The quarry is quiet. The Fluffs cheer from the rocks."),
      ch("Sprocket Citadel", ["The great clockwork fortress where every Sprocket comes from.", "Everything you have learned, all at once."], "The last gear stops turning."),
    ],
    epilogue: ["The Sprockets have scattered, and the hills are green again.", "The Fluffs are back in their fields, but they keep one slingshot on the hill for practice. Three-star every fort and see how far you can go."],
    epilogueTitle: "The Hills Are Free",
  },
  tiptoe: {
    prologue: ["You are very small, and the house is very big. The Keeper is awake and walking the halls.", "All you want is the front door."],
    chapters: [
      ch("The Great Hall", ["Crumbs, crates and a very tall Keeper. Hide in the grass when he looks your way.", "Stay quiet."], "You slip past the Keeper's chair. Down the stairs there is a warm, loud glow."),
      ch("The Boiler Rooms", ["Hot, loud and full of keys. The noise covers your footsteps, which helps.", "Find the key, open the gate."], "The pipes rattle behind you. The air gets colder and the steps get darker."),
      ch("The Cellar", ["It is dark here, and lamps are your friends. The Keeper's keys jingle somewhere close.", "The front door is just up those last stairs."], "A thin line of daylight under the door."),
    ],
    epilogue: ["You push the door. Light, grass, and a sky bigger than the whole house.", "Behind you the Keeper stands in the hall and does not follow. Maybe he was only ever lonely. Maybe not. You do not look back."],
    epilogueTitle: "The Front Door",
  },
  bramblerush: {
    prologue: ["The jungle is a race track and every creature in it is late. Run, roll and spring across three wild lands to reach the Heartstone before the sun sets."],
    chapters: [
      ch("Bramble Canopy", ["Treetop runs, springs and grumpy gloops.", "Keep your speed and don't stop on the vines."], "The canopy ends at a cliff. Below it, sand."),
      ch("Dune Ruins", ["Crumbling bridges and moving stones in the old desert city.", "Don't linger. The sand is already falling."], "You leave the ruins behind. Ahead, the ground glows red."),
      ch("Cinder Falls", ["Hot rocks, dart traps and a mountain to climb. The Heartstone is at the top.", "One last run."], "The Heartstone pulses in your hands."),
    ],
    epilogue: ["The Heartstone lights up the whole jungle, and the creatures cheer from every branch.", "You made it before sunset, but there are faster ways to run it. Try again for three stars."],
    epilogueTitle: "Before Sunset",
  },
  blastgrid: {
    prologue: ["The Bots were built to sweep the yard, then something went wrong and now they patrol every corner with a very bad temper.", "You have bombs. They have wheels."],
    chapters: [
      ch("Sunny Yard", ["Learn the ropes: bombs, crates and wobbly patrol bots.", "Blast, hide, repeat."], "The yard is clear. A hatch opens in the ground."),
      ch("Crystal Mines", ["Ghostly hunters chase you through the glowing dark.", "Use the walls. Leave a bomb behind you."], "You climb out into salt air and neon."),
      ch("Neon Docks", ["Wide open arenas where one blast can set off the next.", "Plan your chain reactions."], "The docks go quiet. Heat blows in from below."),
      ch("Ember Core", ["Hidden doors, crowded bots and tight bomb supplies.", "The Bots' control room is at the very bottom."], "The last Bot powers down."),
    ],
    epilogue: ["The core goes cold. The Bots stand still, and the only noise left is the hum of the lights.", "Not every level is cleared perfectly yet. Go back for three stars."],
    epilogueTitle: "Grid Clear",
  },
  cratecourier: {
    prologue: ["You are the courier who never loses a package. Deliver every crate to its pad, in four depots, without cornering yourself."],
    chapters: [
      ch("Warehouse Row", ["Plain floors, heavy crates. Learn to push without cornering yourself.", "Think first, shove second."], "Row complete. The ice dock is next."),
      ch("Frozen Dock", ["Ice! A pushed crate keeps sliding until it hits something.", "Use walls to stop it."], "Dock complete. Next, the factory with the holes."),
      ch("Pit Factory", ["Holes swallow crates. Fill each one, and it turns into floor.", "Count your crates."], "Factory complete. One more depot."),
      ch("Grand Depot", ["Everything at once: ice, pits and plenty of crates.", "Take your time."], "Every crate is where it belongs."),
    ],
    epilogue: ["Every depot is tidy and every crate is on its pad. The manager leaves a note: best courier we have ever had.", "See if you can do it in fewer moves."],
    epilogueTitle: "Delivered",
  },
  fireflyjars: {
    prologue: ["Fireflies sleep in jars on the shelves of an old shed. When they wake, the whole night lights up. Tap a jar, and some of its neighbours wake too."],
    chapters: [
      ch("Moth Hollow", ["A shelf of jars. Tap one and its four neighbours flip too.", "Work out the order."], "Every jar glows. The next shelf is out by the pond."),
      ch("Frost Pond", ["Cross jars: a tap flips the jars on its four corners, not the ones beside it.", "Think diagonally."], "The pond glimmers. The garden is next."),
      ch("Glow Garden", ["Ring jars wake all eight jars around them. Big flips, so plan ahead.", "One tap can undo everything."], "The garden is alight."),
    ],
    epilogue: ["Every jar is open and the whole night is lit with tiny, drifting stars.", "You can still fix the harder boards in fewer taps."],
    epilogueTitle: "Night Lights",
  },
  gardenguards: {
    prologue: ["The Gloom Gang wants to turn the veg patch into a parking lot. You have seeds, sunlight and a lot of very stubborn plants."],
    chapters: [
      ch("Sunny Patch", ["Daytime in the veg patch. Sunlight rains dew, so plant, grow and hold the lanes.", "Start with the sunflowers."], "The patch is safe. But night is coming."),
      ch("Moonlit Garden", ["Night time: no sunlight, so Dewbloom is your only income. Hoppers leap over your front line.", "Plant dew first."], "The moon sets. Snow is falling on the hills."),
      ch("Bramble Hills", ["Brutes lumber in, huge and slow. Time to stack your firepower.", "Don't let them reach the house."], "The hills are clear. Only the Gang's castle is left."),
      ch("Gloom Keep", ["The Gang's own castle. Everything attacks at once, and the Queen is waiting.", "Plant everything you have."], "The Queen retreats. The gates fall."),
      ch("Endless Garden", ["Word spreads. Every Grub in the county wants a go at your patch, and they keep coming.", "After each round, pick a perk. Between runs, spend your Seeds. See how long you can hold."], ""),
    ],
    epilogue: ["The Gloom Gang packs up and leaves. The patch is quiet and the sunflowers lean toward the morning.", "Some lanes were close. You could clear them with fewer plants."],
    epilogueTitle: "The Patch Is Safe",
  },
  gemgarden: {
    prologue: ["The old garden used to sparkle. Now the gems have scattered and the soil is dull. Match them, and the flowers will come back."],
    chapters: [
      ch("Dewdrop Meadow", ["Match gems in the morning sun and learn the tricks.", "Four in a row makes something special."], "The meadow blooms. The greenhouse door creaks open."),
      ch("Bloom Greenhouse", ["Make every patch of soil burst into flowers.", "Match on the dirt."], "The glass fills with flowers. Outside, the frost is coming in."),
      ch("Frostpetal Hollow", ["Crates block the way. Match next to them to crack them open.", "Free the buried gems."], "Frost melts from the crates. The orchard glows below."),
      ch("Starlight Orchard", ["Carry the golden acorns down to the roots.", "The last tree is waiting."], "The acorns reach the roots, and every tree lights up."),
    ],
    epilogue: ["The whole garden sparkles again, from the meadow to the orchard.", "Some levels can still be cleared with fewer moves."],
    epilogueTitle: "In Full Bloom",
  },
  puttplanet: {
    prologue: ["The Galactic Mini Golf Tour has one rule: finish every hole. Start on a small moon and work your way out to the gas giants."],
    chapters: [
      ch("Pebble Moon", ["Quiet craters and friendly walls. Learn to aim, bank and carry the water.", "Easy does it."], "Moon done. Mars is red and rusty."),
      ch("Rusty Mars", ["Sticky red sand, lava lakes and winding canyons.", "Keep it out of the lava."], "Mars done. The comet is cold and slick."),
      ch("Frost Comet", ["Slippery ice, speed pads and pinball bumpers.", "Everything is faster here."], "Comet done. Only the giants are left."),
      ch("Gas Giants", ["Planets pull the ball, portals warp it and windmills spin in the way.", "Bend it round the planet."], "The last putt drops."),
    ],
    epilogue: ["The tour ends in front of a huge swirling planet and a very small hole.", "You can still beat par on every course. Go and try."],
    epilogueTitle: "Tour Complete",
  },
  snipdrop: {
    prologue: ["A small hungry critter is waiting for a glowing berry. The berry hangs on ropes. You have a very sharp little blade."],
    chapters: [
      ch("Berry Patch", ["Learn to snip: one rope, two ropes, and a swing.", "Cut, drop, feed."], "The critter burps happily. A grove lies ahead."),
      ch("Bubble Grove", ["Bubbles lift the berry. Tap them to pop at just the right moment.", "Timing is everything."], "Pop. The caverns are next."),
      ch("Spike Caverns", ["Spikes bite! Swing and float past them.", "Keep the berry safe."], "Out of the dark and up into the sky."),
      ch("Sky Factory", ["Everything at once: ropes, bubbles, spikes and tricky ledges.", "The last critter is very hungry."], "The final berry lands."),
    ],
    epilogue: ["Every critter is full and the berries are all gone. You put the blade away.", "There are still stars hidden in every level. Collect them all."],
    epilogueTitle: "Everyone Is Fed",
  },
};
