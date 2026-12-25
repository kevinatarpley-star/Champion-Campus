# Trees, grass, water, sky and circuit: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- atmosphere.js: the spring sky, the sun (`api.sun`), fog, the turf texture and a meadow layer. landscape.js: the pear-shaped valley, wooded hills (a painted texture with cutout tree lines), cherry and dogwood trees, gardens, groves. It returns `{tree, grove}` for other modules. track.js: the circuit.
- Trees are crossed leaf cards and look flat up close. Nothing outdoors moves. The lakes are flat colour with reeds.
- The valley floor is big: 355 parked cars and ten buildings stand south of the circuit. Anything planted in numbers must be instanced.

## 2026-12-25 16:44 · Every tree is on a list for the pictures
- landscape.js writes down where each tree stands (api.planted) and names its materials, so render/pano.py can stand real trees in the same places.

## 2026-12-25 18:20 · A true eighth-mile drag strip, and a wider valley to hold it
- Done live with Kev, who said: "We also have space for a 4x4 area and a drag strip." New file track-strip.js, tour stop `strip`, on the campus map list, with a walk in from the boulevard and a road from the west parking field.
- landscape.js: the valley floor is 66 m wider on the west side and 80 m wider in the south-east (one line in outline()). render/logic.cjs fails if the hills come back over the strip. The hills and the far tree line lost most of their pink and white: from the ground it read as drips of paint.
- Every measure is published. FIA, Procedures for the Recognition of Drag Strips 2023, 3.1: 18.5 m between the walls, two 100 mm centre lines with a 100 mm gap, walls 760 mm tall on the strip and 990 mm beside the braking area, water box 15 to 20 m behind the start line, sand trap 50 m long and 2 m wider each side, public 10 m from the wall. FIA wall specification 2022: 200 mm thick, 4 m blocks, 20 mm joints. FIA race procedures 2023, 14: the Christmas Tree 40 ft in front of the guard beam, pre-stage centre 95 in and first amber 84 in up, stage beam 340 mm and pre-stage 518 mm before the guard beam, 66 ft speed trap. NHRA 101: blue ring (pre-stage over stage), three ambers, green, red; ambers and green half a second apart. Portatree Professional Tree: 5 x 5 in black body, bulbs 7 in apart. NHRA brochure: timers at 60, 330 and 660 ft.
- NOT TO THE FIA'S LETTER: its braking area for a new eighth mile is 600 m. The valley holds 232 m and the sand trap, which meets New Jersey's rule (13:62-12B.7: stopping room at least equal to the race distance). Not published, so chosen by eye: bulb face size, how the rubber lies, the stands, the control tower, the finish bridge (6.6 m clear, over New Jersey's 14 ft).
- No car stands on it, and none until one is accurate. Next: tire marks where cars turn off, a scoreboard once Kev says what it shows, the 4x4 ground on the south-east side.
