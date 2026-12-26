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
