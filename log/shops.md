# Training garages: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- garages.js builds the four halls with eight bays each: 32 lifts, benches, tool chests, windows, bay numbers. doors.js draws the sectional doors from two instance buffers per hall. shop-finish.js loads the block and floor maps (block tint 0x1f3862). engine.js is the V8 exhibit.
- The lifts move and the tests drive all 32 doors, so keep `lifts`, the door openings and the bay spacing.
- Equipment is made of boxes and plain cylinders. Floors have no tire marks. That is the work.

## 2026-12-25 16:43 · The bays are cleared of everything that was not accurate
- Done live with Kev, who said: any tool or car part must be 100% accurate, if not remove it; the couches and pool looked fake; the entire thing looks like a cartoon.
- Gone from all 32 bays: lifts, cars on lifts, hoses and impact guns, oil drains, tire machines and balancers, tires, diagnostic carts, jacks, cans, cases, the wrenches on the rail and the made-up scope pictures. engine.js (the V8 made by an image generator) is deleted. The benches are rebuilt with steel tops, dark cabinets and deep red drawers.
- A lift comes back when we have real measurements. Rotary's documents (SPOA10-AV cut sheet, IN20384P manual, SPO10 cut sheet, read today) give heights, widths, drive-through and arm reach, but not the column section, the base plate thickness or the pad size.

## 2026-12-25 20:35 · The halls read as real rooms: navy walls with wear, a steel deck overhead, a lived-on floor
- Done live with Kev, who asked "Is it looking real yet?" and then to go on with a bay. The walls had come out royal blue: the block paint is now a quieter navy, because the film curve in campus.js deepens colour. Wall wear (grime from the floor up, scuffs at hand height, faded patches) and floor wear (oil under where an engine stands, drips, a paler walk along the doors) are one see-through layer each, drawn once for a whole wall or floor so nothing repeats.
- The ceiling was a flat slab that came out olive. It is now the underside of painted roof deck, a rib every six inches. The roof trusses are black, as in Kev's film. The wall stripes went from bright red to the red of the drawers.
- NO LIFT YET, on purpose. Looked again tonight. BendPak 10AP (manual, flyer and product page): height 145 in, width 135 or 145, inside posts 108.5 or 118.5, outside 127.5 or 137.5 (so posts are 9.5 in deep), drive-through 92 or 102, arms 24.5 to 50 in front and 32 to 59.25 rear, pad 4 in at its lowest. Atlas Platinum PVL10 (mechanicsuperstore.com): posts 7 x 10 1/4 in in 6 mm steel, base 15 x 18, height 139 7/8, inside 107 3/4, three-stage front arms and two-stage rear. Still missing for both: arm tube sizes, pad diameter, base plate thickness, overhead beam. They are in drawings (assets.bendpak.com) and in the PVL10 manual, which need Kev's permission to open. Kev was asked for the make, model and photos of a lift and a toolbox in his own shop: that is the better answer.
- Next: sun through the back windows of the hall that faces west, laid on the floor in the shape of the panes. The classrooms' block is still royal blue and their ceilings olive (rooms lane).

## 2026-12-25 00:56 · A real technician bench in all 32 bays, on the wall, and real painted block
- Done live with Kev ("still looks like a20 year old video game shading and lighting it needs to be better", "Does this look real to you?").
- His picture of the bench showed two faults: the cabinets were plain boxes, and the bench stood 1.4 m off the wall with the wall cabinets hanging in the air.
- garages-bench.js: built to the sizes Rousseau Metal publishes for its technician stations. Three cabinets 48 in wide, 27 deep, 30 in housing on a 4 in recessed base, drawer fronts 3, 3, 4, 4, 6, 6 in with full-width handles, 1 3/4 in stainless top with a no. 4 finish at 36 in; over it three flipper-door cabinets 48 x 14 x 21 in, a light under them, perforated panel with holes 1 in apart. Sources: R cabinet brochure (cisco-eagle.com, Rousseau-Flyers/Drawer-Cabinet-Brochure.pdf) and the automotive catalog (heyzine, dfae4803705e). Not in the papers, so drawn as such cabinets look: the section of the handle, the 1 in frame, the 2 in setback of the base, the 1/8 in gaps. No name and no lock on it.
- shop-finish.js: painted concrete block worked out as relief (16 x 8 in units, 3/8 in tooled joints, pores, roller stipple). blockWalls() gives it to every block wall on the campus. The old painted-on corner shadows are gone: they still showed where the lift posts had stood.

