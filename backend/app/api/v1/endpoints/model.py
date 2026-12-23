from fastapi import APIRouter, Depends

from app.dependencies import get_inference_service
from app.schemas.prediction import ModelInfoResponse
from app.services.inference import RetinaInferenceService

router = APIRouter(tags=["Modelo"])


@router.get("/model/info", response_model=ModelInfoResponse, summary="Metadatos del modelo activo")
async def get_model_info(
    service: RetinaInferenceService = Depends(get_inference_service),
) -> ModelInfoResponse:
    return service.get_model_info()
