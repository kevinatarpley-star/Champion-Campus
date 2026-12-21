"""Create deterministic, original cabin PBR textures for the licensed Malibu."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "materials"
OUT.mkdir(parents=True, exist_ok=True)
SIZE = 256
rng = np.random.default_rng(1965)

# Fine pebbled leather height with a subtle vertical grain.  It is intentionally
# low contrast so the normal map reads at eye level without looking synthetic.
noise = rng.normal(0, 1, (SIZE, SIZE)).astype(np.float32)
fine = np.asarray(Image.fromarray(((noise - noise.min()) / (noise.max() - noise.min()) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.65)), dtype=np.float32) / 255
x = np.linspace(0, np.pi * 34, SIZE, dtype=np.float32)
grain = np.sin(x)[None, :] * .045
height = np.clip(.5 + (fine - .5) * .22 + grain, 0, 1)
dy, dx = np.gradient(height)
strength = 3.1
normal = np.dstack((-dx * strength, -dy * strength, np.ones_like(height)))
normal /= np.linalg.norm(normal, axis=2, keepdims=True)
normal_rgb = ((normal * .5 + .5) * 255).astype(np.uint8)

base = np.array([48, 15, 18], dtype=np.float32)
variation = ((height - .5) * 19)[..., None]
albedo = np.clip(base + variation * np.array([1.0, .34, .28]), 0, 255).astype(np.uint8)
roughness = np.clip(198 + (height - .5) * 44, 145, 225).astype(np.uint8)

Image.fromarray(albedo, "RGB").save(OUT / "cabin-oxblood-albedo.webp", "WEBP", quality=88, method=6)
Image.fromarray(normal_rgb, "RGB").save(OUT / "cabin-oxblood-normal.webp", "WEBP", quality=88, method=6)
Image.fromarray(roughness, "L").save(OUT / "cabin-oxblood-roughness.webp", "WEBP", quality=88, method=6)
print("PREMIUM_CABIN_TEXTURES", *(f"{path.name}:{path.stat().st_size}" for path in sorted(OUT.glob("cabin-oxblood-*.webp"))))
