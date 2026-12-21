# Premium Bay visual pipeline

This directory is an isolated development prototype. It is intentionally outside the production entrypoints and must not be linked from `index.html` or `campus.html` until an eye-level comparison meets Kev's standard.

The source `Champion-Garage-A.glb` was audited before use. It is a 12,238,364-byte static export with 203,428 triangles, 86 materials and 34 embedded color/decal textures. None of its materials contains a normal or occlusion texture. The geometry is useful for measured scale and interchange, but it is still derived from the rejected procedural campus and is not a new professionally modeled workshop.

`build.py` produces a Bay 01 on-demand LOD that retains the architectural shell, one lift and one classic fastback while dropping the office floors, helicopter, forecourt, seven other lifts and three other cars. The pinned optimization step applies lossless Meshopt transmission compression. `preview.js` adds local height/roughness maps, image-based reflections, capped mobile resolution, practical shop lights and the identical visitor camera used by the current garage still.

## Build and verify

```sh
gltf-transform copy premium-bay/assets/chevrolet-65-malibu.source.glb /tmp/chevrolet-65-malibu.decoded.glb
blender -b --factory-startup -P premium-bay/build.py -- /path/to/Champion-Garage-A.glb /tmp/chevrolet-65-malibu.decoded.glb
npm --prefix premium-bay ci
npm --prefix premium-bay run fixtures
npm --prefix premium-bay run hero
npm --prefix premium-bay run architecture
npm --prefix premium-bay run lighting
npm --prefix premium-bay run cabin-materials
npm --prefix premium-bay run cabin
npm --prefix premium-bay run optimize
npm --prefix premium-bay run optimize:mobile
blender -b --factory-startup -t 7 -P premium-bay/render-reflection-probe.py
node premium-bay/audit-glb.cjs /path/to/Champion-Garage-A.glb
node premium-bay/audit-glb.cjs premium-bay/assets/garage-a-bay-01.glb
npm --prefix premium-bay run verify:intake
npm --prefix premium-bay run verify:cabin
npm --prefix premium-bay run verify:lod
npm --prefix premium-bay run verify:reflection
blender -b --factory-startup -t 7 -P premium-bay/render-check.py
gltf-transform copy premium-bay/assets/garage-a-bay-01.glb /tmp/garage-a-bay-01.raw.glb
gltf-transform copy premium-bay/assets/garage-a-bay-01.mobile.glb /tmp/garage-a-bay-01.mobile.raw.glb
blender -b --factory-startup -t 7 -P premium-bay/render-check.py -- /tmp/garage-a-bay-01.raw.glb premium-bay/qa/bay-01-architecture.jpg
blender -b --factory-startup -t 7 -P premium-bay/render-check.py -- /tmp/garage-a-bay-01.mobile.raw.glb premium-bay/qa/bay-01-architecture-mobile.jpg
python3 -m http.server 8765
```

Open `http://127.0.0.1:8765/premium-bay/`. Desktop and touch controls are intentionally small and independent from the production campus.

## Quality gate

Compare the same eye-level camera against `views/garage.jpg` and Kev's cinematic workshop reference. Geometry silhouette, tool proportions, glass, vehicle cabin, tire contact, localized occlusion and believable reflections must all improve before merging. Lighting alone is insufficient. The Runway V8 remains a decorative 33,824-triangle exhibit with three maps and should stay optional and on-demand. Do not use it as evidence that the bay itself is realistic.

### 2026-12-21 result

