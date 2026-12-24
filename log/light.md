# Light and materials: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- reflections.js changes every standard material that exists when it runs: two 360 degree reflection pictures (mats/hall-probe.jpg for the halls, mats/salon-probe.jpg for the Commons) and warm lamp washes inside the halls and on the classroom floors. Modules built after it (approach.js, facades.js) use the plain sky reflection.
- Both reflection pictures are old: they show strip lights that are gone and a dusk sky. render/README.md, step 4 under "Rebuilding", says how they were made.
- Phones run without real-time shadows and without the sky reflection. Whatever this lane adds must still look right there.
