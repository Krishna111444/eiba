# CleanSight: FastAPI backend + static web frontend, CPU-only (no CUDA
# runtime assumed on the free deployment host). Local development still
# uses the RTX 5090 directly via uvicorn, outside Docker -- see README.
FROM python:3.11-slim

WORKDIR /app

# opencv-python-headless and torch need these at import time even without a GPU.
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt

COPY api/ api/
COPY cleansight/ cleansight/
COPY web/ web/
COPY configs/ configs/
COPY data/weights/ data/weights/
COPY data/evidence_library/ data/evidence_library/

# Writable scratch dir for per-scan temp files (see api/main.py).
RUN mkdir -p data/processed

EXPOSE 7860
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "7860"]
