from typing import Optional

from PIL import Image


class GradCamService:
    """
    Interfaz para la generación de mapas de atención Grad-CAM.

    En modo mock devuelve None. Cuando se integre el modelo real de PyTorch
    en el Paso 3, este servicio generará el overlay PNG en Base64 a partir
    de los gradientes de la última capa convolucional.
    """

    def __init__(self, enabled: bool = False) -> None:
        self.enabled = enabled

    def generate_base64(self, image: Image.Image, target_class_index: int) -> Optional[str]:
        if not self.enabled:
            return None
        # Hook reservado para Grad-CAM real (Paso 3: PyTorch + OpenCV).
        return None
