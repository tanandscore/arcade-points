# Upgrade 222 (27 Dec 2026): Valoria, nobody gets stuck

**User said (27 Dec, 01:25):** some jumps are impossible because platforms are missing; could not get past the first room; the game is still smooth.

**Cause:** the test player knew every move, so it never showed that a person cannot see the route. Wall marks were stored but never drawn, in any mission.

## Changed (`web/src/guide.js`)
- Gold arrows on every wall or column meant for running or climbing.
- A short instruction on entering each kind of room, repeated after a fall. Hints are now top right.
- After a fall (first fall in 1.1 to 1.3, second fall later), or about 75 seconds without progress, the shadow lays a glowing bridge, and a stone that lifts her where there is a climb. It stays.
- After three falls in one room, N goes on to the next room.
- The two-column rooms in 1.2 and 1.3 have the bridge and lift from the start.
- Easier jump: a little higher, more time at the edge, wall run catches from further away.

## Checks
- `clumsy.sh "<index>"`: a player that only walks and jumps, using only the helps. Passes every pit and climb in all 17 new missions. `l1.sh` does the same for 1.1. **Run this for every new mission, not only `botrun.sh`.**
- All mazes flood-filled: every fire and exit can be walked to.
- No light bake was needed (helps are separate moving stones).