- Source audit: 12,238,364 bytes and 203,428 triangles. The Meshopt Bay 01 LOD is 1,002,120 bytes and 76,190 triangles, reductions of 91.8% and 62.5% respectively. The uncompressed intermediate was 4,392,316 bytes.
- Blender 4.3.2 successfully rebuilt and re-imported the LOD. The repeatable 720 × 467 CPU Cycles diagnostic rendered at the identical visitor camera. `qa/eye-level-comparison.jpg` records the comparison.
- The comparison failed the visual gate. Material response and mortar depth improved, but the source silhouette, car cabin, lift, tool proportions and occlusion remain the same procedural geometry Kev rejected.
- The headless software-WebGL browser downloaded the uncompressed LOD and every local dependency, then failed to deliver a frame within 180 seconds. It also downloaded the 1 MB Meshopt build and decoder but did not complete a frame within a separate 60-second limit. This environment does not establish interactive performance. No physical phone test was available.
- Result: keep this work on the isolated branch. Do not merge it, publish a review link, replace production stills or represent it as a visual milestone. The next visual prototype needs genuinely professional licensed vehicle, lift, tool and architectural assets in Blender or a higher-capability architectural authoring workflow before web optimization.

### Asset intake gate

`qa/asset-intake.json` records the exact source, license, SHA-256 audit and eye-level decision for every candidate considered for the hero bay. `verify-intake.cjs` blocks simplified single-mesh hero vehicles from being promoted and deliberately cannot mark any asset visually approved. A candidate still has to survive the identical interactive camera comparison.

The first CC0 1950s sedan candidate was rejected after download and audit: 19,420 triangles, one node, one mesh, one material, no AO-mapped material and no modeled cabin visible in its public preview. The Khronos CarConcept is a legitimate professional benchmark with 213,347 triangles, 97 meshes, 29 materials, 14 normal-mapped and 25 AO-mapped materials, but is not integrated because it is futuristic rather than classic and its raw 10.3 MB GLB misses the mobile budget. This measured gap confirms that the replacement needs the construction quality of the benchmark in an appropriate licensed classic-car asset.

The current isolated replacement candidate is Joko_P's CC BY 4.0 1965 Chevrolet Malibu, sourced through the attribution-preserving `pedrosoandre/carros` web library. It is authored at believable full scale with a 4.817 × 1.831 × 1.31 m measured envelope, 61 meshes, 18 materials, separated wheels, modeled cabin, clearcoat, specular, transmission and normal-map extensions. See `ATTRIBUTIONS.md`. Passing numeric intake does not constitute visual approval.

### Mobile LOD

Touch devices and viewports below 700 pixels load `garage-a-bay-01.mobile.glb`; `?lod=full` and `?lod=mobile` provide deterministic QA overrides. The safe mobile build preserves all 77 reviewed materials and 34 embedded images while simplifying geometry and resizing only the new wall/floor map set to 256 pixels. It is 2,052,232 bytes and 170,216 triangles versus 2,389,796 bytes and 212,854 triangles for the full build, reductions of 14.1% and 20.0%. Both stay at 38 mesh objects and 77 draw primitives after compatible-material joins. The repeatable identical-camera render scored SSIM 0.962469 and retained the front-facing Malibu, baked contact shading, service equipment, modeled masonry relief and architectural trim. `verify-lod.cjs` locks the accepted asset and render hashes and cannot mark the full visual gate passed.

### Original hero-bay fixtures

`upgrade-fixtures.py` rebuilds the visible two-post lift, 54-inch rolling toolbox and 65 L rolling oil drain at measured shop scale. The lift includes beveled powder-coated posts, base plates and anchors, carriages, lock teeth, telescoping arms and rubber pads, hydraulic rams, pulleys, equalization cable, hose, power unit, reservoir and overhead limit bar. The toolbox adds inset drawers, pulls, casters and a rubber top. The drain adds a tank, chrome tube, funnel, hose, handle and rolling base. All geometry and marks in this fixture pass are original Champion University work; no paid asset or generation credit was used.

The new identical-camera panel confirms a visible improvement over the prior placeholder equipment, but it is only a partial pass. The architecture still lacks baked AO, material microdetail and convincing localized reflections, and the complete bay remains below the cinematic reference. Keep it on the isolated branch.

### Hero finish and baked contact depth

`finish-hero.py` turns the licensed Malibu toward the visitor without changing its authored scale, replaces the bright-green finish with deep Champion red clearcoat, adds a modeled compressed-air main, isolation valve, retractable hose reel and service hose, and fabricates a grated trench drain across the bay entrance. It then performs a real 512 × 512 Cycles AO bake against the complete scene and converts the result into a transparent floor contact decal embedded in the GLB. This adds tire, lift-anchor and equipment contact without a runtime AO pass or another external texture request.

