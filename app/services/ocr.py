"""OCR Service for validating images and extracting text via PyTesseract."""

import io
import logging
from typing import Optional
from PIL import Image, UnidentifiedImageError
import pytesseract

from app.config import settings

logger = logging.getLogger(__name__)

# Configure pytesseract command path if non-default
if settings.tesseract_cmd != "tesseract":
    pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd


class OCRExtractionError(Exception):
    """Custom exception raised when OCR text extraction fails."""

    def __init__(self, message: str) -> None:
        self.message: str = message
        super().__init__(self.message)


class InvalidImageError(Exception):
    """Custom exception raised when uploaded file is not a valid image."""

    def __init__(self, message: str) -> None:
        self.message: str = message
        super().__init__(self.message)


def is_tesseract_available() -> bool:
    """Check whether Tesseract OCR engine binary is installed and executable.

    Returns:
        bool: True if Tesseract binary returns a version string, False otherwise.
    """
    try:
        pytesseract.get_tesseract_version()
        return True
    except (pytesseract.TesseractNotFoundError, Exception) as exc:
        logger.warning("Tesseract engine check failed: %s", exc)
        return False


def extract_text_from_image_bytes(
    file_bytes: bytes,
    filename: Optional[str] = None,
    language: Optional[str] = None,
) -> str:
    """Extract text content from raw image file bytes.

    Args:
        file_bytes: Raw bytes of the uploaded image file.
        filename: Optional original filename for log context.
        language: Optional Tesseract language code (defaults to config setting).

    Returns:
        str: Extracted and cleaned text string from the image.

    Raises:
        InvalidImageError: If the bytes cannot be parsed as a valid image.
        OCRExtractionError: If Tesseract fails during processing.
    """
    if not file_bytes or len(file_bytes) == 0:
        raise InvalidImageError("Uploaded file is empty.")

    max_size_bytes: int = settings.max_upload_size_mb * 1024 * 1024
    if len(file_bytes) > max_size_bytes:
        raise InvalidImageError(
            f"File size exceeds maximum limit of {settings.max_upload_size_mb} MB."
        )

    try:
        image: Image.Image = Image.open(io.BytesIO(file_bytes))
        image.verify()  # Verify image integrity
    except UnidentifiedImageError as exc:
        logger.error("Failed to identify image %s: %s", filename or "unnamed", exc)
        raise InvalidImageError(
            "Uploaded file is not a valid image format. Supported formats: PNG, JPEG, WEBP, BMP, TIFF."
        ) from exc
    except Exception as exc:
        logger.error("Corrupted image stream for %s: %s", filename or "unnamed", exc)
        raise InvalidImageError("Corrupted image file stream.") from exc

    # Re-open image stream after verify() as Pillow requires re-reading for pixel access
    try:
        image = Image.open(io.BytesIO(file_bytes))

        # Normalize image mode to RGB for OCR compatibility
        if image.mode not in ("RGB", "L"):
            image = image.convert("RGB")

        lang: str = language or settings.ocr_default_language
        extracted_text: str = pytesseract.image_to_string(image, lang=lang)

        # Return stripped text
        return extracted_text.strip()

    except pytesseract.TesseractNotFoundError as exc:
        logger.critical("Tesseract OCR executable not found on system: %s", exc)
        raise OCRExtractionError(
            "Tesseract OCR engine is not installed or configured on the server."
        ) from exc
    except pytesseract.TesseractError as exc:
        logger.error("Tesseract processing error for %s: %s", filename or "unnamed", exc)
        raise OCRExtractionError(f"Tesseract OCR processing failed: {exc}") from exc
    except Exception as exc:
        logger.error("Unexpected error during OCR processing for %s: %s", filename or "unnamed", exc)
        raise OCRExtractionError(f"An error occurred while processing image: {str(exc)}") from exc
