# Training garages: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- garages.js builds the four halls with eight bays each: 32 lifts, benches, tool chests, windows, bay numbers. doors.js draws the sectional doors from two instance buffers per hall. shop-finish.js loads the block and floor maps (block tint 0x1f3862). engine.js is the V8 exhibit.
- The lifts move and the tests drive all 32 doors, so keep `lifts`, the door openings and the bay spacing.
- Equipment is made of boxes and plain cylinders. Floors have no tire marks. That is the work.
