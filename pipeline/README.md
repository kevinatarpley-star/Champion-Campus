# Champion University — Blender / Three.js interchange checkpoint

This isolated development sample is a **technical pipeline test, not the approved campus or a photorealistic rendering**. Do not merge or deploy to the public preview without Kev's approval. No changes to Champion-OS or other live sites.

## Reproduce
- Node 24.24.0; Blender 4.3.2; Three.js 0.187.0 (pinned).
- Run `npm ci`, `npm run build`, then `npm run serve`.
- Open http://127.0.0.1:8765/ in a local browser. The build creates an editable .blend and a GLB under generated/. The GLB is 3,922,872 bytes in the tested environment.
- Browser smoke test: with Playwright for Python and a working Chromium installed, run `CHROMIUM_PATH=/path/to/chromium python test_browser.py` while the server runs. This checks model load, pointer turning, WASD, simulated 390 x 844 touch movement and browser errors. It saves screenshots under generated/.

## Verified 2026-12-20
- Blender export and editable file save; Three.js GLTFLoader imported 57 meshes and 100,949 vertices.
- Desktop 1280 x 720 and mobile-sized Chromium 390 x 844: turn and walk passed, zero uncaught JS errors. Software WebGL, local HTTP only, not a physical iPhone or public HTTPS verification. Draco compression not installed; raw GLB works.
- Codex CLI available and authenticated through ChatGPT.
- Runway connection verified: mesh generation capability available. No generation, credit purchases or consumption.
- Claude Code installed locally, but not authenticated. No API request, credentials, paid subscription or new account created. Treat Claude as optional code review until existing account access is authorized.
- No real campus quality signoff. The test shows only a material wall, cabinet and lift components. It is not a new customer preview.

## Next pass
Use Blender as the editable source of truth and GLB for browser delivery. Establish actual measured architectural scale and realistic PBR materials, baked ambient/contact shadows and optimized geometry; compare screenshots to Kev's approved workshop reference before adding more rooms. Preserve V32, fix the live preview's separate navigation and phone link problem, and verify on Kev's real iPhone before major feature expansion. Existing free tools only; stop before any paid action or credit spending. Reuse this branch and keep a repeatable audit of tests.
