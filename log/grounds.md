# Trees, grass, water, sky and circuit: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- atmosphere.js: the spring sky, the sun (`api.sun`), fog, the turf texture and a meadow layer. landscape.js: the pear-shaped valley, wooded hills (a painted texture with cutout tree lines), cherry and dogwood trees, gardens, groves. It returns `{tree, grove}` for other modules. track.js: the circuit.
- Trees are crossed leaf cards and look flat up close. Nothing outdoors moves. The lakes are flat colour with reeds.
- The valley floor is big: 355 parked cars and ten buildings stand south of the circuit. Anything planted in numbers must be instanced.

## 2026-12-25 16:44 · Every tree is on a list for the pictures
- landscape.js writes down where each tree stands (api.planted) and names its materials, so render/pano.py can stand real trees in the same places.
