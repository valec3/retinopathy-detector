import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.core.middleware import RequestContextMiddleware
from app.services.inference import RetinaInferenceService

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    settings = get_settings()
    setup_logging(debug=settings.debug)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        logger.info("Iniciando %s v%s...", settings.app_name, settings.app_version)
        inference_service = RetinaInferenceService(settings=settings)
        inference_service.startup()
        app.state.inference_service = inference_service
        yield
        logger.info("Cerrando %s.", settings.app_name)

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "API REST para inferencia de retinopatía a partir de imágenes de fondo de ojo. "
            "Arquitectura en capas con observabilidad, análisis de calidad de imagen y lista para PyTorch/Grad-CAM."
        ),
        lifespan=lifespan,
    )

    app.add_middleware(RequestContextMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID", "X-Process-Time-Ms"],
    )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        request_id = getattr(request.state, "request_id", None)
        logger.exception("Error inesperado | id=%s | error=%s", request_id, exc)
        return JSONResponse(
            status_code=500,
            content={
                "detail": "Error interno del servidor al procesar la solicitud.",
                "request_id": request_id,
            },
        )

    app.include_router(api_router, prefix=settings.api_v1_prefix)
    app.include_router(api_router, include_in_schema=False)

    @app.get("/", include_in_schema=False)
    async def root():
        return {
            "service": settings.app_name,
            "version": settings.app_version,
            "docs": "/docs",
            "health": f"{settings.api_v1_prefix}/health",
            "model_info": f"{settings.api_v1_prefix}/model/info",
        }

    return app


app = create_app()
