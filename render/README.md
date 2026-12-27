# Campus pictures

Two kinds of picture show the campus on the page before the walk opens. Both come from the same JavaScript models as the walk, in metres.

- **Look-around pictures** (pano/): one 360 x 180 degree picture for each tour stop, taken at the visitor's eye. panorama.js wraps it round the visitor. Light, shadow and reflection are traced, so it is far more real than the walk.
- **Stills** (views/, thumbs/): the first look of each look-around picture, cut from it.

## Making one again

1. `pip install --break-system-packages bpy OpenEXR`, `npm install --no-save @napi-rs/canvas`, `bash render/oidn/install.sh`. Blender 5.3 comes as a Python module, no Blender program is needed.
2. `node render/export.cjs` writes the campus as it stands to render/exported, and the places of the furniture, plants and trees to render/exported/props.json.
3. Try the stop small first: `python3 render/pano.py 1536 5 commons` (about a minute). Look at it all the way round.
4. `python3 render/pano.py 4096 9 commons` makes the real one, render/commons-pano.jpg. On two processor cores a courtyard stop takes about 12 minutes, a stop on the grounds 6, a room in a hall 15. It needs 5 GB of memory at the end: run nothing else beside it on a machine with 8, no browser and no tests.
   Where small signs or a dim room came out soft, render that piece again with many samples and lay it in: `PIECE=.36,.67,.47,.585 python3 render/pano.py 4096 40 commons`, then the same `PIECE` with `python3 render/pano.py lay commons`.
5. Copy it to pano/<stop>.jpg. A new stop also needs a line in around.js: the picture, the first heading to the right and the first tilt up in radians from the stop's own heading, and the first heading on a tall phone.
6. `python3 render/pano.py still <stop>` cuts views/<stop>.jpg and thumbs/<stop>.jpg from it. A standing place needs none.
7. Open the stop with `node render/look.cjs` at 1240 x 804 and at 390 x 844 with touch.

A standing place between two tour stops, so the photo-real walk has no long jump (`boulevard`, `roundabout` and `span`, up on the bridge, so far): its eye and the point ahead in STOPS, and in around.js a name in `spots`, the picture in `around`, the eye and heading in `places` and arrows both ways in `ways`. It is not in the row of pictures and has no link of its own: a visitor comes to it by an arrow, so give the landing tool the tour stop the arrow starts from. `node render/logic.cjs` checks that a visitor can stand there, at the height the walk gives that spot (on the bridge 6 m up, so the eye is at 7.64).

A place three metres or more above or below the one before it shows as a name pin at its true spot, not as an arrow on the ground, and a visitor who steps up or down to it sees its first look from `around` (on one level they keep facing the way they walk). So point such a picture at its best side and set its first tilt with care: `span` faces down the main straight.

A second eye for a headset: `python3 render/pano.py 4096 9 commons right`, copied to pano/<stop>-right.jpg and listed as the fifth item in around.js. `python3 render/pano.py pair commons` checks that the two belong together. Both eyes must come from the same campus: when a stop's main picture is made again, make the right one too or take the fifth item out. With no right picture a headset shows the main one to both eyes.

## What makes it look real

Every stop takes these from render/pano.py. They are the first things to improve, because every picture gains from them.

- **Sky** (`real_sky`): a photographed sky, turned so its sun stands where the campus sun stands. The sun's own light is taken out of the photograph and given to one lamp of the true width, so shadows are sharp near an object and soft far from it.
- **Furniture, plants and trees** (`real_pieces`): the finished pieces of exhibits/props, at the places the walk gives them. The walk's leaf-card trees are left out and a modelled tree stands in each place. A bush takes its richer twin, `bush-rich`.
- **Woods** (`real_forest`): about 12,000 modelled trees on the hills, oak, ash, pine and a few cherries, each a different size, turn and tone. None stand where the road leaves the valley. Beyond the ridge the land runs to the horizon and fades into haze. From the air `far_forest` adds trees out there too.
- **Grass** (`real_grass`): turf in soft patches of tone, never one flat green, and real blades near the visitor where a stop asks for `grass`.
- **Stone and asphalt** (`real_paving`, `real_ground`): under the dome the polished terrazzo of the walk (mats/terrazzo.webp, 80 cm to a tile), outside it chips of 6 to 14 mm and the stains of a concrete scan, on the roads scanned asphalt with fine cracks under the painted lines of the roads. The sidewalks of the grounds (Walk paving) are the cast slabs of the walk, 1.5 m wide, each a shade apart, with cut joints and dirt beside them; out of the export they came as one pale sheet. Where two sidewalks meet they lie in one another at the same height, which traces as a dark smear: `real_walks` gives each ribbon a height of its own, a millimetre apart, the ring round the tower on top. A sidewalk is a slab, not a sheet: the valley floor is one flat turf, the sidewalks lie 10 cm above it and the mown strip beside the boulevard 3 cm, so their rims hung in the air with a black gap under them. `real_walks` gives every rim a face down to the ground and 3 cm into it (`WITHOUT=slab` leaves the faces out, to compare).
- **Pool** (`real_pool`): a tiled basin 1.35 m deep. What lies flat under the water in the walk is cut away. The water bends the view and takes some red out, and the net of light that ripples throw lies on the tiles.
- **Windows** (`real_windows`): by day an office window is dark glass with the sky in it.
- **Halls** (`real_halls`): a courtyard stop shows the real ground floor behind the doors and the glass, built by render/interiors with its furniture and its lamps. `halls` says how much stronger its lamps and its light lines are than in the pictures taken inside, because here the eye is used to the sun. Far halls keep only their strong lamps. The lecture hall stands behind its glass the same way. This adds about 40 s of building and no noise worth naming.
- **Cast stone, mulch and board-marked concrete** (`real_stone`): the walk makes these in shaders, which do not come out of the export, so they are made again here and found by name: Cast stone, Mulch, Lecture hall concrete. So are the terrazzo of the counters (Counter stone) and the ground stone in slabs on the floors of the lounge and the classrooms (Lounge floor, Classroom floor).
- **Wood** (`real_wood`): the same for Cedar, Oak, Walnut and Deck, with the scan of the walk (mats/wood.webp) and the grain along each piece.
- **Painted block** (`real_block`): the relief of the walk's own block walls, mats/block-paint.webp.
- **Hanging lamps**: the discs under the shades of the coffee bar and the billiards table (LED warm hanging) are real lamps, like the strips in the food truck.
- **Paint and steel** (`real_finish`): nothing is one flat colour. Tone and shine vary a little, and edges are rounded by 6 mm so they catch light.
- **Colour**: a film-like curve (AgX, medium high contrast). A stop sets only its exposure, and a room under its own lamps the `kelvin` a camera would take out.

