# Director: lane log

## 2026-12-24 · The ten lanes were set up
- New tools: render/lane.cjs (start of a run, lane check), render/land.cjs (safe landing), render/stamp.cjs (version stamps from file contents), render/smoke.cjs (real browser, frame cost against the ceilings in lanes.json), render/stills.cjs (tour pictures).
- Frame cost when the lanes started (triangles / draw calls, desktop settings): commons 553188/655, campus 837775/1587, entrance 846787/1604, garage 280514/220, stairs 362260/334, advisor 329151/548. On phone settings: commons 225248/420, campus 545228/1415, entrance 461094/1265. The ceilings are about a quarter above the desktop numbers.
- Not tested on a real phone or a headset by anyone yet.
- Open with Kev: whether the five Commons cars stay, names for the ten boulevard buildings, his real logo file, which headset he uses.

## 2026-12-24 04:45 · Kev sent a reference film
- Kev sent a thirty-second Champion University film as the reference for quality and realness. LANES.md now describes it for every lane ("Kev's reference film"). The film itself is not in the repository: the repository is public and Kev has not asked for the film to be published.
- New first job for the grounds lane: try a lower, warmer sun on the same spring day. If it lands, retake every tour picture that is not a look-around view.

## 2026-12-24 · A link for every landing, and no pictures in the chat
- Kev: "I'd like a link after each pass so I can see the changes. Putting pictures in the chat is useless."
- A link can now open the walk at one place: `#see=garage` (a tour stop), `#see=go:x,z,yaw,pitch`, `#see=aerial:turn,tilt,zoom`, `#see=toClass:hall,room`, `toFloor`, `toBay`, `toGarage`, `ride`. `#garage` still opens the stop in the tour. A second link opened in the same tab moves the visitor without loading the page again. entry.js reads the link and `see()` in campus.js opens the place.
- `node render/land.cjs <lane> "<what changed>" <where>` keeps the place with the landing. With no place it uses the lane's usual one (`see` in lanes.json). A wrong place is refused before anything is saved.
- `node render/see.cjs report` lists what landed in the last 70 minutes, lane by lane, each with its link. The director's report is built from it: one line per lane, ending `[See it](link)`. `node render/see.cjs <where>` gives one link.
- Checked: node render/logic.cjs (new checks on every place a link can name, and on the words entry.js, campus.js and see.cjs share). render/smoke.cjs now hops between two links in the same tab. By hand in Chromium at 1240 x 804 and at 390 x 844 with touch: fresh loads of a stop link, an exact spot, a classroom, the air view, a tour link, a link with coded characters and two wrong links (those open the campus overview). The landing tool was rehearsed in a scratch copy: with a place, without one, with a wrong one, with work saved by hand, and as director.
- Not checked: a real phone or headset. Links were not opened on the published site before this entry was written.
- Next: the director's stored prompt should repeat step 5 as it now reads. Lanes started before this landed will have no place saved, so their links go to the lane's usual place for one round.

## 2026-12-25 16:30 · The walk loads real pieces, and shows nothing automotive that is not accurate
- Done live with Kev, who said: any tool or car part must be 100% accurate, if not remove it; the couches and pool looked fake; the entire thing looks like a cartoon.
- studio.js: api.prop() and loadProps() (one draw call for each kind in each zone, after the first frame, half-size pictures on phones). campus.js: the V8 exhibit, the pace car and the lift controls are gone, a bay offers the next bay, the lap is seen from a driver's eye height, and the tone is AgX with a print curve in place of ACES. entry.js: the V8 and Driver's seat stops are gone; Classic car gallery is now Courtyard garden and Turntable close-up is The lounge.
- render/logic.cjs still checks any car or lift that stands on the campus in full, and now also that every finished piece is on the list with its files, author, source and licence.

