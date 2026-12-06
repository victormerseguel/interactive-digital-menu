"""Image decoding and re-encoding with Pillow.

Re-encoding strips metadata (EXIF/GPS), neutralizes payloads appended to the file and
reduces size for faster loading on mobile networks.
"""

import io
import warnings

from PIL import Image, ImageOps, UnidentifiedImageError

from app.application.ports import ProcessedImage
from app.domain.exceptions import DomainValidationError
from app.domain.media import MAX_IMAGE_PIXELS, MAX_IMAGE_SIDE

Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS
WEBP_QUALITY = 82


class PillowImageProcessor:
    def process(self, data: bytes) -> ProcessedImage:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with Image.open(io.BytesIO(data)) as probe:
                    probe.verify()
                image = Image.open(io.BytesIO(data))
                image.load()
        except (
            UnidentifiedImageError,
            OSError,
            SyntaxError,
            Image.DecompressionBombError,
            Image.DecompressionBombWarning,
        ):
            raise DomainValidationError("Não foi possível ler a imagem enviada.", field="file") from None

        image = ImageOps.exif_transpose(image)
        if image.mode not in ("RGB", "RGBA"):
            image = image.convert("RGBA" if "A" in image.getbands() else "RGB")
        image.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE), Image.Resampling.LANCZOS)

        output = io.BytesIO()
        image.save(output, format="WEBP", quality=WEBP_QUALITY, method=4)
        return ProcessedImage(
            data=output.getvalue(),
            mime_type="image/webp",
            extension="webp",
            width=image.width,
            height=image.height,
        )
