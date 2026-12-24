# Campus renders

With the exception of the driver’s seat and V8 exhibit, the still tour is a Cycles render of the same JavaScript models used by the WebGL walkthrough. Studio lights, denoising and reflections differ from the interactive view. The scene is authored in metres. No browser loads the GLB or the build tools.

## Rebuilding

From the repository root, use Node 22 or newer with @napi-rs/canvas, Blender 4.3 with Cycles, ImageMagick 7, FFmpeg and Intel Open Image Denoise. The Blender world file is the bundled CC0 sunset.exr from Greg Zaal, Poly Haven. Set BLENDER_WORLDS if Blender keeps its studiolights/world folder elsewhere. Use the scripts only in a development checkout. Keep the prebuilt GLB, EXR passes, external libraries and dependency directories out of the published tree.

1. Run `npm install --no-save @napi-rs/canvas` and `node render/export.cjs` to regenerate the scene in render/exported.
2. Run `blender -b -t 7 --factory-startup -P render/full.py -- 1240 6 headquarters pool office roof commons garage gallery billiards cafe campus track detail`. For a rapid check, use `540 3 garage` in place of the resolution, sample count and shot list. The finished files go to render/ and the normal and albedo passes go to render/aux. Use a larger sample count for production where resources allow.
3. On Linux x86-64, use `bash render/oidn/install.sh` to download and verify the optional CPU denoiser, or set OIDN_BIN to the path of an existing oidnDenoise. Run `mkdir -p render/clean` then `bash render/oidn/denoise.sh render/commons.jpg render/clean/commons.jpg --guides` for each pose. Inspect at full size, then use `magick render/clean/commons.jpg -sampling-factor 4:4:4 -strip -quality 92 views/commons.jpg` and `magick views/commons.jpg -thumbnail 248x160 -strip -quality 78 thumbs/commons.jpg`. Refresh the overview if campus geometry changes.
4. For the two reflection maps, run `blender -b -t 7 --factory-startup -P render/full.py -- 542 3 hall-probe salon-probe`. Run `bash render/oidn/denoise.sh render/hall-probe.jpg mats/hall-probe.jpg` and repeat for salon-probe. Reflections represent the rooms as captured, so moving lifts and the visitor are not reflected dynamically.
5. Check `node render/logic.cjs` from the root, serve the site locally, and verify the actual walk, all stops, lift motion, collision, and the lap. Verify both touch and mouse navigation. Keep workshop.html intact.

## Look-around views

A look-around view is one 360 × 180 degree Cycles picture taken from a tour stop's eye position. panorama.js wraps it around the visitor on the entry page. Light, shadows and reflections are path traced, so the picture differs from the WebGL walk that Walk in 3D opens.

1. `pip install --break-system-packages bpy` installs Blender 5.3 as a Python module with Cycles and Open Image Denoise. `node render/export.cjs` writes the scene.
2. `python3 render/pano.py 4096 16 advisor` renders the Service Advisor Training stop to render/advisor-pano.jpg and a linear render/advisor-pano.exr. Allow about twelve minutes on two CPU cores. `python3 render/pano.py 4096 11 garage` renders the Training garage stop in about the same time, because its lamps are sampled as lights. `python3 render/pano.py 4096 13 foodtruck` renders the Food truck stop outdoors in about eight minutes. The arguments are width, samples and stop. Add `right` for the right eye of a headset pair. The main picture is the left eye, and `right` stands the camera a full 64 mm to its right. Render it in the same run and from the same export as the main picture, or the two eyes stop matching as soon as another lane changes the scene. Check a new stop or new settings first with `1024 4` (about 20 seconds) or `2048 6` (about 70 seconds) before the long render. The long render then takes about .56 × the seconds of the `2048 6` test × the samples. At 4096 wide one sample costs about 42 seconds indoors and about 38 seconds outdoors in the Commons, so 16 samples fit under twelve minutes there.
3. Copy the JPEG to pano/<stop>.jpg and list the stop in `around` in around.js with its first heading. A right-eye picture goes to pano/<stop>-right.jpg, and its address is the fifth item of the stop's entry. `node render/logic.cjs` checks that the picture is twice as wide as tall with a power-of-two width and that the eye position in render/pano.py still matches the tour stop.

4. Serve the site and run `node render/look.cjs http://127.0.0.1:8732 <outDir> 1240 804 1 advisor` (or `garage` or `foodtruck`) to open the view, drag it and step to the next stop and back. With `CLEAN=1 REDUCED=1` it also saves the first frame without the interface. That frame is the stop's still in views/ and, at 248 × 160, its thumbnail in thumbs/.

The sun keeps the compass bearing of SUN in atmosphere.js and sits lower indoors (24 degrees for the classroom floor, 20 for the training garage) so the windows throw long shadows. An outdoor stop leaves `sun_height` out, so it takes the walk's own sun, and sets exposure .4 (the Food truck stop). In the training garage the walk's own sun height never reaches the floor: the headquarters floors above overhang the rear windows, and only a sun below about 30 degrees slips under them. The sky repeats the blue and the cumulus of the walk. The classroom floor, the navy block and the ceiling are lifted for the offline light only, because the walk's colours are tuned for its simple lights. The painted glow behind the wall pendants is hidden and the lamp discs give the light. A new stop needs an entry in STOPS at the top of render/pano.py.

A stop can also set `block` (the tint of the shop's painted block, so it reads navy and not black under real light), `concrete` (shop floor lightness and a roughness factor for the polish), `lamp` (the strength of the lamp discs; setting it also turns the shop's dome pendants into sampled light sources) and `deck` (the shop's steel roof deck as painted steel, not a dark mirror). Stops that leave them out render exactly as before.

## Material credits

All four shop maps are derived from CC0 scans. Shop floor uses [Garage Floor by Jenelle van Heerden](https://polyhaven.com/a/garage_floor). The painted blocks use [Concrete Block Wall by Charlotte Baglioni](https://polyhaven.com/a/concrete_block_wall). The sky used to light offline renders is from the CC0 set bundled with Blender by Greg Zaal at [Poly Haven](https://polyhaven.com). The cars and building models are original procedural geometry.

The driver’s seat is captured from WebGL in Bay 01. The headquarters, office, roof and pool poses use the same eye positions as their Walk in 3D destinations, with a wider lens for architecture. Rebuild campus and commons after changing the skyline. Keep the waterfront walk, both stage stairs, all four ground-floor garage stops and the upper floors in the navigation tests.

## V8 exhibit

The red small-block is a visual display generated for this project with Runway, then optimized for the web. Treat it as a sculpture, not a mechanical reference. It is mounted on the north side of the Commons at (3.18, −10.32) in XZ. Its fixed web geometry is in exhibits/v8.bin, with three local material maps. Running `node render/pack-v8.cjs <source.glb>` requires the original single-mesh file and ImageMagick. No credentials or remote model access are required for the campus. The static export omits this on-demand exhibit. To refresh its still, open #v8 in WebGL at 1240 × 804, wait for the model to draw, hide the overlay, and capture the canvas before rotating the engine.

## Sectional doors

Use Campus map → Bay doors to stand at the first opening. O or the labelled door control operates the nearby door from either side. A visitor in the threshold prevents closure. The WebGL view shares two instance buffers per hall. Offline exports set staticDoors and bake the seven sections per door in their default raised position. Door panels and glass use the same rail geometry in both versions.
