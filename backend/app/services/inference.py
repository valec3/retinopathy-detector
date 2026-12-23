import hashlib
import logging
import time
from abc import ABC, abstractmethod
from typing import List, Optional

from PIL import Image

from app.core.config import Settings
from app.schemas.prediction import (
    ClassProbability,
    ModelInfoResponse,
    PredictionResponse,
    TopPrediction,
)
from app.services.explainability import GradCamService
from app.services.preprocessing import assess_image_quality, preprocess_fundus_image

logger = logging.getLogger(__name__)


class BaseRetinaModel(ABC):
    """Contrato común para intercambiar fácilmente Mock, PyTorch u ONNX."""

    model_version: str
    mode: str
    is_loaded: bool = False

    @property
    @abstractmethod
    def labels(self) -> List[str]:
        """Etiquetas activas del modelo."""

    @abstractmethod
    def load(self) -> None:
        """Carga pesos del modelo en memoria (una sola vez en startup)."""

    @abstractmethod
    def predict(self, processed_image: Image.Image, filename: str) -> List[ClassProbability]:
        """Devuelve probabilidades ordenadas de mayor a menor."""


class MockRetinaModel(BaseRetinaModel):
    """Implementación simulada determinista mientras se integra el modelo real."""

    def __init__(self, version: str = "demo-simulada") -> None:
        self.model_version = version
        self.mode = "mock"
        self._labels = [
            "Clase A (referencia)",
            "Clase B (referencia)",
            "Clase C (referencia)",
        ]

    @property
    def labels(self) -> List[str]:
        return list(self._labels)

    def load(self) -> None:
        self.is_loaded = True
        logger.info("Modelo simulado inicializado (%s).", self.model_version)

    def predict(self, processed_image: Image.Image, filename: str) -> List[ClassProbability]:
        digest = hashlib.sha256(
            f"{filename}:{processed_image.size}:{processed_image.getpixel((0, 0))}".encode("utf-8")
        ).digest()

        raw = [
            42 + (digest[0] % 38),
            16 + (digest[1] % 26),
            8 + (digest[2] % 18),
        ]
        total = float(sum(raw))
        probs = [round(v / total, 4) for v in raw]

        residual = round(1.0 - sum(probs), 4)
        max_idx = probs.index(max(probs))
        probs[max_idx] = round(max(0.0, min(1.0, probs[max_idx] + residual)), 4)

        results = [
            ClassProbability(label=label, probability=prob)
            for label, prob in zip(self._labels, probs)
        ]
        results.sort(key=lambda item: item.probability, reverse=True)
        return results


class PyTorchRetinaModel(BaseRetinaModel):
    """
    Adaptador listo para conectar los pesos reales (.pt) entrenados en PyTorch.
    Mantiene la misma interfaz sin cambiar los endpoints HTTP.
    """

    def __init__(self, model_path: str, labels_path: str, version: str = "pytorch-v1") -> None:
        self.model_path = model_path
        self.labels_path = labels_path
        self.model_version = version
        self.mode = "pytorch"
        self._model = None
        self._labels: List[str] = []

    @property
    def labels(self) -> List[str]:
        return list(self._labels)

    def load(self) -> None:
        raise NotImplementedError(
            "PyTorchRetinaModel se activará cuando existan los pesos entrenados. "
            "Mientras tanto mantén USE_MOCK_MODEL=true."
        )

    def predict(self, processed_image: Image.Image, filename: str) -> List[ClassProbability]:
        raise NotImplementedError("Inferencia PyTorch pendiente de integración.")


class RetinaInferenceService:
    """Orquesta calidad de imagen, preprocesamiento, inferencia y Grad-CAM."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.model: BaseRetinaModel = self._build_model(settings)
        self.explainability = GradCamService(enabled=not settings.use_mock_model)

    @staticmethod
    def _build_model(settings: Settings) -> BaseRetinaModel:
        if settings.use_mock_model:
            return MockRetinaModel(version=settings.model_version)
        return PyTorchRetinaModel(
            model_path=settings.model_path,
            labels_path=settings.labels_path,
            version=settings.model_version,
        )

    def startup(self) -> None:
        self.model.load()

    def get_model_info(self) -> ModelInfoResponse:
        labels = self.model.labels
        return ModelInfoResponse(
            model_version=self.model.model_version,
            mode=self.model.mode,
            input_size=self.settings.image_size,
            num_classes=len(labels),
            labels=labels,
            gradcam_enabled=self.explainability.enabled,
            max_upload_mb=self.settings.max_upload_mb,
            allowed_formats=list(self.settings.allowed_content_types),
        )

    def analyze(
        self,
        image: Image.Image,
        filename: str,
        request_id: Optional[str] = None,
    ) -> PredictionResponse:
        start = time.perf_counter()

        quality = assess_image_quality(image)
        processed, _meta = preprocess_fundus_image(
            image=image,
            target_size=self.settings.image_size,
        )
        predictions = self.model.predict(processed_image=processed, filename=filename)
        top = predictions[0]

        gradcam_b64 = self.explainability.generate_base64(
            image=processed,
            target_class_index=0,
        )

        elapsed_ms = int((time.perf_counter() - start) * 1000)

        return PredictionResponse(
            request_id=request_id,
            model_version=self.model.model_version,
            inference_ms=elapsed_ms,
            top_prediction=TopPrediction(label=top.label, confidence=top.probability),
            predictions=predictions,
            image_quality=quality,
            gradcam_image_base64=gradcam_b64,
        )
