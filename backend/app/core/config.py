from functools import lru_cache
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración centralizada de la API (variables de entorno / .env)."""

    app_name: str = "RetinaLens API"
    app_version: str = "0.1.0"
    api_v1_prefix: str = "/api/v1"
    debug: bool = False

    # Modo mock activo hasta entrenar e integrar el modelo PyTorch (Paso 3)
    use_mock_model: bool = True
    model_path: str = "../data/models/best_model.pt"
    labels_path: str = "../data/models/labels.json"
    model_version: str = "mock-v0 (sin entrenar)"
    image_size: int = 224

    # Seguridad y validación de archivos
    max_upload_mb: int = 10
    allowed_content_types: List[str] = ["image/jpeg", "image/png", "image/webp"]

    # CORS (separado por comas en .env para producción / AWS Amplify)
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        raw = self.cors_origins.strip()
        if raw == "*":
            return ["*"]
        return [origin.strip() for origin in raw.split(",") if origin.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    @field_validator("image_size")
    @classmethod
    def validate_image_size(cls, value: int) -> int:
        if value < 64 or value > 1024:
            raise ValueError("image_size debe estar entre 64 y 1024 px.")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
