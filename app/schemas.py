"""Pydantic schemas for API request and response validation."""

from pydantic import BaseModel, Field


class OCRResponse(BaseModel):
    """Successful OCR text extraction payload matching exact client specification.

    Attributes:
        text: Extracted text content from the uploaded image.
    """

    text: str = Field(
        ...,
        description="Extracted text content from the uploaded image.",
        examples=["Hello World! 123"],
    )


class ErrorResponse(BaseModel):
    """Standardized API error response payload.

    Attributes:
        detail: Human-readable error description.
    """

    detail: str = Field(
        ...,
        description="Detailed error explanation.",
        examples=["Uploaded file must be a valid image format (PNG, JPEG, WEBP, BMP, TIFF)."],
    )


class HealthResponse(BaseModel):
    """Health check status response payload.

    Attributes:
        status: Application health status ('healthy' or 'unhealthy').
        version: Service semantic version.
        tesseract_available: True if Tesseract OCR binary is reachable.
    """

    status: str = Field(..., description="Application operational status.", examples=["healthy"])
    version: str = Field(..., description="API version.", examples=["1.0.0"])
    tesseract_available: bool = Field(
        ..., description="Availability of tesseract OCR executable.", examples=[True]
    )
