# Medical OCR Backend

This is the FastAPI backend for the Medical OCR application.

## Development

To run locally (without Docker):

```bash
uv sync
uv run uvicorn main:app --host 0.0.0.0 --port 8000
```

## Production

For production environments, this backend is intended to be run via Docker Compose as configured in the root directory. The Docker environment automatically handles system dependencies, OpenCV OS libraries, and PaddleOCR setup.
