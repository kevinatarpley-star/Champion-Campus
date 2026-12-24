# Courtyard life: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- plaza.js builds four stations at 24.8 m from the centre on the diagonals: food truck (south-east), electronics wall (north-east), tool wall (north-west), racing simulators (south-west). Each station is a group turned so its own +Z faces the turntable. Its `spots` list feeds four tour stops, and the tests look for the four names as written.
- A turned group makes a wide collision box, so the stations use many small `block` calls.
- commons.js holds the canopy, the turntable car and four gallery cars. hangout.js holds the lounge, coffee bar and billiards. pavilion.js holds the pool terrace and stage.
- Nothing in the Commons moves yet except the turntable. `api.animate` is new and unused.