The identical camera is visibly stronger than the rear-facing green iteration and closer to the cinematic composition. It still fails the complete visual gate because the inherited shell and broad wall/floor materials lack the reference's architectural precision and reflection depth. Interactive-canvas output and physical-phone performance remain unverified.

### Authored PBR architecture

`rebuild-architecture.py` replaces the most visible flat shell surfaces with an authored Blender pass. The west wall is one indexed running-bond mesh built at real 400 × 200 mm CMU dimensions, with recessed 12 mm mortar joints and chamfered block faces. A black cove, red aluminum reveal, clearstory sill and mullions establish architectural scale. The slab is a separate PBR surface under the existing baked contact layer and trench drain, with clean epoxy bay markings.

The wall and floor each use a complete local albedo, normal, roughness and ambient-occlusion map set derived from the repository's already documented CC0 Poly Haven masonry and concrete scans. The optimized GLB exposes six normal-mapped materials and two AO/PBR-mapped materials. No external request, paid asset or generation credit is used. The sixth identical-camera panel shows a visible improvement in joint depth, wall finish, slab response and trim precision over the hero composition. It still fails the complete visual gate because convincing local reflections and the interactive-canvas proof remain unfinished, and the current CPU diagnostic is visibly noisy. Keep the architecture pass isolated until those deficiencies are resolved.

### Bay-matched reflection input

`render-reflection-probe.py` renders an equirectangular panorama from the Malibu's actual center against the authored Bay 01 shell and practical-light rig. All 61 vehicle meshes are hidden for the bake so the car receives the room without reflecting itself. A 1024 × 512 desktop map and 512 × 256 mobile map are local, require no runtime asset service and add 134,558 and 37,872 bytes respectively.

The interactive preview converts the selected panorama to a prefiltered environment with Three.js PMREM before applying it to the PBR materials. `?probe=legacy` retains the former generic hall map for an identical-camera A/B check; `document.body.dataset.probe` and `window.previewMetrics` expose which input rendered and its preparation time.

The branch-only proof workflow captured actual Chrome/SwiftShader WebGL frames from the legacy full build, the bay-matched full build and the bay-matched mobile build. The first locked reflection run established clean browser consoles, working movement and visible interactive output after the earlier blank-canvas failures. `qa/interactive-probe-comparison.jpg` preserves its same-camera legacy/new pair.

This is verified material-lighting progress, not proof that the complete bay passes. The interactive result still has a bright flat floor, stark ceiling strips, insufficient cabin/reflection depth and an overall game-render appearance below the cinematic reference. The locked manifest therefore records `interactiveProofCaptured: true` and keeps `visualGatePassed: false`.

### Front-facing practical-light presentation

The current interactive pass measures the decoded licensed Malibu rather than guessing its pivot. Both full and mobile payloads contain the same 18 hero meshes with a 4.817 × 1.831 × 1.309 m envelope and a Blender-space center of (-21, -1.94, 0.661), corresponding to a Three.js rotation pivot at (-21, 0, 1.94). Rotating around that measured point presents the modeled grille and cabin without translating the vehicle toward the visitor.

The desktop visitor now stands at 1.54 m with an offset three-quarter view. The mobile visitor stays on the modeled slab and uses a wider vertical lens instead of backing into unmodeled black foreground. The old broad sun/ambient wash is replaced by restrained image lighting, cool clearstory daylight, three warm practical spotlights, a shadow-casting key fixture and a bench fill. The slab is rougher and less reflective, LED emission is controlled, the Malibu uses clearcoat response, and its glass uses lower metalness with transmission and workshop reflections. `?presentation=legacy` keeps the earlier lighting and camera for diagnosis.