## 2026-12-26 02:22 · Brass is a metal
- The same brass as in the Commons.

## 2026-12-26 03:02 · Joints in the fascias
- The fascias and piers of the bays are clad in sheets, with joints.

## 2026-12-25 · The ground floor and a lecture hall, from Kev's five pictures

- Every hall is now a four-bay shop and nine rooms: reception, waiting, classroom, corridor, two offices, a parts and service office, three restrooms. 16 lifts in place of 32. Each is a flush pair of red runways and still raises and lowers. The first door of each hall stands open, the other three are shut and open on request.
- A taken-apart four-cylinder engine hangs on wires in each lobby.
- A round lecture hall stands between halls A and D, with a car on the stage. The two groves and two small gardens that stood there are gone.
- Light is baked in Blender (render/interiors). rooms.js draws it with reflections taken inside each room.
- logic.cjs now walks to every room of every hall and up the lecture hall aisle, and checks the doors' starting positions.
- Not tried on a real phone or headset. No people in the rooms: nothing built here would pass for real.
- The stairs view now looks into two furnished buildings, so its ceiling went from 450,000 to 480,000 triangles. The Commons, the heaviest view on foot, draws 630,000 of 700,000.

## 2026-12-26 08:30 · The ground floor rooms and the lecture hall are merged in and published
- Kev chose to publish the rebuild above on 2026-12-26. The halls are now the four-bay shops and rooms of that rebuild (garages.js, rooms.js, rooms/), not the 32 cleared bays. The flush red runway lifts stay: they are in the picture Kev calls the one he has been looking for. The rule above still holds for anything new.
- To change a room, change render/interiors and bake again (render/README.md). Editing garages.js alone does not reach the rooms.

## 2026-12-26 04:56 · Shop fronts of real glass, and rooms lit against the day outside
- Done live with Kev ("Does this look real to you?").
- rooms.js: from outside the panes showed one flat grey-blue. They mirror the Commons now: the ring of light, the clouds, the trees, stronger the flatter you look.
- The rooms are drawn half as bright as before against the light outdoors, and the eyes open wider in them (ROOMS in campus.js). From the Commons they look like rooms behind glass, and from inside the day outside is bright; it looked like dusk.
- garages.js, lecture.js: joints in the fascias, brass that is a metal, cast stone at the way into the lecture hall. The rooms themselves are untouched.

## 2026-12-26 06:45 · Every wall of the shops mirrors the room it faces
- Done live with Kev ("Does this look real to you?").
- rooms.js: a wall between two rooms was built with one of them and mirrored that one on both sides. The navy wall in reception mirrored the white classroom behind it, so it looked like grey fog with a dark patch in it. Some 400 square metres in every hall were wrong like that. Each side now mirrors the room it faces: the smallest one that holds a point just in front of it. The pictures of the rooms are the layers of one texture, so it costs no extra drawing, and 20 textures less.
- A pane mirrors the room the visitor stands in. From the shop the glass of the classroom shows the lamps and the lifts, from inside the classroom it shows the classroom.
- rooms/a-light.jpg and b-light.jpg measured again with 96 samples in place of 20. The mottled spots on floors, walls and ceilings of the offices, the restrooms and the classroom are gone, and chairs and tables stand on sharp soft shadows. Checked against a trace of the same wall under the same light (render/interiors/look.py).
- render/interiors/bake.py: `arch` works in passes and can do the small rooms alone, `light` writes the light picture alone.
- Still there: faint smudges round the lamps in the ceilings of the back rooms. A longer run is on.

## 2026-12-26 07:48 · Cleaner light in the back rooms and the lecture hall
- Done live with Kev ("Does this look real to you?").
- rooms/a-light.jpg, b-light.jpg: classroom, corridor, offices and restrooms measured once more on their own with 192 samples (`arch a 16 12 small`). Walls and floors are clean. In the ceilings a faint smudge is left beside the lamps.
- rooms/lecture-light.jpg: 96 samples in place of 20.
- The files got smaller, because grain is hard to pack.

## 2026-12-26 13:38 · One navy on every block wall
- Done live with Kev ("Does this look real to you?").
- shop-finish.js: the block walls upstairs and outside were a bluer paint than the ones on the ground floor (0x1f3158). They take the navy of render/interiors/kit.py now (0x202f4c).
