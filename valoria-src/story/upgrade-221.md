# Upgrade 221 (27 Dec 2026): Valoria act one, 18 missions, private

**User asked (26 Dec, 21:24):** the night look is right. Make the 100-hour game, 10 hours at a time. After the first 20 hours, publish to tapandscore and make it a main-banner game **in place of Ashtide**. Not yet done: publish only when about 20 real hours exist.

## What exists
- Act one, missions 1.1 to 1.12, and six side missions "The deep shafts" (blue fire). 163 voiced lines, about 165 lost names to collect (every 8 give health, every 20 give one more shadow step).
- New: 27 kinds of room, traps (blades, clapping walls, fire floors, moving and falling stones, rising water, archer), braziers (F), quiet walking (X), "show me the way" (V), stealth kills, mission list, automatic saves, new enemies (captain, risen, Isolde, Nadira, Gaoler, the two Gaolers fight).
- **Honest length:** a computer player that never gets lost needs about 65 minutes. Estimate for a new person: 3 to 4 hours. NOT ten. No human has been timed.

## How it is built (/home/claude/val/web/src)
- `missions.js` lists missions as rooms with options. `rooms.js` = room kinds. `things.js` = moving parts. `mason.js` = walls and dressing. `run2.js` = builds and runs a mission. Mission 1.1 is still `level1.js` + `run1.js`.
- `botrun.sh "<index>"` plays a mission start to end. `bakem.sh <index> <id> <rays>` works out its light (about 4 min each). **Changing walls or models needs a new light bake for that mission**; the page says "light is out of step" otherwise.
- `look.sh <index> out.jpg` makes a picture of every room. `pack.sh` then `py/onefile.py` makes the single file (109 MB). The single file has all missions unlocked for review (VAL_ALL); the site version unlocks them in order.
- Voices: `vo/collect.mjs`, `run.py`, `pack.py`.

## Next
Block one still needs roughly 6 more hours: act two (The Bazaar Under Cloth) needs new market art and characters (do not reuse palace rooms with new names). Then act three. Do not use the "Draven Knight" model: it looks like a Dark Souls armour set.
