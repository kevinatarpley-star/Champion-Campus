# Buildings and arrival: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- facades.js works in each hall's own space on halls B, C and D (local +Z faces the Commons, the hall spans x -24.8 to 24.8 and z -53.7 to -32.3): roofs, outer-wall lettering, cedar, the sign at each stair. It is built after the reflection pass so outdoor metal and glass reflect the sky, and it now receives `ctx` with the planting helpers.
- stairs.js holds the three stair and elevator towers. The walk reads its `surface`, `call` and `path` functions, and the tests walk both flights and ride each elevator, so keep the tread positions and the landing heights (4.125 m and 8.25 m).
- approach.js holds the road, ramps, bridge, roundabout and tower, boulevard, main entrance, ten unnamed buildings with painted glass, two parking fields with 355 simple cars, and two lakes. Its `surface` function is what the walk stands on.
- The headquarters floors on hall A have no stair tower outside. A tower there would need walking rules in campus.js: ask the director first.

## 2026-12-25 16:42 · No show cars and no parked cars on the approach
- Done live with Kev, who said: any tool or car part must be 100% accurate, if not remove it; the couches and pool looked fake; the entire thing looks like a cartoon.
- The two show cars on the boulevard are planted islands with a tree, and the simple parked cars are gone from the parking fields.

## 2026-12-25 17:32 · Kev's logo on the two entrance pillars
- Done live with Kev, who sent his real logo and said to use it where it is needed. It comes from brand/ through api.stamp() and api.plate() (rule 13 in LANES.md). Checked in pictures from the stop and up close.

## 2026-12-25 19:31 · Dark water in the ponds, lawns to match the grounds
- Done live with Kev ("the entire thing looks like a cartoon, I want it to look real").
- approach.js: the two ponds were baby blue. They are dark water that mirrors the sky. The mown lawns took the natural green of the grounds.
- Next: the road ends in a square step 6 cm high on both sides just outside the main entrance (look down at #see=go:46,447,1.2,-.2). Painted yellow windows by day (Curtain wall) read as cardboard: in the look-around pictures they are dark glass.

## 2026-12-25 21:20 · The boulevard narrows into the road without a step
- approach.js: the four lanes ended in a square corner on both sides, 1.3 m past the edge of the two-lane road, right where a visitor stands at the main entrance. The outer edges now run out exactly at that road's edge, 26 m past the pillars.

## 2026-12-25 22:37 · Real rooms behind the boulevard glass
- Done live with Kev ("the entire thing looks like a cartoon, I want it to look real").
- approach.js: the painted yellow windows are gone. The shader works out a room behind every 4.4 m of glass for where the visitor stands: ceiling lights, desks, screens, doors, blinds in one room of four. No geometry. The lean renderer and the offline pictures use a calmer daytime picture of the same glass.
- The canopies over the entrances have cedar boards and six downlights each.
- Next: a lobby with depth behind the entrance doors.

## 2026-12-25 23:01 · The bridge edge no longer flickers
- approach.js: the navy beam and the concrete deck of the bridge shared one plane for 20 cm and flickered in stripes. The beam ends under the deck now.

## 2026-12-25 00:59 · Boulevard glass and roads under the measured light
- approach.js: roads and walks take the scanned asphalt and the cast slabs; the rooms behind the glass are as dim by day as real ones.

## 2026-12-26 02:57 · Kerbs, steps and battens in real stone and cedar
- Done live with Kev ("Does this look real to you?").
- approach.js, stairs.js, facades.js: kerbs, bridge edge, treads and landings are cast stone, battens are cedar, the soil in the beds is mulch, the fascias have joints.
