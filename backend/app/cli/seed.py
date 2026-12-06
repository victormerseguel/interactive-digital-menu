"""Seeds fictional demonstration data.

Usage (from backend/):
    .venv/bin/python -m app.cli.seed demo          # Mangaba Brunch & Burger (/m/mangaba)
    .venv/bin/python -m app.cli.seed performance   # 20 products x 3 slides (/m/mangaba-desempenho)

The owner account uses DEMO_OWNER_EMAIL / DEMO_OWNER_PASSWORD when set; otherwise a random
password is generated and printed once. Refuses to run with APP_ENV=production.
"""

from __future__ import annotations

import argparse
import io
import os
import secrets
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from app.application.demo_seed import DEMO, SeedServices, performance_spec, seed_restaurant
from app.infrastructure.config import get_settings
from app.infrastructure.database import build_engine, build_session_factory
from app.infrastructure.images import PillowImageProcessor
from app.infrastructure.security import Argon2PasswordHasher, JwtTokenService
from app.infrastructure.storage import S3MediaStorage
from app.infrastructure.uow import SqlAlchemyUnitOfWork

SEED_MEDIA_DIR = Path(__file__).resolve().parents[2] / "seed_media"


def load_seed_file(name: str) -> bytes:
    path = (SEED_MEDIA_DIR / name).resolve()
    if path.parent != SEED_MEDIA_DIR.resolve():
        raise ValueError(f"invalid seed media name: {name}")
    return path.read_bytes()


def performance_image(name: str) -> bytes:
    """Distinct 1080x1920 JPEGs (similar weight to real photos) generated in memory."""
    index = int(name.split("-")[1])
    variant = name.rsplit("-", 1)[1]
    hue = (index * 37 + (0 if variant == "a" else 18)) % 255
    image = Image.new("HSV", (1080, 1920), (hue, 120, 150)).convert("RGB")
    draw = ImageDraw.Draw(image)
    for i in range(0, 1920, 6):  # texture so the JPEG is not trivially compressible
        draw.line(
            [(0, i), (1080, (i * 7) % 1920)], fill=((hue + i) % 255, (i * 3) % 255, 180 - i % 90), width=2
        )
    font = ImageFont.load_default(size=96)
    draw.text((540, 960), f"{index:02d}{variant.upper()}", font=font, fill=(255, 255, 255), anchor="mm")
    output = io.BytesIO()
    image.save(output, "JPEG", quality=85)
    return output.getvalue()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Seeds fictional demonstration data.")
    parser.add_argument("dataset", choices=["demo", "performance"])
    parser.add_argument("--owner-email", default=None)
    args = parser.parse_args(argv)

    settings = get_settings()
    if settings.is_production:
        print("Refusing to seed demonstration data with APP_ENV=production.", file=sys.stderr)
        return 2

    spec = DEMO if args.dataset == "demo" else performance_spec()
    default_email = "demo@mangaba.example" if args.dataset == "demo" else "desempenho@mangaba.example"
    email = args.owner_email or os.environ.get("DEMO_OWNER_EMAIL") or default_email
    password = os.environ.get("DEMO_OWNER_PASSWORD") or secrets.token_urlsafe(12)

    storage = S3MediaStorage(settings)
    if settings.s3_auto_create_bucket:
        storage.ensure_bucket()
    session_factory = build_session_factory(build_engine(settings.database_url))
    services = SeedServices(
        uow_factory=lambda: SqlAlchemyUnitOfWork(session_factory),
        hasher=Argon2PasswordHasher(),
        tokens=JwtTokenService(settings.jwt_secret.get_secret_value()),
        storage=storage,
        images=PillowImageProcessor(),
        load_media=load_seed_file if args.dataset == "demo" else performance_image,
    )
    report = seed_restaurant(services, spec, owner_email=email, owner_password=password)

    print(f"Estabelecimento: {spec.name} (/m/{report.slug})")
    if report.restaurant_created:
        print(f"Conta do proprietário criada: {report.owner_email}")
        if not os.environ.get("DEMO_OWNER_PASSWORD"):
            print(f"Senha gerada (exibida apenas agora): {password}")
    else:
        print("Estabelecimento já existia; somente itens ausentes foram criados.")
    print(f"Categorias criadas: {len(report.categories_created)}")
    print(f"Produtos criados: {len(report.products_created)}")
    print(f"Publicações criadas e ativadas: {len(report.publications_created)}")
    print("Todos os dados são fictícios e servem apenas para demonstração.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
