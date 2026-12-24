# Cars and the helicopter: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- cars.js builds four car shapes in code (fastback, finned coupe, roadster, stepside pickup) through `api.car(parent,x,y,z,turn,variant,colour)`, each with a lighter far-away version that shares its vertex buffers. vehicle-surfaces.js holds paint, glass and chrome. helicopter.js is the helicopter on the headquarters roof. exhibits/ holds the V8 model.
- The tests check every car part: complete triangles, valid indices, mapped texture coordinates. A visitor can sit in the gallery cars, so the cabin and the seat position matter.
- The 355 parked cars on the boulevard are separate simple shapes in approach.js (the buildings lane).
