# How the pieces in exhibits/props are made

These scripts ran outside the site. Nothing here is loaded by the campus. The node ones need `npm install @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer sharp`, the Python ones Pillow and numpy, cards.py also Blender as a Python module (`pip install bpy`).

- `pack.mjs <models> <out>`: packs furniture and plants. It reads a model, brings it down to the triangles named in its list and writes one .bin with the shape, one WebP for each picture and the entry in props.json with author, source and licence. `writePack` in it is what the other scripts call.
- `packtrees.mjs <shapes> <ez-tree pictures> <out>`: packs the trees that ez-tree grew (MIT, see EZ-TREE-LICENSE.txt), with bark and leaves.
- `blossom.py`, `dogwood.py`: draw the leaf card of the cherry (five notched petals) and of the dogwood (four bracts).
- `far.mjs <exhibits/props>`: gives every piece its light twin for when it stands far away.
- `cards.py <the clone> <out>`: photographs every tree from two sides and from above for the woods on the hills.
- `leather.py <the sofa's pictures as downloaded> <exhibits/props>`: dyes the black sofa a saddle brown. In the shade of the Commons black leather showed no fold and no button.
