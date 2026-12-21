import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.logging import setup_logging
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
            "Diseñada con arquitectura en capas, modo mock inicial y lista para integrar PyTorch/Grad-CAM."
        ),
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )

    # Rutas versionadas estándar de la industria (/api/v1/health, /api/v1/predict)
    app.include_router(api_router, prefix=settings.api_v1_prefix)

    # Alias sin prefijo (/health, /predict) para compatibilidad directa con el frontend actual
    app.include_router(api_router, include_in_schema=False)

    @app.get("/", include_in_schema=False)
    async def root():
        return {
            "service": settings.app_name,
            "version": settings.app_version,
            "docs": "/docs",
            "health": f"{settings.api_v1_prefix}/health",
        }

    return app


app = create_app()
