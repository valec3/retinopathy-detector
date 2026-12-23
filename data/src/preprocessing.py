import cv2
import numpy as np


def crop_black_borders(image: np.ndarray, tol: int = 7) -> np.ndarray:
    """Recorta los bordes negros que rodean la fotografía circular de la retina."""
    if image.ndim == 2:
        mask = image > tol
        if not mask.any():
            return image
        return image[np.ix_(mask.any(1), mask.any(0))]

    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    mask = gray > tol
    if not mask.any():
        return image

    rows = mask.any(axis=1)
    cols = mask.any(axis=0)
    cropped = image[rows][:, cols]
    return cropped if cropped.size > 0 else image


def apply_ben_graham(image: np.ndarray, sigma_x: int = 10) -> np.ndarray:
    """
    Normalización de iluminación de Ben Graham para fotografías de fondo de ojo.
    Resalta microaneurismas, hemorragias y exudados reduciendo variaciones de cámara.
    """
    blurred = cv2.GaussianBlur(image, (0, 0), sigma_x)
    return cv2.addWeighted(image, 4.0, blurred, -4.0, 128.0)


def apply_clahe_green(image: np.ndarray, clip_limit: float = 2.0, grid_size: int = 8) -> np.ndarray:
    """Opcional: aplica CLAHE sobre el canal verde (mayor contraste vascular)."""
    out = image.copy()
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(grid_size, grid_size))
    out[:, :, 1] = clahe.apply(out[:, :, 1])
    return out


def preprocess_retina(
    image_rgb: np.ndarray,
    image_size: int = 224,
    use_ben_graham: bool = True,
    use_clahe: bool = False,
) -> np.ndarray:
    """Pipeline completo de preprocesamiento compartible entre Kaggle y backend."""
    img = crop_black_borders(image_rgb)
    img = cv2.resize(img, (image_size, image_size), interpolation=cv2.INTER_AREA)

    if use_clahe:
        img = apply_clahe_green(img)
    if use_ben_graham:
        img = apply_ben_graham(img, sigma_x=max(8, image_size // 22))

    return np.clip(img, 0, 255).astype(np.uint8)


def load_rgb_image(path: str) -> np.ndarray:
    """Carga una imagen desde disco en formato RGB."""
    bgr = cv2.imread(str(path))
    if bgr is None:
        raise FileNotFoundError(f"No se pudo leer la imagen: {path}")
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
