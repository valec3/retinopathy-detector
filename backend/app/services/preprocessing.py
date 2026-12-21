from io import BytesIO
from typing import Tuple

from PIL import Image, ImageOps, UnidentifiedImageError


class ImageValidationError(ValueError):
    """Error lanzado cuando el archivo subido no es una imagen válida."""


def decode_and_validate_image(raw_bytes: bytes) -> Image.Image:
    """Decodifica los bytes recibidos, corrige orientación EXIF y convierte a RGB."""
    if not raw_bytes:
        raise ImageValidationError("El archivo enviado está vacío.")

    try:
        with Image.open(BytesIO(raw_bytes)) as img:
            img.load()
            oriented = ImageOps.exif_transpose(img)
            return oriented.convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise ImageValidationError(
            "No se pudo leer la imagen. Verifica que el archivo sea JPG, PNG o WEBP válido."
        ) from exc


def preprocess_fundus_image(image: Image.Image, target_size: int = 224) -> Tuple[Image.Image, dict]:
    """
    Preprocesamiento base compartido entre inferencia y futuras mejoras de retina.

    En el Paso 3 (data/) aquí se incorporará exactamente el mismo recorte circular
    y mejora de contraste (Ben Graham / CLAHE) utilizado durante el entrenamiento
    en PyTorch para evitar train/serve skew.
    """
    orig_w, orig_h = image.size
    resized = image.resize((target_size, target_size), Image.Resampling.BILINEAR)
    metadata = {
        "original_size": (orig_w, orig_h),
        "processed_size": (target_size, target_size),
    }
    return resized, metadata
