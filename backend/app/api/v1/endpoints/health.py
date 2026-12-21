from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.dependencies import get_inference_service
from app.schemas.prediction import HealthResponse
from app.services.inference import RetinaInferenceService

router = APIRouter(tags=["Salud"])


@router.get("/health", response_model=HealthResponse, summary="Estado del servicio")
async def health_check(
    settings: Settings = Depends(get_settings),
    service: RetinaInferenceService = Depends(get_inference_service),
) -> HealthResponse:
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        version=settings.app_version,
        mode=service.model.mode,
        model_loaded=service.model.is_loaded,
        model_version=service.model.model_version,
    )
