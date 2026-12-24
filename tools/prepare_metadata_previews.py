"""Use actual native captures for Xiaomi's static preview resource metadata."""
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "app/res/drawable"
for scene, resource in (("aod", "miui_aod"), ("lock", "miui_lock"), ("desk", "miui_home")):
    image = Image.open(ROOT / f"tests/scene-{scene}-final.png").convert("RGB")
    image.resize((432, 960), Image.Resampling.LANCZOS).save(
        DEST / f"{resource}.webp", lossless=True)
portrait = Image.open(ROOT / "tests/scene-desk-final.png").convert("RGB")
ImageOps.fit(portrait, (240, 388), Image.Resampling.LANCZOS).save(DEST / "thumbnail.png")
ImageOps.fit(portrait, (1080, 324), Image.Resampling.LANCZOS,
             centering=(.5, .43)).save(DEST / "miui_banner.webp", lossless=True)
print("Updated Xiaomi AOD, lock, home, banner and Android thumbnail resources")
