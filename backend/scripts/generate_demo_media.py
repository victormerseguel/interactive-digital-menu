"""Generates the illustrative demo media used by the seed (ADR-0007).

All images are drawn with Pillow and the video is encoded with ffmpeg from generated frames,
so the project owns every asset. Every image carries a visible "ilustrativa" label: the
demo data is fictional and does not represent the real establishment.

Usage (from backend/):
    .venv/bin/python scripts/generate_demo_media.py [output_dir]

Requires ffmpeg with libx264 for the video. Outputs are versioned in seed_media/ so the
seed itself does not need ffmpeg.
"""

from __future__ import annotations

import math
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1080, 1920
GREEN, DARK_GREEN, GOLD, CREAM = (31, 77, 58), (14, 38, 29), (212, 160, 23), (250, 244, 228)
LABEL = "Imagem ilustrativa · dados fictícios"

Painter = Callable[[ImageDraw.ImageDraw, float, float, float], None]


# System fonts with Portuguese accents (Pillow's bundled font lacks them).
FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",  # Debian/Ubuntu
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",  # macOS
    "C:/Windows/Fonts/arialbd.ttf",  # Windows
)


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in FONT_CANDIDATES:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    print("warning: no system font with accents found; using Pillow default", file=sys.stderr)
    return ImageFont.load_default(size=size)


def background(
    width: int, height: int, top: tuple[int, int, int], bottom: tuple[int, int, int]
) -> Image.Image:
    image = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(image)
    for y in range(height):
        t = y / (height - 1)
        draw.line(
            [(0, y), (width, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bottom, strict=True))
        )
    return image