### The ground-floor rooms and the lecture hall

They are built once, in render/interiors, and used twice: path-traced for the look-around pictures, and with their light baked in for the walk. The stops with a window or an open door (garage, lobby, reception, waiting, lesson, lecture) are made by render/pano.py like every other stop, so the real sky, trees and courtyard stand outside; `hall` says which hall the visitor is in, keeps all its lamps and lets the sun in from the front left, as the walk has it. Office2 and restroom have no window: pano.py hands them to render/interiors/around.py. The stills of all eight come from `python3 render/interiors/around.py <stop> still`. `pip install --break-system-packages bpy` and `bash render/oidn/install.sh` first.

1. `python3 render/interiors/textures.py mats/in` writes the surfaces. `python3 render/interiors/look.py hall:a out.jpg 800 450 10 -21.5,41.2,1.75 0,42.6,2.9 21` is a quick look at a model (Blender space: X right, Y away from the Commons, Z up).
2. `LOW=1 python3 render/interiors/bake.py prep hall:a a` (also `hall:b b` and `lecture lecture`), then `prop a 64`, `arch a 16 8` (eight passes of 16 samples), `probe a 24` and `pack a`, which writes rooms/. With 20 samples in all, `arch` takes eight minutes a model on four cores, and floors and ceilings come out mottled. When only the light on walls, floors and ceilings was measured again, `light a` writes that picture alone. `plan a b` writes rooms-plan.js, what a visitor walks around. Then `node render/stamp.cjs`.
3. `node render/export.cjs`, then `python3 render/pano.py 4096 11 garage` writes render/garage-pano.jpg. Copy it to pano/garage.jpg, and `python3 render/interiors/around.py garage still` cuts the still and the thumbnail from it.

The sun keeps the compass bearing of SUN in atmosphere.js and sits lower indoors (24 degrees for the classroom floor, 20 for the training garage) so the windows throw long shadows. An outdoor stop leaves `sun_height` out, so it takes the walk's own sun, and sets exposure .4 (the Food truck stop). In the training garage the walk's own sun height never reaches the floor: the headquarters floors above overhang the rear windows, and only a sun below about 30 degrees slips under them. The sky repeats the blue and the cumulus of the walk. The classroom ceiling is lifted for the offline light only, because the walk's colours are tuned for its simple lights. The painted glow behind the wall pendants is hidden and the lamp discs give the light. A new stop needs an entry in STOPS at the top of render/pano.py.

The settings one stop can take are listed above `STOPS` in render/pano.py. Good to know:

