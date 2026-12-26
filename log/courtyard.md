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

## 2026-12-25 21:12 · A real food truck and real racing simulators
- Done live with Kev ("the entire thing looks like a cartoon, I want it to look real").
- plaza-truck.js: the food truck is a walk-in van built to the maker's sheet for a food truck body (Morgan Olson on the Ford F59, 14 ft body: wheelbase 158 in, length 285, width 96, height 120 to 124, rear overhang 84 with the 12 in grated bumper, twin 19 in rear doors; morganolson.com, Ford F59 FOUNDATION food truck) on the wheels that fit it (Accuride 50180: 19.5 x 6.75, eight holes on 275 mm, four hand holes; tires 225/70R19.5). It now serves on the curb side as real ones do. The sheet does not give the shape of the nose, the glass and the lamps: those are drawn as such vans look, and no maker is copied. The kitchen behind the window is a room. Kev's logo is on the street side and the cab doors.
- plaza-rigs.js: three rigs of slotted 40 x 80 mm bars with a bucket seat, a 300 mm wheel on its motor, pedals and three 32 in 16:9 screens at true size, showing Champion Circuit. The screens carry no made-up times or readings.
- plaza-kit.js: rounded boxes, plates with holes, turned shapes and pipes, gathered into one mesh for each material. Use it for the next real thing.
- Measured: commons 452,277 triangles (700,000), campus 995,140 (1,050,000), entrance 849,395 (1,060,000), stairs 371,277 (450,000).

## 2026-12-25 22:39 · The wrench set is looked at from close by
- plaza.js: the Tool wall stop stands an arm's length from the board, under a brighter lamp (LED warm tools), so the sixteen wrenches and their sizes can be read.

## 2026-12-25 01:01 · Terrazzo under the dome, slate in the lounge, a lit kitchen in the truck
- Done live with Kev ("still looks like a20 year old video game shading and lighting it needs to be better", "Does this look real to you?").
- commons.js: polished terrazzo and honed slate that mirror the room. plaza-truck.js: clear dark glass that mirrors, and its lamps light the kitchen. plaza.js: the lamp over the wrenches lights them.

## 2026-12-26 02:16 · Real wood, stone counters, cast planters, no painted glow
- Done live with Kev ("Does this look real to you?"): the campus has to hold from arm's length on his iPhone.
- commons-wood.js (new): api.timber lays the walnut scan on every wooden piece at its true size: grain along the piece, planks on wide tops, book-matched veneer on walls, end grain on the ends. Walnut, oak and deck in use. The drawn wood is gone.
- The bar counter is ground stone, the planters are cast concrete with mulch in a low mound, the sunken lounge has honed stone slabs. Brass is a metal now, not an orange paint.
- The billiards table has wooden rails and frame. The painted halos round the lamps are gone: the lamps light the counter.

## 2026-12-26 02:44 · Stone, soil and cedar for everyone
- Done live with Kev ("Does this look real to you?").
- commons-wood.js: api.stonework(colour), api.woods(colour,name) and api.earth() give any module cast stone, real wood or mulch. Kiosks, stage and columns are clad in sheets with joints.

## 2026-12-26 03:54 · The food truck has pressed headlamp glass
- Done live with Kev ("Does this look real to you?").
- plaza-truck.js: his picture of the nose showed white plates where the headlamps are. They are sealed beams of 200 by 142 mm now, silvered, with fields of flutes pressed in the glass; the turn signals are ribbed amber.

## 2026-12-26 06:06 · The lamps over the bar have a name
- Done live with Kev ("Does this look real to you?").
- hangout.js: the glowing discs under the hanging shades of the coffee bar and the billiards table are a material of their own, LED warm hanging. The walk looks the same. In the look-around pictures they are real lamps now and light the counter, the shelves and the cloth.

## 2026-12-26 07:23 · Bushes that stand in the mulch
- Done live with Kev ("Does this look real to you?").
- commons.js, pavilion.js: the bushes stood on their stems and seemed to float. They sit 7 cm deeper and are a fifth wider.
