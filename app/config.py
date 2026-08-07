"""Application configuration settings using Pydantic."""

from typing import Set
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration parameters.

    Attributes:
        app_name: Title of the FastAPI application.
        app_version: Current semantic version of the service.
        tesseract_cmd: Path to tesseract executable if non-standard.
        max_upload_size_mb: Maximum allowed upload file size in Megabytes.
        allowed_mime_types: Set of allowed image MIME types.
        ocr_default_language: Default OCR language code (e.g. 'eng').
    """

    app_name: str = "Image OCR API"
    app_version: str = "1.0.0"
    tesseract_cmd: str = "tesseract"
    max_upload_size_mb: int = 10
    allowed_mime_types: Set[str] = {
        "image/png",
        "image/jpeg",
        "image/jpg",
        "image/webp",
        "image/bmp",
        "image/tiff",
    }
    ocr_default_language: str = "eng"

    class Config:
        """Pydantic configuration settings."""

        env_prefix = "OCR_"


settings: Settings = Settings()
