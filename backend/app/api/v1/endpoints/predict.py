import logging

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, status

from app.core.config import Settings, get_settings
from app.dependencies import get_inference_service
from app.schemas.prediction import ErrorResponse, PredictionResponse
from app.services.inference import RetinaInferenceService
from app.services.preprocessing import ImageValidationError, decode_and_validate_image

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Predicción"])


@router.post(
    "/predict",
    response_model=PredictionResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Imagen inválida o corrupta"},
        413: {"model": ErrorResponse, "description": "Archivo demasiado grande"},
        415: {"model": ErrorResponse, "description": "Formato MIME no soportado"},
    },
    summary="Analizar imagen de fondo de ojo",
)
async def predict_retinopathy(
    request: Request,
    file: UploadFile = File(..., description="Imagen de fondo de ojo (JPG, PNG o WEBP)"),
    settings: Settings = Depends(get_settings),
    service: RetinaInferenceService = Depends(get_inference_service),
) -> PredictionResponse:
    if file.content_type not in settings.allowed_content_types:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Formato no compatible. Sube una imagen JPG, PNG o WEBP.",
        )

    raw_bytes = await file.read()
    if len(raw_bytes) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"La imagen supera el límite máximo permitido de {settings.max_upload_mb} MB.",
        )

    try:
        image = decode_and_validate_image(raw_bytes)
    except ImageValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    request_id = getattr(request.state, "request_id", None)
    result = service.analyze(
        image=image,
        filename=file.filename or "upload.jpg",
        request_id=request_id,
    )
    logger.info(
        "Predicción completada | id=%s | file=%s | top=%s (%.3f) | quality=%s | latency=%dms",
        request_id,
        file.filename,
        result.top_prediction.label,
        result.top_prediction.confidence,
        result.image_quality.status if result.image_quality else "n/a",
        result.inference_ms,
    )
    return result
