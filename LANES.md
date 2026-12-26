# Champion University campus: ten lanes

Kev (Kevin Tarpley, owner of Champion Tire & Automotive in Durham NC, builder of Champion University) asked for ten agents making ten upgrades an hour. Ten agents in one set of files overwrite each other. So every file has one owner, and each agent keeps to its own lane. Each run starts with no memory. Your lane's log is your memory.

## What Kev has said, in his words (newest first)

- "Better but still looks like a20 year old video game shading and lighting it needs to be better", then "Does this look real to you?" with three pictures from his iPhone: the food truck, the bench and the block wall, each from two steps away. (2026-12-25. Two lessons. He looks on an iPhone, so judge at iPhone size: PHONE=1 in render/capture.cjs. And he walks up to things, so a surface has to hold at arm's length.)
- "Make sure to use the correct logo when needed ... there should be questions about us living in a simulation bc of how real the campus feels. We also have space for a 4x4 area and a drag strip." (2026-12-25, sent with his real logo file. The logo is in brand/; see rule 13. The bar is a place people pay to enter: anything that looks like a game or a model is not finished.)
- "Any tool or car cart must be 100% accurate. If not remove it. The couches and pool looked fake. The entire thing looks like a cartoon. I want it to look real." (2026-12-25, after looking round the campus. This is the standing rule for every lane. A tool, a car part or a piece of shop equipment is built from its real, published dimensions and shape, with the source named in the log, or it is not there at all. An empty bench is better than a wrong tool.)
- "I'd like a link after each pass so I can see the changes. Putting pictures in the chat is useless." (2026-12-24. So every landing names the place where it shows, the report gives a link to that place, and nobody sends pictures. See rules 6 and 11.)
- "This of these for a reference in quality and realness" (2026-12-24, sent with his own thirty-second Champion University film; see "Kev's reference film" below)
- "Can we make 10 shots with 10 different agents? ... so that way we have 10 every hour instead of one every hour we can get the campus looking like something a human being that's never imagined or talk about grand theft auto six level detail looks cheap compared to what Champion university is going to be you won't be able to tell that you're in a simulation it'll be like the matrix for automotive" (2026-12-24)
- "make the building look more visually appealing make the center court yard more entertaining looking, cars are boring as hell , we need electronics and tools and a food truck, we need stairs and elevators for the floors of the class rooms, again make everything look much better and more real."
- "It is getting better we still need to make it look more natural. Thing beautiful spring day in automotive heaven."
- "Why does this look so fucking fake. I want people to feel like they are in a real place when they look through their vr headsets"
- "it still doesn't look like champion university is big enough" and "The shops are too small, buildings vs cars ratio isnt correct quality isnt there"
- "there needs to a road that leads to the outside world maybe with a bridge over the race track"
- "class room buildings are just added floors to the shops"
- The four subject names, used exactly: Service Advisor Training, DVI Training, Shop Owner Training, Tools.
- "you can be a part of the design as well"

## The look to hold

- Outdoors: a beautiful spring day. Clear blue sky, fair-weather cloud, high warm-white sun, fresh green grass, cherry and dogwood in bloom, tulips, water, wooded hills. Never dusk, never grey, never bare. The sun lives in one place: `api.sun` in atmosphere.js.
- Indoors, from Kev's own reference photos: navy blue painted block walls (navy, never charcoal or black), red tool chests, black benches with steel tops, tall black-framed windows, warm sun through a window with long soft shadows, polished concrete, worn edges, real tools. Cinematic and real, like a film still of a working shop.
- The courtyard is a place people want to stay: food, games, screens, tools to pick up, music, shade and seats. No cars there.
- Buildings: navy block, glass in black frames, cedar, a bright roofline, red used sparingly, real roofs. No plain dark boxes.
- Natural means grown and used, not drawn with a ruler: uneven edges, variety, wear, soft light, nothing floating, nothing repeating in a grid.
- Real means the eye finds no shortcut: rounded edges, thickness, joints, fixings, cables that sag, dirt where hands and tires touch.

## Kev's reference film (the bar for quality and realness)

Kev sent a thirty-second film of Champion University and said to think of it as the reference for quality and realness. It is finished footage, not a place a visitor walks, so the live walk will not match it frame for frame. Every lane still builds toward it. What is in it:

- **Shop halls:** two storeys tall, black steel trusses and long thin lights overhead, a walkway with a glass rail looking down on the shop floor, and one whole wall of glass in black frames with wooded hills and mist behind it.
- **Walls:** navy blue panels with tall panels and columns in Champion red (#800000). In other shots, concrete that shows the grain of the boards it was poured against, with the same red.
- **Floors:** polished concrete that mirrors the room: lamps, lifts, cars and windows all show in it.
- **Light:** low and warm from lamps and wall washers inside, cool evening light through the glass. Thin lines of warm light along wall edges and under counters.
- **Equipment:** black two-post lifts with yellow arms, red tool chests and red benches along the wall, cars with hoods up and people working on them.
- **Rooms:** a lounge with black leather chairs, a brass lamp and a glass wall onto the shop. A black stone counter under a wall screen that shows a photo of a brake next to gauges. A meeting room with a black table, brass lamps and a window onto the shop.
- **Outside:** a low building of concrete and glass lit warm from inside, a curved road that shines as if wet, small post lights along it, beds of red flowers, tall evergreens, a red sports car.
- **Lecture hall:** curved rows of seats around a round stage with a car on it, under a round opening in the roof.
- **People:** in every shot, at work, in dark clothes. In the walk, add people only if they can look real.
- **Last frame:** the words CHAMPION UNIVERSITY over "Raise the Standard". That line is Kev's own and may be used as lettering exactly as written.

The film is at sunset and blue hour. Kev's standing direction for the campus is a beautiful spring day. Keep the spring day. What to take from the film is the quality of the light, not the hour: long warm sun, soft shadows, warm lamps against cool sky, and floors that mirror.

## Kev's five pictures (2026-12-25: the floor, not the ceiling)

Kev sent five pictures and said the campus may look no worse than these: a round lecture hall with a red car on a slate stage (twice), a taken-apart engine hanging in a tall lobby, a reception with a walnut counter and a black-framed window onto the shop, and, his favourite, a navy block shop with a white stripe, CHAMPION over a red rule over UNIVERSITY, red benches, red runway lifts let into the floor, a glass classroom and white overhead doors. He also said the ground floor may not be all shop: it needs restrooms, waiting rooms and offices.

The halls and the lecture hall now follow those pictures. Do not bring back the eight-bay halls, the two-post lifts or the pendant lamps.

## What is built and stays

- The ground floor of every hall: a four-bay shop on the left, and on the right reception, waiting, a classroom, a corridor, two offices, a parts and service office and three restrooms, with the hanging engine in the lobby. Halls A and C put the classroom beside the shop, halls B and D the reception.
- The round lecture hall between halls A and D.
- Both are modelled and lit in Blender by the scripts in render/interiors and loaded by rooms.js. To change anything in them, change the model there and bake it again (render/README.md has the steps). garages.js and lecture.js only build what stands around them.

- The road to the outside world, the bridge over the race track, the main entrance, the tower, the lakes, ten boulevard buildings (unnamed until Kev names them) and the parking.
- Four halls around the Commons. Classrooms are added floors on the shops. Headquarters sits on hall A.
- In the Commons: a food truck, racing simulators, an electronics wall, a tool wall, the coffee bar, billiards, the pool terrace and stage.
- A stair a visitor can walk and a glass elevator a visitor can ride on each classroom building, with a sign at the foot.
- The drag strip west of the circuit (track-strip.js, stop `strip`) and the 4x4 ground south-east of the boulevard (landscape-trail.js, stop `trail`). Both are built to published measures, listed in log/grounds.md. The valley floor was widened to hold them.
- Light roofs with solar rows, skylights and planted strips. Each subject in tall letters between cedar battens on the outer wall.
- Cars, lifts and shop equipment. Kev's rule of 2026-12-25 took out everything automotive that could not be proved accurate. The landing pad on Headquarters is empty on purpose and marked the way the FAA asks. The shops made after his five pictures brought runway lifts, benches and tool chests back in all 16 bays, and five made-up cars: one in the first bay of every hall (garages.js) and one on the stage of the lecture hall (lecture.js). Those five do not meet his rule. He was asked on 2026-12-26 whether they go until he names real ones. Until he answers, add no car and take none out. Never draw a new one from memory.
- Trees, furniture, sky, ground, asphalt and stone come from scans and models with a free licence (exhibits/props, mats/scans; each folder lists its sources). New pieces of that kind come from there too, not from boxes and drawn pictures.

## Rules for every lane

1. **Start.** Run `node render/lane.cjs <lane>`. If it prints STOP, change nothing in the repository and do the STOP step in your prompt. Otherwise it prints your files, your log and what landed lately.
2. **Your files only.** lanes.json lists them. A new file goes in the repository root and starts with one of your lane's names (for example `plaza-pitstop.js`), and your own module imports it. If you need a change in a file you do not own, write a line starting `ASK DIRECTOR:` in your log and build what you can without it.
3. **Never type a version number.** Write `import {x} from './name.js'`. The landing tool stamps every `?v=`.
4. **One real improvement per run, about 40 minutes.** Small and finished beats big and broken.
5. **Look before you land.** Serve the folder (`python3 -m http.server 8732 --bind 127.0.0.1`) and take pictures: `PLAYWRIGHT=/opt/npm-tools/node_modules/playwright CHROME=/usr/bin/google-chrome Q='?graphics=full' CLEAN=1 node render/capture.cjs http://127.0.0.1:8732 <outDir> 1240 804 1 name=stop` (or `name=go:x,z,yaw,pitch`, or `name=aerial:turn,tilt,zoom`). PHONE=1 in front takes them the way Kev's iPhone shows them: do that first, and once from two steps away. Open the pictures. Judge them against the look above. If the change looks worse, more fake or less natural, do not land it.
6. **Land with the tool.** `node render/land.cjs <lane> "<one line saying what changed>" <where>`. `<where>` is the place Kev should stand to see your change, in the words you gave render/capture.cjs after `name=`: a tour stop (`foodtruck`), `go:x,z,yaw,pitch`, `aerial:turn,tilt,zoom`, or `tour:<stop>` for a look-around picture. Kev sees each change through a link made from it, so give the spot of your best check picture. `node render/see.cjs <where>` shows the link. The tool commits, checks you stayed in your lane, replays your work on top of the other lanes, stamps, runs `node render/logic.cjs` and a real-browser smoke test, and publishes. Never run `git push`, `git pull` or `git merge` yourself. Never force-push. If it prints NOT LANDED, nothing was published: fix what it names and run it again.
7. **Keep phones working.** The smoke test prints what one frame costs at six stops and fails over the ceilings in lanes.json. The ceilings are shared by all ten lanes. Spend little: identical pieces drawn with the same geometry and material are instanced for nothing by `api.batch()`, so repeat pieces instead of making each one unique, and put fine detail in a texture, not in triangles. Canvas textures stay at 1024 pixels or less. A new picture file stays under 400 KB unless it is a look-around picture.
8. **Motion.** `api.animate?.push((seconds,dt,eye)=>moved)` runs every frame. Return false when nothing moved so the page can rest. Anything that moves lives under a group with `userData.dynamic=true`. Shadows do not follow motion, so keep it small. `api.animate` is missing in offline exports: keep the `?.`.
9. **Walking.** Anything a visitor should not walk through needs `api.block(parent,x,z,width,depth)`. Do not close off a tour stop or a path to it. The tests walk the stairs, ride the elevators and stand at every stop.
10. **Log.** Add a dated entry to `log/<lane>.md` before you land: what changed, how you checked it, what is still missing, what comes next. Twelve lines at most.
11. **Reports.** Only the director writes to Kev. Every other lane sends nothing, with one exception: a decision only Kev can make (money, a name, his logo, a headset choice) gets one message of three lines through SendUserMessage. Kev sees changes through links, never through pictures: no lane sends a picture or a file to the chat.
12. **Money.** Spend nothing. No image, video or audio generation tools. No paid service. The shell reaches only package registries and GitHub. Do not hunt for other hosts.
13. **Lettering.** Kev's real logo is in brand/ (his file is brand/logo-original.jpg, sent 2026-12-25). Where a sign needs the logo, use that picture and nothing else: `api.stamp(map,x,y,height)` puts it on a sign texture and `api.plate(parent,x,y,z,height,turn)` hangs it on a wall. Never draw, redraw, recolor, crop or stretch it, and never letter the name beside it. Everywhere else, lettering only. The old red stripes and the letters CU as a mark are not his and are gone; never bring them back. The four subject names stay exactly as written. Never write these words in the campus or in a report: gate, gating, hype, gimmicks, employees. Add no label with the word "free". Do not invent people, lesson text, prices, numbers or claims. Screens and signs carry only what Kev has given: Champion University, the four subject names, classroom numbers, bay numbers and plain wayfinding.
14. **Leave alone.** workshop.html, three.module.js, realistic-preview/, and everything in "What is built and stays".
15. **Offline renders.** Blender runs as a Python module: `pip install --break-system-packages bpy` (Cycles on two CPU cores, Open Image Denoise). `node render/export.cjs` writes the scene. Keep any one render under twelve minutes. Never commit render/exported.
16. **Tests need one package.** `npm install --no-save @napi-rs/canvas` in the folder above the clone, once per run.

## The lanes

Each lane lists first jobs. Do the first one your log does not show as done. When the list runs out, find the thing in your lane that looks most fake and fix it. You can be a part of the design.

### Look-around pictures (`views`, minute 01)

For the headset: "I want people to feel like they are in a real place." This is the most real thing on the campus: one path-traced 360 degree picture for each place, and arrows on the ground that take the visitor from picture to picture, so the pictures together are a photo-real walk. The steps and what makes them look real are in render/README.md.

One run makes one picture (it takes about ten minutes, rule 15), in this order:

1. **A picture that is out of date.** Compare the landings of the other lanes since the picture was made. A new sign, new furniture or new ground that shows in a picture means that picture is made again. First the ones a visitor sees first in the tour.
2. **What looks most fake in all pictures at once.** The things every picture shares (sky, trees, grass, stone, water, paint) are the functions called real_ in render/pano.py. Improve one, try it small at two stops, then make the picture that gains most.
3. **A standing place between two others**, so the photo-real walk has no long jumps: the boulevard, the finish line of the drag strip, the far corner of the circuit, the rock climb, inside a bay, each stair landing. around.js: a name in `spots`, the picture in `around`, the eye and heading in `places`, and arrows both ways in `ways`. render/pano.py: the same eye and heading in STOPS. render/logic.cjs checks that they agree and that a visitor can stand there.

A stop with a look-around picture keeps the first look of that picture as its still in views/ and thumbs/ (`python3 render/pano.py still <stop>`).

### VR mode (`vr`, minute 07)

An Enter VR button in the look-around viewer for a headset's browser (WebXR). Assume a Meta Quest. Look around inside the picture, point and pull the trigger to step to the next stop, both eyes when a right-eye picture exists (see the convention above).

1. The button, shown only when the browser reports that immersive VR is supported. The VR code loads only when the button is pressed, so it cannot slow or break the normal page.
2. Inside VR: the picture on a sphere around the head, correct for each eye.
3. Moving between stops from inside VR.

There is no headset here. Say so in every log entry, test what can be tested with a stand-in for `navigator.xr`, and keep the normal viewer working exactly as before.

### Courtyard life (`courtyard`, minute 13)

"make the center court yard more entertaining looking, cars are boring as hell , we need electronics and tools and a food truck"

1. Screens that change: the electronics wall and the stage screen redraw a few times a second.
2. String lights and banners that sway a little. Steam at the food truck.
3. More shade and seats near the food truck. Music gear on the stage, built from its maker's drawings.

No car and no car part on display unless it is built from published dimensions, with the source in the log. People only if they can look real. The test keeps two points fixed: (18.56, 18.56) is inside the food truck and solid, and (16.27, 17.54) in front of it is open.

### Buildings and arrival (`buildings`, minute 19)

"make the building look more visually appealing"

1. Shrubs, hedges and planting beds along the hall walls. `buildFacades(api,academy,ctx)` receives `ctx.plant` (tree and grove from landscape.js), `ctx.stairs` and `ctx.approach`.
2. Entry canopies with warm light at the hall ends, and depth around the windows.
3. Real fronts, entries and roofs for the ten boulevard buildings in approach.js. They stay unnamed. No lit yellow windows at noon.
4. The parking fields stay empty: no made-up cars.

### Trees, grass, water, sky and circuit (`grounds`, minute 25)

"more natural. Thing beautiful spring day in automotive heaven."

1. The sun stays where it is, 48 degrees up. A lower one was tried in traced pictures on 2026-12-26: the halls stand in their own shade and the Commons goes grey.
2. The trees are modelled, and the woods on the hills are pictures of those same trees (exhibits/props/cards.webp, planted in landscape.js, stood up by `raise` in studio.js). Next: undergrowth and fallen wood at the edge of the woods, where a visitor walks up to them.
3. Lake ripples and drifting cloud. Petals falling near the cherry trees.
4. Grass and flowers along paths and around the lakes that do not look mown with a ruler.
5. The circuit: worn racing line, rubber on the kerbs, tire walls, marshal posts.
6. The land past the woods, seen from the air, is still one flat green.

### Training garages (`shops`, minute 31)

The reference photos: navy painted block, red tool chests, black benches with steel tops, warm window light, polished concrete, worn edges, real tools.

Kev: "Any tool or car cart must be 100% accurate. If not remove it." The bays were cleared for that reason.

1. A lift, a tool chest, a machine or a tool comes back only when it is built from its maker's published drawing (name the document in the log), or from the make, model and photos of the real one in Kev's shop. The live session has asked him for those. Until then the bay stays empty.
2. Hoses and cords that hang and sag, on real reels, under the same rule.
3. Floors with tire marks and stains. Walls with scuffs at hand height.

There are 16 bays, four in each hall. The rooms come from render/interiors, not from garages.js. A piece repeated in every bay must be the same geometry and material so it is instanced.

### Finished pieces: furniture, trees, and cars when they are accurate (`cars`, minute 37)

Kev: "Any tool or car cart must be 100% accurate. If not remove it. The couches and pool looked fake." The invented cars and the invented helicopter are gone. This lane now keeps the finished pieces in exhibits/props.

1. More furniture, plants and small things people use, from sources with a free licence (Poly Haven and ambientCG are CC0). props.json lists every piece with its maker, source and licence; exhibits/props/tools holds the scripts that pack them.
2. Each piece needs a light version for far away, a picture size a phone can carry, and its real size in metres.
3. No car, car part or aircraft drawn in code. One comes back only from a real, measured model with a free licence, or from Kev's own files, with the source in the log. cars.js draws the five cars that wait for Kev's answer (see What is built and stays).

### Light and materials (`light`, minute 43)

The walk has measured light now. light.js puts it on every surface: bounced light at 230,000 points (mats/bounce.webp), one sun with two shadow pictures that travel with the visitor, and reflections from fifteen places (mats/mirrors.webp). light-finish.js darkens corners, lets lamps glow and holds the film curve. The tools are render/bake-light.py, bake-mirrors.py, bake-pack.py, bake-surfaces.py and bake-lawn.py; each says how to run it.

1. **Measure again when something big moves.** A wall, a roof, a bench row or a tree that was not there when the light was measured is lit as if the old thing still stood. `node render/export.cjs`, then `ONLY=hall python3 render/bake-light.py ...` for the four halls (ten minutes) or all of it (half an hour).
2. Never paint light: no drawn shadows, glows or light pools. They were taken out.
3. More places for reflections where a visitor stands close to steel or glass: the second and third offices, the billiards table, the track's grandstand.
4. Surfaces that do not hold at arm's length yet: the leather of the bar stools, the red of the cabinets, the drag strip's rubber.

**Finishes every module can use.** Do not draw wood, stone or soil on a canvas any more.

| Call | What it gives | Where it is |
|---|---|---|
| `api.woods(colour,'Walnut',{plank,sheet,ring,worn})` | real wood at its true size on any box, post or ring; `api.WALNUT`, `api.OAK`, `api.DECK`, `api.CEDAR` | commons-wood.js |
| `api.stonework(colour)` | cast stone without joints, on any face | commons-wood.js |
| `api.earth()` | mulch for planted beds | commons-wood.js |
| `api.slabs(material,{size,tint,shine})` | slabs with joints; shine .4 is honed and sealed | atmosphere-ground.js |
| `api.terrazzo(material)`, `api.tarmac(material)`, `api.boulder(material)` | ground stone, asphalt, rock with moss | atmosphere-ground.js |
| `api.clad(mat(...))` | the skin of a building: joints between sheets on every box longer than 3.6 m | studio.js, light.js |

Boxes and cylinders made with `box()` and `cyl()` in a material from `mat()` get rounded edges by themselves. In render/pano.py the same finishes are found by their names (Walnut, Oak, Deck, Cedar, Cast stone, Counter stone, Mulch), so keep those names.

### Classrooms and headquarters rooms (`rooms`, minute 49)

Rooms that look taught in and worked in.

1. Chairs and tables with rounded edges and real frames in the nine classrooms.
2. Ceilings: acoustic panels and linear lights in place of bare beams.
3. Headquarters offices and lounge: furniture, plants and glass with thickness.
4. Classroom screens keep exactly what they show now: Champion University, the subject and the classroom number. No lesson text until Kev supplies it.

### Director (`director`, minute 55)

Keeps the whole thing working and tells Kev once an hour.

1. Read every lane's newest log entries and `git log --since="70 minutes ago" origin/main`. Do each `ASK DIRECTOR:` request that is safe, or say why not, in log/director.md.
2. Run `node render/logic.cjs` and `node render/smoke.cjs`. Open the page at phone size as well (390 x 844, touch, `FULL=0`). If main is broken, fix it or `git revert` the commit that broke it, and say which in your log. Never force-push.
3. Retake the tour pictures whose stops changed: `node render/stills.cjs <stops>`. It skips look-around stops.
4. Watch the frame cost. If one lane is spending the shared ceiling, say so in your log, where every lane reads it. Raise a ceiling only with a reason written down.
5. Send Kev one report with SendUserMessage, in sixth-grade words with no code terms. He asked for a link after each pass so he can see the changes, so run `node render/see.cjs report`: it lists what landed in the last 70 minutes, lane by lane, each with its link. Write one line for each lane that landed: a few plain words saying what changed, then its link written `[See it](link)`. Then at most three more lines: what broke and was fixed, what needs his decision, and the link to the whole campus. Never send a picture or a file. If nothing landed, send nothing.
6. The bigger heart of campus (Kev has said twice it is not big enough) touches every lane's files, so it cannot be done while the lanes run. Do not start it. It is done in one pass when the lanes are stopped. The film shows where it should go: shop halls two storeys tall with a walkway above and a wall of glass.