The final Chrome/SwiftShader proof rendered 212,854 desktop and 170,216 mobile triangles. Desktop first frame was 4,548 ms and mobile was 4,642 ms; both captures had clean consoles and verified keyboard movement. The local Bay 01 probe differs from the generic probe at measured SSIM 0.858429 in the new composition. `qa/interactive-quality-gate.jpg` now places the cinematic target, previous real interactive frame and current real interactive frame side by side.

The current frame is a substantial composition and lighting improvement: the licensed car faces the visitor, fits the lift at believable scale, the floor remains modeled on phone, and practical light pools produce stronger depth. It still fails the complete visual gate. The cinematic reference remains brighter and more resolved; ceiling strips are still stark, the windshield/cabin separation is shallow and several background surfaces still read as real-time game assets. Keep the branch isolated and do not publish a review link yet.

### Modeled suspended practicals and refreshed room reflections

`upgrade-lighting.py` removes only the inherited luminous ceiling faces inside Bay 01 and builds six full-scale suspended linear fixtures. Each fixture has a beveled black powder-coated housing, metal reflector, opal emissive diffuser, fabricated end caps, suspension cables and ceiling roses. The repeatable room probe is now rendered from that exact lighting source at eight CPU Cycles samples, then median-cleaned and softly filtered for stable real-time reflections. No paid asset, service or generation credit is used.

The optimized desktop build is 2,494,104 bytes and 222,968 triangles. The mobile build is 2,151,856 bytes and 179,240 triangles, reductions of 13.7% and 19.6%, while preserving all 82 materials and 34 images. Identical-camera CPU diagnostics score SSIM 0.963002. The actual Chrome/SwiftShader proof delivered clean consoles and verified movement for generic-probe desktop, new Bay 01 desktop and new Bay 01 mobile at 5,462 ms, 3,706 ms and 3,306 ms respectively.

The modeled housings and reflectors add visible ceiling depth and the revised glass exposes more of the Malibu cabin, but the improvement is incremental. In the locked target/prior/current interactive comparison, several neighboring inherited ceiling strips remain visible and the complete image still has real-time game-render contrast rather than the cinematic reference's soft indirect light and material resolution. `visualGatePassed` remains false; keep this branch isolated and do not publish it as a review milestone.

### Full-sightline practical replacement

The lighting stage now removes 96 inherited flat-light faces across the complete visitor sightline and installs ten modeled suspended fixtures spanning Bay 01 and the visible neighboring bay. The complete fixture field keeps the black housings, metal reflectors, opal diffusers, fabricated end caps, suspension cables and ceiling roses. The browser pass also softens the ambient/daylight balance, reduces overly reflective windshield response and increases only the modeled opal diffuser output. No external service, paid asset or generation credit was used.

The optimized desktop build is 2,509,412 bytes and 224,730 triangles. The mobile build is 2,167,204 bytes and 181,002 triangles, reductions of 13.6% and 19.5%, while retaining all 82 reviewed materials and 34 embedded images. Identical-camera CPU diagnostics score SSIM 0.960961. The final Chrome/SwiftShader proof rendered the generic-probe desktop, Bay 01 desktop and Bay 01 mobile builds at 5,015 ms, 4,409 ms and 4,211 ms. All consoles were clean and keyboard movement measured 0.135 m.

The locked target/prior/current comparison confirms that the remaining flat strips are gone and the modeled fixture field is visible. It also shows that the gain is too small to pass: the shell lacks baked indirect illumination, the cabin materials remain shallow and the complete view still reads as a real-time game render rather than the photographic workshop target. `visualGatePassed` remains false. The next prototype should move the hero bay into a Blender-authored baked-lightmap workflow with calibrated PBR materials and a modeled cabin/interior pass, then return the baked result to the Three.js viewer with desktop/mobile LODs. Further small runtime-light adjustments are not an acceptable substitute.

### Cycles-baked static illumination

`bake-indirect.py` now builds a ten-practical, clearstory and bench-light rig around the actual authored Bay 01 scene and performs 16-sample Cycles diffuse bakes with both direct and indirect passes. The floor and west wall use separate 512 × 512 receiver maps. Median filtering and a soft 1.1-pixel reconstruction filter stabilize the low-sample mobile-friendly result; the wall bake receives a documented exposure correction. Desktop WebP payloads total 20,372 bytes and mobile payloads total 6,304 bytes. The raw PNG bakes remain beside them for reproducibility and audit.

