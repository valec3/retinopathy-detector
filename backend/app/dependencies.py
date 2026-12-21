from fastapi import Request

from app.services.inference import RetinaInferenceService


def get_inference_service(request: Request) -> RetinaInferenceService:
    """Inyecta el servicio de inferencia cargado en app.state durante lifespan."""
    return request.app.state.inference_service