## 2026-12-25 16:56 · The walk draws only the pieces the camera sees, and the smoke test waits for all of them
- Done live with Kev, who said: any tool or car part must be 100% accurate, if not remove it; the couches and pool looked fake; the entire thing looks like a cartoon.
- studio.js: finished pieces are culled one by one, far ones use their lighter twin, and a floor hides the rooms above. Measured with everything loaded: garage 677,362 to 183,854 triangles, stairs 871,051 to 266,943, commons 801,150 to 522,584, advisor 494,857 to 276,859. Trees now show from the air and from the entrance.
- render/smoke.cjs and render/capture.cjs wait until every piece has loaded. Before this the numbers changed from run to run.

## 2026-12-25 17:30 · Kev's real logo is in, and the made-up one is out
- Done live with Kev, who sent his logo file and said: make sure to use the correct logo when needed. Also from him: people should ask whether we live in a simulation because the campus feels so real, and there is space for a 4x4 area and a drag strip.
- brand/ holds his file (logo-original.jpg) and crest.webp, the same picture with only the plain navy round it made see-through. studio.js: stamp() and plate() put it on signs, export.cjs hands it to the offline renders. Rule 13 in LANES.md now says how to use it, and render/logic.cjs fails if the page shows any other mark.
- It stands on the page header, the loading screen, the browser tab and home screen icon, the stage screen, the lectern, the headquarters wall screens and the two entrance pillars. The three red stripes and the CU mark are gone from all of them.
- Checked in pictures at 1240 x 804, 440 x 894 and 844 x 390 with touch: nothing covers it and it covers no button or name.
- FOR THE VIEWS LANE, first after the HOLD ends: pano/pool.jpg still shows the old striped stage screen and the CU lectern, and views/pool.jpg is its first frame. Make that stop again with the Tool wall.

## 2026-12-25 18:20 · The drag strip is a tour stop, far trees keep their leaves, and tour pictures wait for the trees
- Done live with Kev. campus.js, entry.js: the stop `strip`, its place on the map list and the walk to it (details in log/grounds.md). render/logic.cjs tests the stop, the walls, the walk in and the hills round it.
- studio.js: a finished tree far away lost its leaf cover as the leaf picture shrank and stood as bare sticks from the air. Cover is now given back in step with the shrinking.
- render/stills.cjs took its pictures before the finished pieces had loaded. It now waits. campus, entrance, bridge, strip and track are new.

## 2026-12-25 18:15 · The 4x4 ground is a tour stop
- Done live with Kev. campus.js, entry.js: the stop `trail`, its place on the map list and the walk to it (details in log/grounds.md). studio.js: two new zones for finished trees, `strip` and `trail`, drawn on foot only from near by and always from the air. The 4x4 ground is not drawn from the Commons at all. render/logic.cjs walks the whole loop.
- views/trail.jpg and its thumbnail are a plain still, because a new stop needs one. The live views session is making the real picture. No other file in views/ or thumbs/ was touched.

## 2026-12-25 18:41 · The test knows pictures from the air, from the track and the arrows between them
- render/logic.cjs: a look-around picture of the Campus overview hangs in the air and one of Champion Circuit stands on the grid, so those two are checked for that. When around.js lists places and ways (the arrows a visitor walks along from picture to picture), each place must match render/pano.py, each arrow must lead to a picture, and every picture must be reachable from the overview and back.

## 2026-12-25 19:05 · Arrows from picture to picture: a photo-real walk
- Done live with Kev ("the entire thing looks like a cartoon, I want it to look real"). In a look-around picture an arrow on the ground now leads to each place nearby, and a name pin stands at the true spot of a place higher up or lower down. A tap turns the visitor, moves them forward and brings the next picture in, in about a second. On the overview the pins are a map laid over the campus itself.
- entry.js, entry.css, index.html. The list of places and ways is in around.js (views lane). render/logic.cjs checks that every place stands where its picture was taken, that every arrow leads to a picture, that every picture can be reached and left, and that a visitor can stand at a place between the stops.
- LANES.md: the jobs of the views lane are rewritten around this.
- Checked in Chromium at 1240 x 804 and 390 x 844 with touch: overview to entrance to 4x4 area and back, turning in between, each step about one second. Not checked: a real phone, a headset.

