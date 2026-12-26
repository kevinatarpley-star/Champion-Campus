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

## 2026-12-25 18:15 · The 4x4 ground: about three acres of shaped earth, south-east of the boulevard
- Done live with Kev ("We also have space for a 4x4 area and a drag strip"). New file landscape-trail.js, tour stop `trail`, on the map list, with a walk in from the boulevard over the east parking field. One loop trail in red Piedmont clay: moguls, side slope, mud, a hill climb, a rock garden, a rock climb, a pole crossing, a brook to drive through, and sand.
- Followed as published: tread 8 to 9 ft (USFS, Designing Sustainable Off-Highway Vehicle Trails, table 4-2, read from a summary and not checked against the page itself). Grades and side slope to about 20 degrees, rock to 12 in, water to 12 in (Colorado Association of 4 Wheel Drive Clubs scale, levels 5 and 6, on americantrails.org). Water below the wheel hub (BLM 4x4 handout). Rock climb 45 ft long and 7 ft tall, moguls, poles, sand and mud (T1G training course). Green circle, blue square, black diamond (American Trails).
- Chosen by eye, because no source gives them: the height and spacing of the moguls, the size and spacing of the poles, where each obstacle lies.
- The clay, sand and wet ground are mixed in the material's own shader, so recovery.js must leave '4x4 earth' alone (userData.whole). For offline renders export.cjs writes its pictures as trail-*.png.
- The painted tree line has four times the leaves, each much smaller, and real pines and ash stand in front of it here.
- Checked in pictures on desktop and on phone settings (plain and low graphics). Cost at the stop: 368,419 triangles on desktop, 260,056 on a phone. Not checked: a real phone or a headset. No vehicle stands on it, and none until one is accurate.

## 2026-12-25 19:29 · A real sky, modelled trees everywhere, and natural lawns
- Done live with Kev ("the entire thing looks like a cartoon, I want it to look real").
- atmosphere.js: the sky is a photograph (mats/sky.jpg, Poly Haven, CC0), the same one as in the look-around pictures. The painted sky stays as the stand-in until it has loaded. The lawns lost their mint green: base tone 92,109,55, patches of thinner and drier turf, and a quarter of the flowers.
- landscape.js: all 181 trees of the grounds are modelled ones (api.prop): cherry for pink, flowering dogwood for white, oak and ash in new leaf. The leaf cards, the petal clouds and the painted bark are gone.
- Measured with everything loaded: campus 942,380 triangles (ceiling 1,050,000), entrance 796,635 (1,060,000), commons 453,265 (700,000), stairs 372,243 (450,000), advisor 327,346 (410,000), garage 155,004 (350,000).
- Next, most fake first: the belt of crowns on the ridge and the painted hills (from the air they are a hedge and a carpet). The look-around pictures show the goal: 12,000 modelled trees. For the walk, pictures of those trees on standing cards would do from 90 m on. Then real blades of grass near the visitor.

## 2026-12-25 21:22 · Painted grid lines meet edge to edge
- track.js: the painted boxes of the starting grid lay in one another at the corners and showed black dots in the look-around pictures.

## 2026-12-25 22:20 · Real woods on the hills
- Done live with Kev ("the entire thing looks like a cartoon, I want it to look real").
- landscape.js: the painted belt round the valley is replaced by some 17,000 trees: one for every 60 square metres of hill and one for every 95 past the ridge, pictures of the same modelled oaks, ashes, pines and cherries that stand on the lawns.
- The ground under them and the banks where the road cuts through are a scan of a real forest floor (mats/scans/forest_floor.jpg), dark under the crowns.
- Next: undergrowth and fallen wood where the lawn meets the woods; the flat green beyond them, seen from the air.

## 2026-12-25 22:35 · The real sky lights the campus
- Done live with Kev ("the entire thing looks like a cartoon, I want it to look real").
- atmosphere.js: the light on every surface and what shows in glass, water and polish now come from the photographed sky (mats/sky.jpg), with the woods on its horizon and paving and lawn below. The painted sky it replaces was 3.6 times as blue as red; the photograph is 1.5. Shade on concrete and asphalt is gray again.

## 2026-12-25 00:54 · Ground that holds from two steps away, and one lawn for the whole valley
- Done live with Kev ("still looks like a20 year old video game shading and lighting it needs to be better", "Does this look real to you?").
- atmosphere-ground.js: api.slabs (cast slabs, each its own pour, 7 mm joints with broken edges), api.terrazzo (marble chips under the dome), api.tarmac (scanned asphalt under the painted lines). All of it is worked out where the visitor stands, so nothing repeats.
- atmosphere.js: the lawns are real blades from above with the tones of a lawn; the big white flower blobs are gone, daisies have the size of daisies. The sun and its shadows come from light.js.

## 2026-12-26 02:14 · Cast stone and mulch
- Done live with Kev ("Does this look real to you?"): the campus has to hold from arm's length on his iPhone.
- atmosphere-ground.js: api.cast (cast concrete on any face, bent or straight, in the material's own colour), api.mulch (the forest floor scan without its moss) and shine for api.slabs (honed and sealed floors). api.terrazzo now works on upright faces too.

## 2026-12-26 02:54 · The 4x4 ground: scanned clay, scanned rock, grass in tufts
- Done live with Kev ("Does this look real to you?").
- landscape-trail.js: the drawn clay with its round painted stones is a dyed scan of a stony track. Boulders wear scanned rock with moss on top (api.boulder). Each tuft of long grass is a clump of 64 bent blades; it was a flat card.
- landscape.js: planters of cast stone, cedar seats, mulch. Fallen petals are the size of petals, not of saucers.
