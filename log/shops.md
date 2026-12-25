# Training garages: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- garages.js builds the four halls with eight bays each: 32 lifts, benches, tool chests, windows, bay numbers. doors.js draws the sectional doors from two instance buffers per hall. shop-finish.js loads the block and floor maps (block tint 0x1f3862). engine.js is the V8 exhibit.
- The lifts move and the tests drive all 32 doors, so keep `lifts`, the door openings and the bay spacing.
- Equipment is made of boxes and plain cylinders. Floors have no tire marks. That is the work.

## 2026-12-25 16:43 · The bays are cleared of everything that was not accurate
- Done live with Kev, who said: any tool or car part must be 100% accurate, if not remove it; the couches and pool looked fake; the entire thing looks like a cartoon.
- Gone from all 32 bays: lifts, cars on lifts, hoses and impact guns, oil drains, tire machines and balancers, tires, diagnostic carts, jacks, cans, cases, the wrenches on the rail and the made-up scope pictures. engine.js (the V8 made by an image generator) is deleted. The benches are rebuilt with steel tops, dark cabinets and deep red drawers.
- A lift comes back when we have real measurements. Rotary's documents (SPOA10-AV cut sheet, IN20384P manual, SPO10 cut sheet, read today) give heights, widths, drive-through and arm reach, but not the column section, the base plate thickness or the pad size.
