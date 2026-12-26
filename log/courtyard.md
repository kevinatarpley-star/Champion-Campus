# Courtyard life: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- plaza.js builds four stations at 24.8 m from the centre on the diagonals: food truck (south-east), electronics wall (north-east), tool wall (north-west), racing simulators (south-west). Each station is a group turned so its own +Z faces the turntable. Its `spots` list feeds four tour stops, and the tests look for the four names as written.
- A turned group makes a wide collision box, so the stations use many small `block` calls.
- commons.js holds the canopy, the turntable car and four gallery cars. hangout.js holds the lounge, coffee bar and billiards. pavilion.js holds the pool terrace and stage.
- Nothing in the Commons moves yet except the turntable. `api.animate` is new and unused.

## 2026-12-25 16:43 · Real seats round a living tree, a pool with depth and one true set of wrenches
- Done live with Kev, who said: any tool or car part must be 100% accurate, if not remove it; the couches and pool looked fake; the entire thing looks like a cartoon.
- commons.js: the five display cars and the orange ring sofas are gone. An oak stands in the middle in a stone bed with a timber seat, with four groups of leather sofas, armchairs, lounge chairs and marble tables round it, and four planted islands with tables where the gallery cars stood.
- pavilion.js: the pool follows every line of sight down through rippled water to a mosaic floor 1.35 m down, with moving nets of light, and mirrors the stage. Loungers replaced by tables and planted troughs.
- plaza.js: the drawn tool board, chests, vise, jack and tires are gone. The tool wall holds one set of combination wrenches, 8 to 24 mm, built from the published table of the Stubai 2045 (DIN 3113 A): jaw, ring, thickness and length of all 16 sizes. The table does not give the section of the handle, which is drawn to blend. The electronics wall has no fake scan tools and no made-up readings, and the simulator screens no made-up speed or lap time.

## 2026-12-25 17:32 · Kev's logo on the stage screen and the lectern
- Done live with Kev, who sent his real logo and said to use it where it is needed. It comes from brand/ through api.stamp() and api.plate() (rule 13 in LANES.md). Checked in pictures from the stop and up close.

## 2026-12-25 18:20 · The last made-up stripes are gone from the Commons
- Done live with Kev (rule 13 in LANES.md). The ring over the lounge and the coffee cups carry his real logo in place of three red stripes.

## 2026-12-25 19:32 · Walnut that is brown, not red
- Done live with Kev ("the entire thing looks like a cartoon, I want it to look real").
- commons.js: the walnut finish (benches, slats, tables, stage) had the red of mahogany. Its tint now takes the red out.
