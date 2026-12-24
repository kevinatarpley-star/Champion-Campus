# VR mode: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- Nothing for VR exists yet. panorama.js is the look-around viewer: plain WebGL, one shader, no engine, loaded only when a stop has a look-around view. entry.js (the director's file) calls `lookAround(element, picture, {yaw, pitch, drift, lost})` from it.
- around.js (the look-around lane's file) lists the pictures. A fifth item in an entry will be the right-eye picture when one exists.
- No headset is available here. Every entry in this log must say what was and was not tested.