## 2026-12-25 19:27 · Trees in three weights, lit as round crowns
- Done live with Kev ("the entire thing looks like a cartoon, I want it to look real").
- studio.js: a tree far away uses every ninth leaf, grown to keep the crown full. Leaves are lit as part of a round crown and sit darker the deeper they hang in it, so a crown reads as a cloud of leaves and not as a pile of cards. A new zone `outer` holds trees beyond the reach of the sun's shadow map. Under a roof only the trees near by are drawn.

## 2026-12-25 21:10 · Pictures from mats/ on a texture, and fine parts only near by
- studio.js: api.picture(file,w,h,draw) puts a picture out of mats/ on a texture; the drawing stands in until it has loaded. render/export.cjs hands such pictures to the offline renders (campusPictures, add the file name there).
- campus.js: a module may return nearBy(position) to show its fine parts to a visitor near by and hide them from the air and from the entrance. plaza.js does.

## 2026-12-25 22:13 · Woods made of the real trees, one sheet for short lettering, and LANES.md follows Kev's rule
- Done live with Kev ("the entire thing looks like a cartoon, I want it to look real").
- studio.js: `raise` stands pictures of the modelled trees wherever a module pushes to `api.wood` ([kind,x,y,z,size,turn,light,warmth]), in blocks of 240 m so a phone draws only what is ahead. Single trees far away are those pictures too. The drawn belt of trees shows only until they have loaded.
- studio.js: short words (32 bay numbers, letters) share one picture. Textures after a walk round all six stops: 289 before, 237 now. smoke.cjs now counts them after all six stops (260); it used to count at the first stop only, so the answer changed with the place a run started from.
- studio.js: userData.flat on a material marks a thin sheet that takes shadows and casts none (a roof or a floor that striped itself).
- campus.js: the Helipad stop looks out over the campus. guide.look(yaw,pitch) for checks: capture.cjs takes 'roof;look:-.64,-.1'.
- LANES.md: the jobs that asked for cars, lifts, a pit stop and an electric chassis are gone. Kev's rule: accurate or not there.
- Measured with everything of tonight in: commons 441,905 (700,000), campus 619,038 (was 995,140), entrance 588,992 (was 849,395), garage 178,500, stairs 288,539, advisor 269,051.

## 2026-12-25 22:33 · Eyes open up indoors, softer page edges
- Done live with Kev ("the entire thing looks like a cartoon, I want it to look real").
- campus.js: exposure is 1.5 outdoors, 1.8 in a bay and 2 upstairs, and glides between them as a visitor walks in or out.
- campus.css: the dark bands at the top and bottom of the page are half as strong. They read as a game filter.
- studio.js: furniture takes the room light too (indoors in reflections.js).
- render/land.cjs: CREDIT in the environment adds its lines to the commit.

## 2026-12-25 22:58 · Trees and tables no longer go missing after a jump
- Done live with Kev ("the entire thing looks like a cartoon, I want it to look real").
- Fault: after a jump to a stop (map, link, headset arrow) the trees, bushes and tables near by could stay invisible until the visitor moved. three.js skips the upload of moved copies in a frame that follows a shadow pass. nearProps now says when copies changed places and campus.js draws once more.
- Seen at the gallery stop after headquarters: planter and tables were empty. They are there now.