The Three.js preview generates the matching second UV channel from the same planar bounds and applies the maps only to the static authored floor and CMU materials. The licensed Malibu, lift, tools and drains retain dynamic practical lighting and shadows. Branch proof run `50880066896` captured clean desktop and mobile WebGL frames with verified movement at 4,093 ms and 3,883 ms. Against the immediately previous actual frame, SSIM is 0.988092: floor contact and broad light variation improve slightly, but the visible difference is modest.

The locked target/prior/baked comparison still fails. The map pipeline works and costs only 26,676 bytes across both LOD sets, but baking the existing shell cannot create the missing vehicle cabin detail, material resolution or architectural complexity. Keep `visualGatePassed` false and do not publish this branch. Next, rebuild the Malibu's visible cabin/interior materials and the remaining hero sightline in Blender, then rebake and repeat the same real WebGL gate. A higher-end Blender/Unreal authoring workflow is now justified for content creation even though the final deliverable remains local Three.js.

### Authored Malibu cabin and decoder-safe delivery

`upgrade-cabin.py` adds a measured period interior inside the licensed 1965 Malibu shell: front and rear oxblood bench seats with stitched channels, a padded dashboard and walnut fascia, three analog gauges, radio controls, thin-rim steering wheel, console, shifter, pedals and rear-view mirror. The leather uses original deterministic albedo, normal and roughness maps generated by `make-cabin-materials.py`. Source attribution remains unchanged and no paid asset, service or generation credit was used.

The current Three.js release is older than the optimizer's compact interleaved output, so the reproducible package step first quantizes with Meshopt and then decodes the transport extension before publishing. A small loader compatibility guard pads only omitted final interleaved stride bytes. The resulting desktop and mobile files are 6,223,872 and 5,414,392 bytes; mobile retains every material and image while reducing triangles from 241,110 to 197,058. Both GLBs validate with zero errors and the branch proof loads them without console errors.

Proof run `50894887959` captured the actual desktop and mobile WebGL views with keyboard movement of 0.135 m. Software-rendered first frames were 5,568 ms and 5,070 ms. The interior exists and is delivered reliably, but it is not visually successful at this composition: prior/current desktop SSIM is 0.996327, and the windshield, oblique distance and existing shell prevent the new dashboard and upholstery from reading as a substantial improvement. The locked cinematic/prior/current panel therefore remains failed. Do not merge or publish a review link. The next pass must redesign the visible windshield/cabin silhouette and bring the hero-car sightline closer in a higher-end Blender composition before more material polishing.

### Close driver-height hero composition

The isolated viewer now opens from a closer three-quarter driver-height position with a narrower desktop lens and a phone framing that remains on the modeled slab. The former visitor composition remains available as `?composition=visitor` for evidence. The close pass also lowers windshield opacity and reflection strength, increases transmission, raises exposure modestly and places a restrained warm fill inside the measured Malibu envelope so the authored oxblood benches, dashboard and steering wheel read through the glass.

Proof run `50901936884` captured the actual desktop and mobile WebGL frames with clean consoles and 0.135 m verified keyboard movement. First walkable frames arrived in 3,828 ms and 3,541 ms on the CI software renderer, improving on the previous cabin run while keeping the same 241,110/197,058 triangle payloads. The prior/close desktop SSIM is 0.419650, and direct inspection confirms a substantial improvement in car scale, cabin visibility and visitor focus.

The locked target/prior/close panel still fails Kev's final standard. The Malibu and lift now dominate the sightline, but the target retains better vehicle surfacing, softer indirect light and more photographic material response. Keep `visualGatePassed` false, do not merge to production and do not publish a review link. The next pass should bake a high-quality Eevee/Cycles hero composition with calibrated car paint, glass and soft indirect lighting, then deliver that baked content through the existing local Three.js controls and rerun this exact desktop/mobile gate.
