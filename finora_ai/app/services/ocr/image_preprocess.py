import io
import logging
from typing import Tuple

from PIL import Image, ImageOps

logger = logging.getLogger("ImagePreprocess")


def optimize_receipt_image(
    image_bytes: bytes,
    max_dim: int = 1280,
    quality: int = 82,
) -> Tuple[bytes, str]:
    """
    Normalizes camera receipt images before OCR:
    - Applies EXIF orientation so rotated mobile photos are upright.
    - Converts to RGB and downscales large photos proportionally to `max_dim`.
    - Re-encodes as optimized JPEG to shrink 4-10MB photos to ~120-250KB.
    Falls back to original bytes if Pillow cannot decode the input.
    """
    if not image_bytes:
        return image_bytes, "image/jpeg"

    try:
        with Image.open(io.BytesIO(image_bytes)) as img:
            img = ImageOps.exif_transpose(img)
            if img.mode not in ("RGB", "L"):
                img = img.convert("RGB")
            elif img.mode == "L":
                img = img.convert("RGB")

            w, h = img.size
            longest = max(w, h)
            if longest > max_dim and max_dim > 0:
                scale = max_dim / float(longest)
                new_size = (max(1, int(w * scale)), max(1, int(h * scale)))
                resample = getattr(Image, "Resampling", Image).LANCZOS
                img = img.resize(new_size, resample)

            out = io.BytesIO()
            img.save(out, format="JPEG", quality=quality, optimize=True)
            return out.getvalue(), "image/jpeg"
    except Exception as e:
        logger.debug("Image preprocessing skipped (%s), using original bytes", e)
        return image_bytes, "image/jpeg"
