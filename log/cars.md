# Cars and the helicopter: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- cars.js builds four car shapes in code (fastback, finned coupe, roadster, stepside pickup) through `api.car(parent,x,y,z,turn,variant,colour)`, each with a lighter far-away version that shares its vertex buffers. vehicle-surfaces.js holds paint, glass and chrome. helicopter.js is the helicopter on the headquarters roof. exhibits/ holds the V8 model.
- The tests check every car part: complete triangles, valid indices, mapped texture coordinates. A visitor can sit in the gallery cars, so the cabin and the seat position matter.
- The 355 parked cars on the boulevard are separate simple shapes in approach.js (the buildings lane).

## 2026-12-25 16:30 · Finished furniture, plants and trees for every lane (exhibits/props)
- Done live with Kev, who said: any tool or car part must be 100% accurate, if not remove it; the couches and pool looked fake; the entire thing looks like a cartoon.
- 23 finished pieces with photographed surfaces: sofas, armchairs, lounge chairs, chairs, tables, plants and seven trees. exhibits/props/props.json lists each with its size, author, source and licence. Furniture and plants: Poly Haven, CC0 1.0, by way of the npm package fitout-assets 1.2.0. Trees: shapes made with ez-tree 1.1.0 (MIT, licence file beside them) and its bark and leaf photographs.
- A module stands one up with api.prop(parent,name,x,y,z,turn,scale,zone). At turn 0 a seat faces -z. No car goes back on the campus until it is accurate to the real one.

## 2026-12-25 16:55 · A lighter twin of every piece for when it stands far away
- Done live with Kev, who said: any tool or car part must be 100% accurate, if not remove it; the couches and pool looked fake; the entire thing looks like a cartoon.
- Every .bin in exhibits/props now ends with a short index list per part ("far" in props.json): about a quarter of the triangles over the same points. Trees keep every third leaf, grown 1.62 times when the walk loads them.

## 2026-12-25 17:32 · Real blossom on the cherry trees
- Done live with Kev ("the entire thing looks like a cartoon"). exhibits/props/cherry-1-color.webp was a twig of round leaves tinted pink. It is now a spray of five-petal cherry blossom, drawn petal by petal, about 5 cm to a flower on the tree.

## 2026-12-25 19:24 · Flowering dogwood
- Done live with Kev ("the entire thing looks like a cartoon, I want it to look real").
- exhibits/props: `dogwood` is the cherry's branches with a spray of dogwood on every twig: four broad white bracts round a green and yellow button, drawn for this. Flowering dogwood is North Carolina's state flower. `tint` in props.json warms a crown a little.

## 2026-12-25 19:39 · The last files of the made-up engine are gone
- Kev: any tool or car part must be 100% accurate, if not remove it. The V8 left the walk this afternoon. Its shape, its pictures and the script that packed it are deleted now.

## 2026-12-25 22:12 · Pictures of the modelled trees, for the woods on the hills
- Done live with Kev ("the entire thing looks like a cartoon, I want it to look real").
- exhibits/props/cards.webp (378 KB) and cards.json: each of the seven trees photographed from two sides and from above, in soft light from all round. studio.js stands them up, landscape.js says where.
- exhibits/props/tools holds the scripts that packed every piece so far, and cards.py for these pictures (run once more before landing: same result).

## 2026-12-25 22:17 · The made-up helicopter is deleted
- Kev's rule. Nothing imports helicopter.js any more (the roof is in log/rooms.md).

## 2026-12-26 02:27 · The sofa is saddle brown
- Done live with Kev ("Does this look real to you?"): the campus has to hold from arm's length on his iPhone.
- Black leather was a black hole in the shade. Same sofa, same folds, dyed brown (exhibits/props/tools/leather.py).
