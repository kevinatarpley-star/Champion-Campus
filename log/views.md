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
