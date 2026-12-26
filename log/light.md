# Light and materials: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- reflections.js changes every standard material that exists when it runs: two 360 degree reflection pictures (mats/hall-probe.jpg for the halls, mats/salon-probe.jpg for the Commons) and warm lamp washes inside the halls and on the classroom floors. Modules built after it (approach.js, facades.js) use the plain sky reflection.
- Both reflection pictures are old: they show strip lights that are gone and a dusk sky. render/README.md, step 4 under "Rebuilding", says how they were made.
- Phones run without real-time shadows and without the sky reflection. Whatever this lane adds must still look right there.

## 2026-12-25 18:15 · Ground that keeps its own shader on low graphics
- recovery.js: a material marked userData.whole keeps its own shader when graphics are cut back. Only the 4x4 ground uses it. Done live with Kev.

## 2026-12-25 18:42 · Scans for the look-around pictures
- mats/scans/: a photographed sky, asphalt, forest floor, pool tiles, concrete and rock, all CC0, listed with their sources in mats/scans/README.md. Only render/pano.py reads them, no page loads them. mats/scans/sky.exr would also make a real sky for the walk: it is the sky of every new picture, and its sun stands 48 degrees up.

## 2026-12-25 19:26 · The photographed sky for the walk
- mats/sky.jpg (118 KB): the upper half of mats/scans/sky.exr, turned so its sun stands where the campus sun stands, with the same film curve as the look-around pictures.

## 2026-12-25 20:35 · Job 1 done: floors mirror the room as it is now
- Done live with Kev. Both reflection pictures still showed the old red lifts, a display car, orange sofas and strip lights that are gone, on every shiny floor of the halls and the Commons. They are made again from the walk as it stands: the hall from bay 2, the lounge from beside the oak. 1024 x 512 (they were 542 x 271), 126 and 151 KB.
- New tool render/bake-probes.cjs makes both in under two minutes, no Blender: 70 views from each place, laid into one all-round picture, with the old reflections kept out. RUN IT AGAIN whenever a hall, the lounge or the sky changes, or floors will show what is no longer there.
- Checked in pictures at the garage stop, bay 2, a side wall and the lounge: the back windows and the hanging lamps stand in the hall floor, the dome and its lettering in the lounge floor. Not checked: a real phone or a headset.

## 2026-12-25 21:09 · Champion Circuit for the simulator screens
- mats/circuit.webp (86 KB): three views side by side of Champion Circuit from the front row of the grid, 42.1 by 24.4 degrees each and 43 degrees apart, traced by render/pano.py (the pose circuit).

## 2026-12-25 22:31 · Rooms are lit like rooms
- Done live with Kev ("the entire thing looks like a cartoon, I want it to look real").
- reflections.js: every surface took its soft light from blue sky above and green grass below, indoors too. That made the navy block royal blue, the ceilings olive and the gray carpet blue. `indoors(fragment,lamps)` turns that light neutral and a little warm inside the four halls (all floors), and under canopies in the Commons it comes up off pale paving.
- The second office floor of Headquarters now gets the warm lamp light the other floors had.

## 2026-12-25 22:55 · The dome no longer shows as dots on wood and satin paint
- Done live with Kev ("the entire thing looks like a cartoon, I want it to look real").
- reflections.js: the small picture of the dome was mirrored almost sharp on benches, counters and the lounge floor, so its lamps and letters came out as rows of dots. The rougher the surface, the softer it is now.

## 2026-12-25 00:51 · Measured light: the tools, the pictures and the shader
- Done live with Kev ("still looks like a20 year old video game shading and lighting it needs to be better", "Does this look real to you?").
- light.js: every surface reads bounced light measured in the traced scene of the look-around pictures (Cycles) at 230,000 points, six directions each: mats/bounce.webp, 310 KB. One sun of the same strength ratio, two shadow pictures that travel with the visitor, softer the farther a shadow falls. Reflections come from fourteen traced pictures (mats/mirrors.webp, 217 KB), followed to the wall they meet.
- light-finish.js: drawn in light values first, then corners darkened (12 looks a pixel, 7 on phones), lamps that glow, the film curve, a trace of grain. Signs, screens and Kev's logo keep their exact colours. Falls back by itself on a driver that cannot do it.
- mats: block-paint (painted block, 1.3 mm a dot), stone-face, terrazzo, lawn (real modelled blades from above). render/bake-*.py make all of it.
- Checked beside the traced pictures at fourteen stops: tones within a few steps at each of them. Not checked on a real phone.

## 2026-12-25 01:09 · Old reflection pictures and block pictures deleted
- Nothing loads hall-probe, salon-probe, painted-block or block-height any more.

## 2026-12-26 02:11 · Edges that are not razors, lamps over the bar, a scan of walnut
- Done live with Kev ("Does this look real to you?"): the campus has to hold from arm's length on his iPhone.
- light.js: boxes and cylinders are bent round over their last 3 mm, so an edge catches the light (studio.js marks the corners, materials from mat() ask for it with the define PIECE). It costs nothing farther off, where 3 mm is less than a dot.
- The four lamps over the coffee bar and the three over the billiards table light what hangs under them. Their places are written in light.js: if hangout.js moves the bar or the table, change both.
- Metal keeps an even shine: the faint wear made dark steel blotchy from below.
- mats/wood.webp (270 KB) with render/bake-wood.py: one walnut scan, only its light and dark, for every wood on the campus.

## 2026-12-26 02:38 · Glass that mirrors in full, joints in the cladding, light through leaves
- Done live with Kev ("Does this look real to you?").
- light.js, realGlass in light-finish.js: a pane used to show a quarter of what it mirrors, so a wall of windows looked like gauze. Now what lies behind is dimmed and the mirror image is added whole, by the angle you look at it.
- CLAD (clad() in studio.js): boxes longer than 3.6 m get a 12 mm joint every eight feet, and the sheets hang a hair out of line, so the sky breaks at each joint.
- CROWN: leaves and petals let a part of the sun through to what hangs behind them. The dark patches in the blossom are gone.
- The film step darkens the corners of the picture by half as much as before.
- mats/scans/clay.webp (209 KB) for the 4x4 ground, dyed from a scan by render/bake-clay.py. The reflection pictures may now be of any size: 1024 by 512 is next.

## 2026-12-26 03:51 · Sharper reflections, one more for the coffee bar, the halls measured again
- Done live with Kev ("Does this look real to you?").
- mats/mirrors.webp: fifteen pictures of 1024 by 512 (they were fourteen of 512 by 256), so a windscreen or a shop window mirrors shapes instead of blur. The new one stands at the coffee bar.
- mats/bounce.webp: the four halls measured again with the light floors of the classrooms.
- Lamp light is taken out of a room by a little more than half, as a camera does.

## 2026-12-26 04:52 · The glass of the halls mirrors the Commons
- Done live with Kev ("Does this look real to you?").
- light.js: mirrorCommons() is a function of its own, and mirrorCode hands it to rooms.js, whose rooms have a shader of their own.
