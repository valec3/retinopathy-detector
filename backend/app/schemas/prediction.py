from typing import List, Optional

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(..., examples=["ok"])
    service: str = Field(..., examples=["RetinaLens API"])
    version: str = Field(..., examples=["0.1.0"])
    mode: str = Field(..., examples=["mock", "pytorch"])
    model_loaded: bool
    model_version: str


class ModelInfoResponse(BaseModel):
    model_version: str
    mode: str
    input_size: int
    num_classes: int
    labels: List[str]
    gradcam_enabled: bool
    max_upload_mb: int
    allowed_formats: List[str]


class ImageQuality(BaseModel):
    width: int = Field(..., ge=1)
    height: int = Field(..., ge=1)
    aspect_ratio: float = Field(..., gt=0)
    brightness: float = Field(..., ge=0.0, le=255.0, description="Brillo promedio (0-255)")
    contrast: float = Field(..., ge=0.0, description="Desviación estándar de luminancia")
    status: str = Field(..., description="ok | warning")
    notes: List[str] = Field(default_factory=list)


class ClassProbability(BaseModel):
    label: str = Field(..., description="Nombre de la clase (dinámico según el modelo)")
    probability: float = Field(..., ge=0.0, le=1.0, description="Probabilidad estimada entre 0 y 1")


class TopPrediction(BaseModel):
    label: str
    confidence: float = Field(..., ge=0.0, le=1.0)


class PredictionResponse(BaseModel):
    request_id: Optional[str] = None
    model_version: str
    inference_ms: int = Field(..., ge=0)
    top_prediction: TopPrediction
    predictions: List[ClassProbability] = Field(
        ..., description="Lista ordenada de mayor a menor probabilidad (admite N clases)"
    )
    image_quality: Optional[ImageQuality] = None
    gradcam_image_base64: Optional[str] = Field(
        default=None,
        description="Imagen PNG codificada en Base64 del mapa Grad-CAM (null en modo demo)",
    )


class ErrorResponse(BaseModel):
    detail: str
    request_id: Optional[str] = None
