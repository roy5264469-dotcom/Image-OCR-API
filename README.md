# Image OCR API & Web Application

A production-ready Python API service built with **FastAPI**, **Pydantic**, and **Tesseract OCR**. It allows users to upload image files, extracts text content via OCR, and returns a clean JSON payload formatted as:

```json
{
  "text": "Extracted text content..."
}
```

Includes an interactive web interface with drag-and-drop file upload, live image preview, dual text/JSON viewers, and one-click copy to clipboard.

---

## Features

- **Standardized JSON Schema**: Returns exact `{ "text": "..." }` response structure.
- **Robust Image Validation**: Validates headers, MIME types, and file corruption using Pillow.
- **Interactive Web Interface**: Beautiful glassmorphism UI with image preview and real-time response rendering.
- **OpenAPI & Swagger Documentation**: Automatically generated interactive API docs accessible at `/docs`.
- **System Health Checks**: `GET /health` endpoint monitoring Tesseract engine state.
- **Automated Test Suite**: Complete unit & integration tests using `pytest`.

---

## Prerequisites

- **Python 3.11+**
- **Tesseract OCR Engine**:
  - Ubuntu/Debian: `sudo apt-get install tesseract-ocr`
  - macOS: `brew install tesseract`

---

## Quick Start

### 1. Create Virtual Environment & Install Dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Start API Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Access:
- **Web App**: [http://localhost:8000](http://localhost:8000)
- **Interactive Swagger Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Healthcheck Endpoint**: [http://localhost:8000/health](http://localhost:8000/health)

---

## API Reference

### `POST /api/v1/ocr`

Upload an image file and extract text content via OCR.

#### Request
- **Content-Type**: `multipart/form-data`
- **Body**:
  - `file`: Image file (`PNG`, `JPEG`, `WEBP`, `BMP`, `TIFF`).
  - `language` *(optional)*: Tesseract language code (e.g. `eng`).

#### Response (`200 OK`)
```json
{
  "text": "Hello World"
}
```

#### Example `curl` Request

```bash
curl -X POST "http://localhost:8000/api/v1/ocr" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/sample_image.png"
```

---

## Running Automated Tests

Run the pytest test suite:

```bash
pytest tests/ -v
```

---

## License

MIT License.
