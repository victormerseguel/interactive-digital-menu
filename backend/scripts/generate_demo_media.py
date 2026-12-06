"""Generates the derived demo media used by the seed.

- logo.png: a placeholder "M demo" logo drawn with Pillow.
- hamburguer-preparo.mp4 / hamburguer-preparo-capa.jpg: a 5-second vertical clip (slow zoom)
  built with ffmpeg from the product photo seed_media/hamburguer.jpg. The seed caption labels
  it as an illustrative video.

The product photos themselves are versioned in seed_media/ (see seed_media/CREDITS.md).

Usage (from backend/):
    .venv/bin/python scripts/generate_demo_media.py [seed_media_dir]

Requires ffmpeg with libx264. Outputs are versioned so seeding does not need ffmpeg.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

GREEN, GOLD, CREAM = (31, 77, 58), (212, 160, 23), (250, 244, 228)
VIDEO_SIZE = (720, 1280)
FPS, SECONDS = 24, 5

FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",  # Debian/Ubuntu
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",  # macOS
    "C:/Windows/Fonts/arialbd.ttf",  # Windows
)


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in FONT_CANDIDATES:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default(size=size)


def logo(path: Path) -> None:
    image = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.ellipse((16, 16, 496, 496), fill=GREEN, outline=GOLD, width=18)
    draw.text((256, 236), "M", font=font(240), fill=GOLD, anchor="mm")
    draw.text((256, 390), "demo", font=font(56), fill=CREAM, anchor="mm")
    image.save(path, "PNG", optimize=True)


def video_from_photo(photo: Path, out_mp4: Path, out_poster: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise SystemExit("ffmpeg not found; install it to generate the demo video")
    width, height = VIDEO_SIZE
    frames = FPS * SECONDS
    # Upscale before zoompan to avoid jitter; zoom from 1.0 to 1.15 centred on the photo.
    filters = (
        f"scale={width * 2}:{height * 2}:force_original_aspect_ratio=increase,crop={width * 2}:{height * 2},"
        f"zoompan=z='min(1+on*0.15/{frames},1.15)':d={frames}"
        f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={width}x{height}:fps={FPS},format=yuv420p"
    )
    subprocess.run(  # noqa: S603 - fixed arguments, local tool
        [
            ffmpeg,
            "-y",
            "-loglevel",
            "error",
            "-loop",
            "1",
            "-i",
            str(photo),
            "-vf",
            filters,
            "-frames:v",
            str(frames),
            "-c:v",
            "libx264",
            "-profile:v",
            "main",
            "-crf",
            "26",
            "-movflags",
            "+faststart",
            "-an",
            str(out_mp4),
        ],
        check=True,
    )
    ImageOps.fit(Image.open(photo).convert("RGB"), VIDEO_SIZE).save(
        out_poster, "JPEG", quality=85, optimize=True
    )


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "seed_media"
    logo(out / "logo.png")
    video_from_photo(
        out / "hamburguer.jpg", out / "hamburguer-preparo.mp4", out / "hamburguer-preparo-capa.jpg"
    )
    for path in sorted(out.iterdir()):
        if path.is_file() and not path.name.startswith("."):
            print(f"{path.name}: {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
