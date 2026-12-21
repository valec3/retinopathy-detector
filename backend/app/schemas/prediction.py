from typing import List, Optional

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(..., examples=["ok"])
    service: str = Field(..., examples=["RetinaLens API"])
    version: str = Field(..., examples=["0.1.0"])
    mode: str = Field(..., examples=["mock", "pytorch"])
    model_loaded: bool
    model_version: str


class ClassProbability(BaseModel):
    label: str = Field(..., description="Nombre de la clase (dinámico según el modelo)")
    probability: float = Field(..., ge=0.0, le=1.0, description="Probabilidad estimada entre 0 y 1")


class TopPrediction(BaseModel):
    label: str
    confidence: float = Field(..., ge=0.0, le=1.0)


class PredictionResponse(BaseModel):
    model_version: str
    inference_ms: int = Field(..., ge=0)
    top_prediction: TopPrediction
    predictions: List[ClassProbability] = Field(
        ..., description="Lista ordenada de mayor a menor probabilidad (admite N clases)"
    )
    gradcam_image_base64: Optional[str] = Field(
        default=None,
        description="Imagen PNG codificada en Base64 del mapa Grad-CAM (null en modo mock)",
    )


class ErrorResponse(BaseModel):
    detail: str