- A room needs a low sun (`sun_height` 16 to 24) or its own lamps (`pendant`, `strips`), and an exposure of about 2. Outdoors the exposure is about .55, and .85 for a front in the shade.
- The halls bring their own lamps (`halls`). The dome pendants of the old bays are gone, so no stop needs `lamp` any more.
- Light passes at most 14 see-through layers. Things hidden under a see-through surface use them up and the picture goes black there: cut them away instead.
- Do not raise the glow of the light lines by day. At 1.5 they read as warm lines, at 4 as a game.
- The sun stands in the north-west. A picture taken toward the south-east has the sun on what it shows; taken toward the north-west it shows shaded fronts against a bright sky.
- Blossom: do not give the petal cards of a crown one shared facing through the mesh (tried 2026-12-27 with smooth faces and facings that point out of the crown). The crumpled look goes, but a white crown turns grey, most of all on its far side. Cards with their own facing stay brighter.
- Blossom, what does help: `flowers` (how much lighter the petals are, how far a flower leans from its card; every stop of the grounds takes 1.3 and 5 from GROUNDS). A card is half a metre wide, carries some sixty flowers and took the sun as one flat sheet. With `flowers` the facing wanders over the card a hand's width at a time, in the material and not in the mesh, so a white crown reads as flowers and not as folded sheets. Tried as full-size pieces, with and without (`WITHOUT=flowers`), on white crowns 10, 12, 15 and 20 m away: it holds.
- `flowers` is for white crowns only (dogwood). A pink cherry 8 m away turned paler and greyer with it and kept its sheets, and darker and greyer with the lean alone. So pink crowns have a pair of their own, `pink` (1.25 and 0 from GROUNDS): a quarter lighter with the pink kept, because every colour is lifted by the same share, and no lean. The courtyard stops (COURT) have neither: try them there first. `span`, `boulevard` and `roundabout` are made with `flowers`. `bridge`, `track` and `entrance` take it when they are made again.
- Blossom, the sheets themselves: `sprays` (3 and .8 from GROUNDS). A blossom card is flat, half a metre wide on average, with a whole spray of some sixty to a hundred flowers drawn on it, and 3,840 of them make a crown, so from 8 to 15 m a crown read as a heap of paper sheets. `sprays` cuts every card into 3 by 3 pieces. A piece keeps its part of the picture, turns its own way by up to .8 radians and stands a little before or behind its card; pieces with nothing drawn on them are left out. A spray becomes a loose bunch of flowers, each bunch takes the sun and throws shade by itself, and the outline of a crown is soft. Tried on 2026-12-27 as full-size pieces at `boulevard`, with and without: the pink cherry 8 m away and the white dogwood 15 m away. `SPRAY_LAP` (.08) is how far a piece reaches into its neighbours. With .15 and no `pink` the cherry came out denser and a fifth darker than with cards; with .08 and `pink` it is a tenth lighter than with cards.
- `boulevard`, `roundabout` and `span` are made with `sprays` and `pink`. Every other stop of the grounds takes them when it is made again, first `bridge`, `track` and `entrance`. COURT does not have them yet: its cherries stand 5 m from the eye, so try a piece there first (`WITH='sprays=3,.8;pink=1.25,0'`).
- A blossom tree within 20 m of the eye: render its piece again with 40 samples and lay it in (`PIECE=.19,.40,.40,.53` at `span`, a minute). With 14 to 20 samples the petals of a bunch run together, with 40 they stand apart.
- Trying a setting costs a minute and a half: `WITH='pink=1.25,0' PIECE=.29,.51,.43,.71 python3 render/pano.py 4096 16 boulevard` renders one piece at full size with that setting, for this run only. The scene is built in a minute, with the blades of grass.
- The blades of grass took three and a half minutes to place until 2026-12-27: each ray sent down to find the lawn was tried against all 12,000 trees on the hills. `real_grass` now stands that wood aside while it measures the lawn, and places the same tufts in ten seconds (at `roundabout` 2,194 and 2,787, before and after, and the same piece of lawn and of woods in the picture). So a stop on the grounds at 14 samples is made in eight and a half minutes, not twelve: give the time to samples, 20 fit under the twelve minutes of rule 15.
- Slab rims: `roundabout`, `boulevard` and `span` are made with them (up on the deck of the bridge they change nothing a visitor can see). Every other stop of the grounds takes them when it is made again.
- The block walls of the ramp and the overlook (Block wall approach) come out as one plain navy sheet. Weather in the paint was tried on 2026-12-27 as full-size pieces at `span` (fading in patches, damp and lime streaks, dust at the foot) and taken out: in the shade the wall is so dark, 10, 23, 42 of 255, that it changed by 1 to 4 grey levels. From 20 m a joint is a third of a pixel. Paint does not help that wall. It needs something built on it or planted before it.

## Credits

The pieces in exhibits/props list their source, author and licence in props.json. The scans are listed in mats/scans/README.md. The shop floor of the walk uses [Garage Floor by Jenelle van Heerden](https://polyhaven.com/a/garage_floor), the painted blocks [Concrete Block Wall by Charlotte Baglioni](https://polyhaven.com/a/concrete_block_wall), both CC0. The buildings are original.

## Older tools

`render/full.py`, `render/guides.py` and `render/oidn/denoise.sh` made flat stills before the look-around pictures. They still make the two reflection pictures of the walk: `blender -b -t 7 --factory-startup -P render/full.py -- 542 3 hall-probe salon-probe`, then `bash render/oidn/denoise.sh render/hall-probe.jpg mats/hall-probe.jpg`, and the same for salon-probe.

## Sectional doors

Use Campus map → Bay doors to stand at the first opening. O or the labelled door control operates the nearby door from either side. A visitor in the threshold prevents closure. The WebGL view shares two instance buffers per hall. Offline exports set staticDoors and bake the seven sections per door in their default raised position. Door panels and glass use the same rail geometry in both versions.
