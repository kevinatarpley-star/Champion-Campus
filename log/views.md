# Look-around pictures: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- Two stops have a look-around picture: Service Advisor Training (pano/advisor.jpg, 4096 x 2048, 16 samples, 717 s on two cores) and the training garage (pano/garage.jpg, 11 samples, 537 s).
- The steps and the per-stop settings are in render/README.md under "Look-around views". Stops are listed in STOPS at the top of render/pano.py and in around.js. `node render/logic.cjs` checks that each picture matches its stop.
- The Service Advisor Training picture is out of date: it was made before the gallery doorway, the stair towers, the courtyard stations and the new roofs. That is job 1.
- Both pictures are one eye, about 11 pixels a degree, which will look soft in a headset.

## 2026-12-24 05:20 · Job 1 done: Service Advisor Training rendered again
- pano/advisor.jpg is new: 4096 x 2048, 16 samples, 695 s on two cores, same settings as before (sun 24 degrees, exposure 2.15). It now shows the stair tower and its doorway at the end of the gallery, the warm line of light under the roof, the cedar corners, the light roofs across the Commons, and the food truck and stations down in the courtyard.
- views/advisor.jpg and thumbs/advisor.jpg are the first frame of the new picture (render/look.cjs with CLEAN=1 REDUCED=1; the thumbnail is the middle 1240 x 800 scaled to 248 x 160, the way render/stills.cjs cuts it). The first heading in around.js is unchanged.
- Checked: full-size crops in four directions, straight up, straight down and the seam behind the visitor, old against new side by side. Then the real viewer in Chromium at 1240 x 804: it opens, drags, takes the keys, leaves for the next stop and comes back. The only console line was the missing favicon, which is not new.
- Judged against the look: the same long warm window light and polished floor as before, and nothing new reads as fake. The cherry tree by the stair tower now stands partly in the tower's shade, so it is paler than in the old picture.
- Not checked: a real phone or a headset.
- Still soft for a headset: one eye, about 11 pixels a degree, and 16 samples leave the trees a little painterly. The viewer caps a picture at 4096 wide (panorama.js, VR lane), so a wider picture would not show yet.
- render/README.md: step 3 now names around.js (it said entry.js), and step 2 gives the times of two quick test sizes.
- Next: job 2, the Commons courtyard. Two outdoor places are already in STOPS in render/pano.py, tried at 2048 wide with 6 samples and not yet made into pictures. `foodtruck` stands 11 m from the truck and also shows the stage screen and the pool terrace. `commons` shows the lounge and the turntable, but the truck is 20 m off and small. Exposure .4 under the walk's own sun read as a sunny day in both.
- Outdoors a sample costs about 50 s at 4096 wide (42 s indoors), so use 13 samples: `python3 render/pano.py 4096 13 foodtruck`. Then copy the picture to pano/, add the stop to around.js with a first heading, and take its still with render/look.cjs.

