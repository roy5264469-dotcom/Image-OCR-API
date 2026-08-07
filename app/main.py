"""FastAPI Main Application Entrypoint for Image OCR API."""

import logging
from typing import Annotated

from fastapi import FastAPI, File, Form, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.schemas import ErrorResponse, HealthResponse, OCRResponse
from app.services.ocr import (
    InvalidImageError,
    OCRExtractionError,
    extract_text_from_image_bytes,
    is_tesseract_available,
)

# Configure logging format
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("ocr_api")

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Production-ready Image OCR API for extracting text from images using Tesseract OCR. "
        "Returns JSON payload formatted as `{\"text\": \"...\"}`."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
)

# Enable CORS for cross-origin integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static asset directory
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/", include_in_schema=False)
async def serve_index() -> FileResponse:
    """Serve the interactive web interface.

    Returns:
        FileResponse: HTML index file.
    """
    return FileResponse("app/static/index.html")


@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["System"],
    summary="Health check status",
)
async def health_check() -> HealthResponse:
    """Check API operational health and Tesseract OCR engine availability.

    Returns:
        HealthResponse: Health status object.
    """
    tesseract_ok: bool = is_tesseract_available()
    status_str: str = "healthy" if tesseract_ok else "degraded"
    return HealthResponse(
        status=status_str,
        version=settings.app_version,
        tesseract_available=tesseract_ok,
    )


@app.post(
    "/api/v1/ocr",
    response_model=OCRResponse,
    responses={
        status.HTTP_200_OK: {
            "model": OCRResponse,
            "description": "Text successfully extracted from uploaded image.",
        },
        status.HTTP_400_BAD_REQUEST: {
            "model": ErrorResponse,
            "description": "Invalid file format, empty upload, or size limit exceeded.",
        },
        status.HTTP_500_INTERNAL_SERVER_ERROR: {
            "model": ErrorResponse,
            "description": "OCR processing engine failure.",
        },
    },
    tags=["OCR"],
    summary="Upload image and extract text",
)
async def upload_image_and_extract_ocr(
    file: Annotated[UploadFile, File(description="Image file (PNG, JPEG, WEBP, BMP, TIFF)")],
    language: Annotated[str | None, Form(description="OCR language code (default 'eng')")] = None,
) -> OCRResponse:
    """Upload an image file, extract text via OCR, and return standard JSON response `{"text": "..."}`.

    Args:
        file: Uploaded image file binary.
        language: Optional Tesseract language code.

    Returns:
        OCRResponse: JSON response containing extracted text string.

    Raises:
        HTTPException: HTTP 400 for bad input/unsupported image, or HTTP 500 for server extraction errors.
    """
    if not file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No file was uploaded.",
        )

    # Validate MIME type if content_type is available
    if file.content_type and file.content_type not in settings.allowed_mime_types:
        logger.warning(
            "Rejected upload '%s' with disallowed MIME type: %s",
            file.filename,
            file.content_type,
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Invalid file type '{file.content_type}'. "
                f"Supported types: {', '.join(sorted(settings.allowed_mime_types))}"
            ),
        )

    try:
        content: bytes = await file.read()
        extracted_text: str = extract_text_from_image_bytes(
            file_bytes=content,
            filename=file.filename,
            language=language,
        )
        return OCRResponse(text=extracted_text)

    except InvalidImageError as exc:
        logger.warning("Invalid image upload '%s': %s", file.filename, exc.message)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=exc.message,
        ) from exc
    except OCRExtractionError as exc:
        logger.error("OCR extraction failure for '%s': %s", file.filename, exc.message)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=exc.message,
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected error during file processing: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An internal server error occurred while processing the image.",
        ) from exc
