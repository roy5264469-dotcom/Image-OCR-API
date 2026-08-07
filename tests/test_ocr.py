"""Unit and integration tests for Image OCR API."""

import io
from PIL import Image, ImageDraw, ImageFont
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def create_test_image_bytes(text: str = "SAMPLE OCR") -> bytes:
    """Helper utility to generate a clear in-memory PNG image containing text.

    Args:
        text: String content to render onto image.

    Returns:
        bytes: Raw PNG bytes.
    """
    img = Image.new("RGB", (400, 150), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)
    # Draw text cleanly with margin
    draw.text((40, 50), text, fill=(0, 0, 0))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def test_health_check_endpoint() -> None:
    """Test health check route returns healthy status and tesseract state."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "tesseract_available" in data
    assert data["tesseract_available"] is True


def test_ocr_extraction_success() -> None:
    """Test valid image upload returns status 200 and expected JSON payload {"text": "..."}."""
    test_text = "SAMPLE OCR"
    img_bytes = create_test_image_bytes(test_text)

    files = {"file": ("test.png", img_bytes, "image/png")}
    response = client.post("/api/v1/ocr", files=files)

    assert response.status_code == 200
    data = response.json()
    assert "text" in data
    assert isinstance(data["text"], str)
    # Compare OCR output without whitespace differences
    extracted = "".join(data["text"].split()).upper()
    expected = "".join(test_text.split()).upper()
    assert expected in extracted


def test_ocr_invalid_mime_type() -> None:
    """Test upload with unallowed MIME type returns 400 Bad Request."""
    files = {"file": ("document.txt", b"Hello world text", "text/plain")}
    response = client.post("/api/v1/ocr", files=files)

    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "Invalid file type" in data["detail"]


def test_ocr_corrupted_image() -> None:
    """Test uploading invalid non-image content with image MIME type returns 400 Bad Request."""
    files = {"file": ("fake.png", b"NOT_A_REAL_IMAGE_HEADER_BYTES", "image/png")}
    response = client.post("/api/v1/ocr", files=files)

    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "not a valid image format" in data["detail"]


def test_ocr_empty_file() -> None:
    """Test uploading an empty image file returns 400 Bad Request."""
    files = {"file": ("empty.png", b"", "image/png")}
    response = client.post("/api/v1/ocr", files=files)

    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "empty" in data["detail"]
