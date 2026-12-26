# VR mode: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- Nothing for VR exists yet. panorama.js is the look-around viewer: plain WebGL, one shader, no engine, loaded only when a stop has a look-around view. entry.js (the director's file) calls `lookAround(element, picture, {yaw, pitch, drift, lost})` from it.
- around.js (the look-around lane's file) lists the pictures. A fifth item in an entry will be the right-eye picture when one exists.
- No headset is available here. Every entry in this log must say what was and was not tested.

## 2026-12-25 18:44 · The look-around viewer can step from picture to picture
- panorama.js: step(url,pick) fetches the next picture while the visitor keeps looking around, then moves into it in .7 s. face(turn,tilt) turns the visitor softly. drawn is called after each frame with a function that says where a direction lies on the screen, so the page can lay arrows on the ground. Nothing changes for a page that does not use them.

## 2026-12-25 19:04 · A turn no longer carries over into the next picture
- panorama.js: when a step ended before the visitor had finished turning, the turn went on in the new picture and they arrived facing away from the place.
