# Training garages: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- garages.js builds the four halls with eight bays each: 32 lifts, benches, tool chests, windows, bay numbers. doors.js draws the sectional doors from two instance buffers per hall. shop-finish.js loads the block and floor maps (block tint 0x1f3862). engine.js is the V8 exhibit.
- The lifts move and the tests drive all 32 doors, so keep `lifts`, the door openings and the bay spacing.
- Equipment is made of boxes and plain cylinders. Floors have no tire marks. That is the work.

## 2026-12-25 · The ground floor and a lecture hall, from Kev's five pictures

- Every hall is now a four-bay shop and nine rooms: reception, waiting, classroom, corridor, two offices, a parts and service office, three restrooms. 16 lifts in place of 32. Each is a flush pair of red runways and still raises and lowers. The first door of each hall stands open, the other three are shut and open on request.
- A taken-apart four-cylinder engine hangs on wires in each lobby.
- A round lecture hall stands between halls A and D, with a car on the stage. The two groves and two small gardens that stood there are gone.
- Light is baked in Blender (render/interiors). rooms.js draws it with reflections taken inside each room.
- logic.cjs now walks to every room of every hall and up the lecture hall aisle, and checks the doors' starting positions.
- Not tried on a real phone or headset. No people in the rooms: nothing built here would pass for real.
- The stairs view now looks into two furnished buildings, so its ceiling went from 450,000 to 480,000 triangles. The Commons, the heaviest view on foot, draws 630,000 of 700,000.
