# Look-around pictures: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- Two stops have a look-around picture: Service Advisor Training (pano/advisor.jpg, 4096 x 2048, 16 samples, 717 s on two cores) and the training garage (pano/garage.jpg, 11 samples, 537 s).
- The steps and the per-stop settings are in render/README.md under "Look-around views". Stops are listed in STOPS at the top of render/pano.py and in around.js. `node render/logic.cjs` checks that each picture matches its stop.
- The Service Advisor Training picture is out of date: it was made before the gallery doorway, the stair towers, the courtyard stations and the new roofs. That is job 1.
- Both pictures are one eye, about 11 pixels a degree, which will look soft in a headset.
