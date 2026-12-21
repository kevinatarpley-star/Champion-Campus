"""Lock the source bake and compact desktop/mobile lightmap payloads."""
from hashlib import sha256
import json
from pathlib import Path
from PIL import Image, ImageStat


ROOT = Path(__file__).resolve().parent
manifest = json.loads((ROOT / "qa" / "baked-lightmaps.json").read_text())

source = ROOT / "assets" / "garage-a-bay-01.lighting.raw.glb"
source_verified = False
if source.exists():
    assert sha256(source.read_bytes()).hexdigest() == manifest["sourceAssetSha256"]
    source_verified = True
assert manifest["samples"] >= 16
assert manifest["fixtureCount"] == 10
assert manifest["bakePasses"] == ["DIRECT", "INDIRECT"]

report = {}
for name, expected in manifest["maps"].items():
    path = ROOT / expected["path"]
    payload = path.read_bytes()
    assert len(payload) == expected["bytes"], (name, len(payload), expected["bytes"])
    assert sha256(payload).hexdigest() == expected["sha256"], name
    with Image.open(path) as image:
        assert image.size == (expected["width"], expected["height"]), (name, image.size)
        stats = ImageStat.Stat(image.convert("RGB"))
        assert max(stats.stddev) > 15, f"{name} is visually flat"
        report[name] = {
            "bytes": len(payload),
            "size": list(image.size),
            "mean": [round(value, 2) for value in stats.mean],
            "stddev": [round(value, 2) for value in stats.stddev],
        }

assert manifest["visualGatePassed"] is False
if manifest.get("interactiveProofCaptured"):
    for field, filename in (
        ("fullScreenshotSha256", "interactive-reflection-full.jpg"),
        ("mobileScreenshotSha256", "interactive-reflection-mobile.jpg"),
    ):
        proof = ROOT / "qa" / filename
        assert sha256(proof.read_bytes()).hexdigest() == manifest[field], filename
    assert manifest["fullFirstFrameMs"] > 0
    assert manifest["mobileFirstFrameMs"] > 0
    assert .95 < manifest["priorToBakedSsim"] < 1
print(json.dumps({"sourceVerified": source_verified, "verified": report, "visualGatePassed": False}, indent=2))