## 2026-12-24 06:21 · Job 2 done: the Commons courtyard, seen from the Food truck stop
- pano/foodtruck.jpg is new: 4096 x 2048, 13 samples, 491 s on two cores, the walk's own sun (about 45 degrees up), exposure .4. The Food truck stop now opens as a look-around view. Ahead: the truck with its menu board, string lights and the cherry tree. Right: the stage screen and the pool terrace. Left: hall D with its bays lit warm. Behind, under the dome: a gallery car on its plinth, the lounge and the billiards table.
- around.js lists the stop. First heading .14, so the truck and the stage screen share the frame. On a tall phone -.11, so the whole truck and its OPEN board fit.
- views/foodtruck.jpg and thumbs/foodtruck.jpg are the first frame of the picture (render/look.cjs with CLEAN=1 REDUCED=1, saved at quality 92; the thumbnail is the middle 1240 x 800 scaled to 248 x 160).
- Checked: full-size views ahead, right, behind, left, straight up and straight down, and two pieces at one picture pixel per screen pixel. Lettering is sharp; the dark hall interiors are a little painterly. The real viewer in Chromium at 1240 x 804 and at 390 x 844 with touch: it opens, drags, takes the keys, leaves for the next stop and comes back. The only console line was the missing favicon. node render/logic.cjs passes with the new stop.
- Judged against the look: a clear spring day, blue sky with fair-weather cloud, the cherry in bloom, soft canopy shadows across the paving, halls glowing warm inside. It reads more real than the walk's still it replaces. What still gives it away: a canopy column stands one step behind the visitor and fills that view, and the truck and the tree are simple models (courtyard and grounds lanes).
- Not checked: a real phone or a headset. One eye, about 11 pixels a degree.
- Timing: a sample outdoors in the Commons costs about 38 s at 4096 wide, not 50. The long render takes about .56 x the seconds of the `2048 6` test x the samples. render/README.md says so now.
- Job 3, the main entrance, is not ready and nothing of it is published. Its place is in STOPS and was tried at 2048 wide with 6 samples (33 s). Ahead it reads well. Turned round, the wooded hills are flat painted cards with straight cut edges on both sides of the road and behind the visitor. A picture that lets people turn round would show that, so it would look more fake than the walk does.
- ASK DIRECTOR: please point the grounds lane (its job 6, hills that read as woods) at the main entrance stop first: stand at 46, 447 and look to both sides and back down the road. The entrance picture waits for that.
- render/pano.py now turns off the glow of the boulevard buildings' curtain walls. The export carries no glow picture, so the whole walls shone as white panels offline. They are dark glass with their painted lit windows now (seen in the second entrance test).
- Next: job 4 while job 3 waits. Its first picture was made in this same run: see the entry below.

## 2026-12-24 06:46 · Job 4 begun: a right-eye picture for the Food truck stop
- pano/foodtruck-right.jpg is new: 4096 x 2048, 13 samples, 505 s, from the same export and settings as pano/foodtruck.jpg, 64 mm to its right. around.js lists it as the stop's fifth item, and its notes say what a fifth item is. Nothing shows it yet: the normal viewer ignores it (its first frame is the same to the pixel), and VR mode will give it to the right eye.
- pano/foodtruck.jpg was rendered a second time in this run (533 s) and its still and thumbnail were taken again. The first one was made before the curtain-wall fix, so through the opening left of the truck a far building showed white panels to the left eye and dark glass to the right. The second differs from the first in 1,175 pixels, all on far building glass. Both eyes now come from the same script and the same export.
- Why in the same run: both eyes must come from one export. As soon as another lane changes the Commons or the sun, a right eye made later no longer matches the left. So for Service Advisor Training and the training garage, render BOTH eyes in one run from one fresh export, replace the main picture and its still as well, and land them together. Two renders fit: advisor 2 x 695 s, garage 2 x 537 s.
- render/pano.py: `right` now stands the camera 64 mm from the main picture. It was 32 mm, half a real pair of eyes, because the main picture is taken from the middle of the head. EYES sets another spacing in metres.
- Checked by measuring how far things shift between the two pictures: the sky 0, the stage screen and hall D 2 pixels (about 21 m), the truck's menu 4 (10 m), the gallery car 9 (5 m), the paving beside the visitor 17 (2.5 m). Every near thing sits further left for the right eye, nothing shifts up or down, and the top and bottom tenths match because the eyes merge toward the poles. A picture of the differences shows only the edges of near things. A red and cyan check picture of the first view lines up.
- Not checked: a headset, or any viewer that shows two eyes. None exists here yet.
- ASK DIRECTOR: render/logic.cjs could check a fifth item in around.js: the file is there and is the same size as the main picture.
- A lesson for landing: commit by hand first, with the two closing lines the session asks for, then run the landing tool. The tool's own commit (76d6abd) carries only the Lane and See lines.
- Next: both eyes for Service Advisor Training in one run (see above). Job 3 still waits for the hills at the main entrance.