## 2026-12-25 01:06 · The walk is lit by measured light, on phones too
- Done live with Kev ("still looks like a20 year old video game shading and lighting it needs to be better", "Does this look real to you?").
- His iPhone got a stripped version: no shadows, no reflections, a third of the sharpness. That is over. campus.js gives phones the same light; pace() times real frames and first lowers the sharpness, and only a device that still cannot keep up gets the lean renderer.
- campus.js: eyes follow the measured light where the visitor stands (brighter pictures in dark rooms) and half its colour. studio.js: leaves are lit leaf by leaf and give no white sheen; every piece throws its shadow through its own list, nearest first.
- render/capture.cjs: PHONE=1 shows what Kev sees. LANES.md: judge there first, and once from two steps away.
- Cost: commons 466,293 (700,000), campus 727,734, entrance 697,670, garage 203,532, stairs 319,859, advisor 302,405; textures after all stops 257 (260).
- ASK the live session or the next director: the next lane that adds a picture will meet the texture ceiling.

## 2026-12-26 02:19 · Signs share a few sheets
- Done live with Kev ("Does this look real to you?"): the campus has to hold from arm's length on his iPhone.
- studio.js: every sign without a background goes on shared sheets (some twenty to a sheet), which frees about 70 picture slots of the 260. glow() is gone: no painted light. mat() marks its materials with PIECE and box() and cyl() their corners, for the rounded edges in light.js. share holds pictures two modules need.

## 2026-12-26 02:41 · No dark bands over the picture
- Done live with Kev ("Does this look real to you?").
- campus.css: the walk had a navy veil over the top and the bottom of every picture, for the buttons. It took the light out of the sky. It is gone; the words keep their own shadow.
- studio.js: clad(). Crowns: blossom is lit as a cloud that light passes through.

## 2026-12-26 04:04 · Round things stay round, and a list of finishes
- Done live with Kev ("Does this look real to you?").
- studio.js: cyl() gives every post, table and cup enough sides to look round from arm's length.
- LANES.md: a table of the finishes every module can use (wood, stone, mulch, slabs, cladding), so nobody draws wood on a canvas again. A lower sun was tried in traced pictures and is worse; noted there.
- The smoke test needs the machine to itself: a second browser or a render next to it ran the memory out tonight.

## 2026-12-26 04:17 · The five pictures are back in LANES.md
- At 04:04 this lane copied LANES.md over the version that had just landed with the new halls, and took out the part on Kev's five pictures, the ground floor rooms and the 16 bays. It is all back, word for word. Nothing else of that work was touched.
- Lesson for a long session: fetch and merge before every landing, never copy a whole file over one that others also change.

## 2026-12-26 04:59 · Eyes for every room
- Done live with Kev ("Does this look real to you?").
- campus.js: ROOMS says how far the eyes open in each room of the halls and what they take out of its lamps. Measured in pictures of every room, four ways round: reception, waiting, corridor and lecture hall were too dark, the classroom too bright.

## 2026-12-26 07:20 · Trees with depth
- Done live with Kev ("Does this look real to you?").
- studio.js: next to a traced picture of the same place the crowns in the walk were twice as bright and flat: every leaf got nearly the same light. Now a crown hangs in clumps (`clumps`): a leaf sits darker the more leaves there are between it and the sun, and leaves catch the light one by one. Petals stay soft, because light goes through them. Middle brightness of the maple in the lounge .037 before, .013 now, .008 traced.
- It is worked out at the corners of the leaves, so it costs a phone next to nothing.

## 2026-12-26 07:42 · Eyes that open for the room ahead
- Done live with Kev ("Does this look real to you?").
- campus.js: the stop Service Advisor Training stands on the sunny landing and looks into the classroom, so the classroom came out nearly black. ahead() reads how bright it is up to seven metres that way, as far as one could walk, and the eyes open for it. A bright spot ahead never darkens the room.
- LANES.md: it said no car or lift stands anywhere. It now says what is there: runway lifts in 16 bays and five made-up cars, and that Kev was asked on 2026-12-26 whether the cars go.
- render/logic.cjs passes as it was.

## 2026-12-26 13:32 · Soft shadows for long things
- Done live with Kev ("Does this look real to you?").
- studio.js: api.shadow(parent,x,z,w,d,opacity,y,long). With `long` the shadow is dark all the way along and soft at the rim, for desks and benches. The round one was too faint at the ends of a desk to see.
