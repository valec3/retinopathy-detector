from io import BytesIO
from typing import Tuple

from PIL import Image, ImageOps, ImageStat, UnidentifiedImageError

from app.schemas.prediction import ImageQuality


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


def assess_image_quality(image: Image.Image) -> ImageQuality:
    """Calcula métricas reales de calidad sobre la fotografía de fondo de ojo."""
    width, height = image.size
    aspect_ratio = round(width / max(height, 1), 2)

    gray = image.convert("L")
    stat = ImageStat.Stat(gray)
    brightness = round(float(stat.mean[0]), 1)
    contrast = round(float(stat.stddev[0]), 1)

    notes = []
    if width < 224 or height < 224:
        notes.append("Resolución baja (< 224 px): puede afectar la precisión.")
    if brightness < 32:
        notes.append("Imagen muy oscura: verifica la iluminación del fondo de ojo.")
    elif brightness > 215:
        notes.append("Imagen sobreexpuesta: podría perder detalle vascular.")
    if contrast < 18:
        notes.append("Contraste bajo: se recomienda mejorar la captura.")

    status = "warning" if notes else "ok"
    if not notes:
        notes.append("Condiciones adecuadas de resolución, brillo y contraste.")

    return ImageQuality(
        width=width,
        height=height,
        aspect_ratio=aspect_ratio,
        brightness=brightness,
        contrast=contrast,
        status=status,
        notes=notes,
    )


def preprocess_fundus_image(image: Image.Image, target_size: int = 224) -> Tuple[Image.Image, dict]:
    """
    Preprocesamiento base compartido entre inferencia y futuras mejoras de retina.

    En el entrenamiento PyTorch se incorporará el recorte circular y mejora
    de contraste (Ben Graham / CLAHE) manteniendo consistencia train/serve.
    """
    orig_w, orig_h = image.size
    resized = image.resize((target_size, target_size), Image.Resampling.BILINEAR)
    metadata = {
        "original_size": (orig_w, orig_h),
        "processed_size": (target_size, target_size),
    }
    return resized, metadata