def label(draw: ImageDraw.ImageDraw, width: int, height: int, text: str = LABEL) -> None:
    f = font(max(18, width // 36))
    box = draw.textbbox((0, 0), text, font=f)
    w, h = box[2] - box[0], box[3] - box[1]
    x, y = (width - w) // 2, height - h - height // 24
    draw.rounded_rectangle((x - 20, y - 12, x + w + 20, y + h + 16), radius=16, fill=(0, 0, 0))
    draw.text((x, y), text, font=f, fill=(255, 255, 255))


def burger(draw: ImageDraw.ImageDraw, cx: float, cy: float, s: float) -> None:
    w = 380 * s
    draw.chord((cx - w, cy + 40 * s, cx + w, cy + 260 * s), 0, 180, fill=(196, 128, 52))  # bottom bun
    draw.rounded_rectangle(
        (cx - w * 1.02, cy + 20 * s, cx + w * 1.02, cy + 150 * s), radius=60 * s, fill=(92, 52, 30)
    )
    cheese = [(cx - w, cy + 10 * s)]
    for i in range(9):
        x = cx - w + (i + 0.5) * (2 * w / 9)
        cheese += [(x, cy + (70 if i % 2 == 0 else 20) * s)]
    cheese += [(cx + w, cy + 10 * s), (cx + w, cy - 10 * s), (cx - w, cy - 10 * s)]
    draw.polygon(cheese, fill=(250, 196, 40))
    lettuce = [(cx - w * 1.05, cy - 10 * s)]
    for i in range(13):
        x = cx - w * 1.05 + i * (2.1 * w / 12)
        lettuce.append((x, cy + (-45 if i % 2 else 15) * s))
    lettuce += [(cx + w * 1.05, cy - 60 * s), (cx - w * 1.05, cy - 60 * s)]
    draw.polygon(lettuce, fill=(96, 170, 60))
    draw.pieslice((cx - w, cy - 400 * s, cx + w, cy + 280 * s), 180, 360, fill=(214, 140, 56))  # top bun
    for i in range(14):
        a = math.pi * (0.15 + 0.7 * (i % 7) / 6)
        r = (0.45 if i < 7 else 0.75) * w
        x, y = cx - math.cos(a) * r, cy - 150 * s - math.sin(a) * r * 0.32 - (60 * s if i < 7 else 0)
        draw.ellipse((x - 12 * s, y - 6 * s, x + 12 * s, y + 6 * s), fill=CREAM)


def acai(draw: ImageDraw.ImageDraw, cx: float, cy: float, s: float) -> None:
    w = 400 * s
    draw.chord((cx - w, cy - 200 * s, cx + w, cy + 320 * s), 0, 180, fill=(250, 250, 250))  # bowl
    draw.ellipse((cx - w, cy - 90 * s, cx + w, cy + 90 * s), fill=(84, 24, 72))  # açaí
    for i in range(7):
        x = cx - 260 * s + i * 85 * s
        draw.ellipse(
            (x - 38 * s, cy - 60 * s, x + 38 * s, cy + 16 * s),
            fill=(246, 226, 140),
            outline=(214, 186, 90),
            width=4,
        )
    for x, y in ((-150, 30), (40, 40), (220, 20)):
        draw.polygon(
            [
                (cx + (x - 40) * s, cy + (y - 20) * s),
                (cx + (x + 40) * s, cy + (y - 20) * s),
                (cx + x * s, cy + (y + 60) * s),
            ],
            fill=(214, 40, 60),
        )
    for i in range(40):
        x = cx + (-300 + (i * 37) % 600) * s
        y = cy + (-20 + (i * 53) % 70) * s
        draw.ellipse((x - 8 * s, y - 6 * s, x + 8 * s, y + 6 * s), fill=(190, 140, 70))


def tapioca(draw: ImageDraw.ImageDraw, cx: float, cy: float, s: float) -> None:
    w = 420 * s
    draw.ellipse((cx - w * 1.1, cy - 40 * s, cx + w * 1.1, cy + 260 * s), fill=(235, 235, 235))  # plate
    draw.chord(
        (cx - w, cy - 300 * s, cx + w, cy + 200 * s),
        0,
        180,
        fill=(255, 250, 240),
        outline=(226, 214, 190),
        width=6,
    )
    for i in range(6):
        x = cx - 300 * s + i * 120 * s
        draw.rounded_rectangle(
            (x - 45 * s, cy - 70 * s, x + 45 * s, cy - 20 * s), radius=10 * s, fill=(248, 210, 90)
        )


def pao_de_queijo(draw: ImageDraw.ImageDraw, cx: float, cy: float, s: float) -> None:
    draw.ellipse((cx - 460 * s, cy - 180 * s, cx + 460 * s, cy + 260 * s), fill=(150, 98, 60))  # wooden board
    for dx, dy in ((-190, -40), (10, -80), (200, -30), (-90, 110), (120, 110)):
        x, y, r = cx + dx * s, cy + dy * s, 115 * s
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(232, 176, 80))
        draw.ellipse((x - r * 0.55, y - r * 0.6, x + r * 0.1, y - r * 0.1), fill=(246, 214, 140))


def suco(draw: ImageDraw.ImageDraw, cx: float, cy: float, s: float) -> None:
    draw.polygon(
        [
            (cx - 200 * s, cy - 360 * s),
            (cx + 200 * s, cy - 360 * s),
            (cx + 150 * s, cy + 300 * s),
            (cx - 150 * s, cy + 300 * s),
        ],
        fill=(230, 240, 236),
    )
    draw.polygon(
        [
            (cx - 186 * s, cy - 250 * s),
            (cx + 186 * s, cy - 250 * s),
            (cx + 152 * s, cy + 280 * s),
            (cx - 152 * s, cy + 280 * s),
        ],
        fill=(232, 214, 96),
    )
    draw.line(
        [(cx + 60 * s, cy - 480 * s), (cx + 10 * s, cy + 100 * s)], fill=(214, 40, 60), width=int(22 * s)
    )
    for dx in (-330, 330):
        x, y = cx + dx * s, cy + 230 * s
        draw.ellipse((x - 90 * s, y - 90 * s, x + 90 * s, y + 90 * s), fill=(170, 190, 70))
        draw.ellipse((x - 40 * s, y - 60 * s, x, y - 20 * s), fill=(200, 214, 110))


def poster(painter: Painter, title: str, path: Path, *, top=GREEN, bottom=DARK_GREEN) -> None:
    image = background(WIDTH, HEIGHT, top, bottom)
    draw = ImageDraw.Draw(image)
    draw.text((WIDTH // 2, 220), title, font=font(72), fill=(255, 255, 255), anchor="mm")
    painter(draw, WIDTH / 2, HEIGHT / 2 + 40, 1.0)
    label(draw, WIDTH, HEIGHT)
    image.save(path, "JPEG", quality=85, optimize=True)


def logo(path: Path) -> None:
    image = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.ellipse((16, 16, 496, 496), fill=GREEN, outline=GOLD, width=18)
    draw.text((256, 236), "M", font=font(240), fill=GOLD, anchor="mm")
    draw.text((256, 390), "demo", font=font(56), fill=CREAM, anchor="mm")
    image.save(path, "PNG", optimize=True)


def video(out_mp4: Path, out_poster: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise SystemExit("ffmpeg not found; install it to generate the demo video")
    width, height, fps, seconds = 720, 1280, 24, 5
    with tempfile.TemporaryDirectory() as tmp:
        for frame in range(fps * seconds):
            t = frame / (fps * seconds)
            image = background(width, height, GREEN, DARK_GREEN)
            draw = ImageDraw.Draw(image)
            scale = 0.62 + 0.08 * math.sin(t * math.pi)
            for i in range(3):  # rising steam
                x = width / 2 + (i - 1) * 90
                y0 = height / 2 - 200 - ((t * 400 + i * 120) % 200)
                draw.arc((x - 30, y0 - 60, x + 30, y0 + 60), 200, 340, fill=(240, 240, 240), width=6)
            burger(draw, width / 2, height / 2 + 80, scale)
            draw.text((width / 2, 140), "Preparo na chapa", font=font(46), fill=(255, 255, 255), anchor="mm")
            label(draw, width, height, "Vídeo ilustrativo · dados fictícios")
            image.save(Path(tmp) / f"f{frame:04d}.png")
            if frame == 0:
                image.save(out_poster, "JPEG", quality=85, optimize=True)
        subprocess.run(  # noqa: S603 - fixed arguments, local tool
            [
                ffmpeg,
                "-y",
                "-loglevel",
                "error",
                "-framerate",
                str(fps),
                "-i",
                str(Path(tmp) / "f%04d.png"),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-profile:v",
                "main",
                "-crf",
                "30",
                "-movflags",
                "+faststart",
                "-an",
                str(out_mp4),
            ],
            check=True,
        )


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "seed_media"
    out.mkdir(parents=True, exist_ok=True)
    poster(burger, "Hambúrguer Artesanal", out / "hamburguer.jpg")
    poster(acai, "Bowl de Açaí", out / "bowl-acai.jpg", top=(92, 40, 86), bottom=(40, 16, 38))
    poster(tapioca, "Tapioca de Queijo", out / "tapioca.jpg", top=(180, 120, 50), bottom=(90, 56, 20))
    poster(pao_de_queijo, "Pão de Queijo", out / "pao-de-queijo.jpg", top=(120, 76, 40), bottom=(56, 34, 18))
    poster(suco, "Suco de Mangaba", out / "suco-mangaba.jpg", top=(70, 120, 60), bottom=(30, 60, 26))
    logo(out / "logo.png")
    video(out / "hamburguer-preparo.mp4", out / "hamburguer-preparo-capa.jpg")
    for path in sorted(out.iterdir()):
        if path.is_file() and not path.name.startswith("."):
            print(f"{path.name}: {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
