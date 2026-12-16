import io

from PIL import Image, ImageOps, UnidentifiedImageError

from app import config

try:
    from pillow_heif import register_heif_opener

    register_heif_opener()
except ImportError:  # HEIC optionnel
    pass

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP", "HEIF", "HEIC"}


class InvalidImageError(Exception):
    """Image invalide ; le message est destiné à l'utilisateur (français)."""


def prepare_image(data: bytes) -> bytes:
    """Valide l'image, la redimensionne et renvoie un JPEG prêt pour le VLM."""
    if not data:
        raise InvalidImageError("Le fichier envoyé est vide.")
    if len(data) > config.MAX_UPLOAD_BYTES:
        mo = config.MAX_UPLOAD_BYTES // (1024 * 1024)
        raise InvalidImageError(f"L'image est trop volumineuse (maximum {mo} Mo).")
    try:
        with Image.open(io.BytesIO(data)) as img:
            if img.format not in ALLOWED_FORMATS:
                raise InvalidImageError(
                    "Format non pris en charge. Utilisez une image JPEG, PNG, WebP ou HEIC."
                )
            img = ImageOps.exif_transpose(img)
            img = img.convert("RGB")
    except InvalidImageError:
        raise
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise InvalidImageError(
            "Impossible de lire l'image. Le fichier est peut-être corrompu ou d'un format non pris en charge."
        )

    img.thumbnail((config.MAX_IMAGE_SIDE, config.MAX_IMAGE_SIDE), Image.Resampling.LANCZOS)
    out = io.BytesIO()
    img.save(out, format="JPEG", quality=85)
    return out.getvalue()
