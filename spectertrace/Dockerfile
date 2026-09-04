# syntax=docker/dockerfile:1.6
# SpecterTrace Phase 2 — local Docker image
# Stage 1: build Python wheels in a heavyweight builder
# Stage 2: copy into a lean runtime with Playwright's chromium deps preinstalled
# Build:   docker compose build
# Run:     docker compose up
# Open:    http://localhost:8501

ARG PYTHON_VERSION=3.10.14

# ---------- Stage 1: build wheels ----------
FROM python:${PYTHON_VERSION}-slim-bookworm AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONDONTWRITEBYTECODE=1

# Build deps for opencv-headless, insightface (onnxruntime needs libgomp), lxml
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    libgl1 \
    libglib2.0-0 \
    libgomp1 \
    libxml2-dev \
    libxslt1-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build
COPY requirements.txt .
RUN python -m venv /opt/venv \
 && /opt/venv/bin/pip install --upgrade pip wheel setuptools \
 && /opt/venv/bin/pip install -r requirements.txt

# ---------- Stage 2: runtime ----------
# mcr.microsoft.com/playwright provides chromium + all its system libs preinstalled.
# This is the most reliable way to ship Playwright in a container.
FROM mcr.microsoft.com/playwright/python:v1.44.0-jammy AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    PYTHONPATH=/app \
    STREAMLIT_SERVER_PORT=8501 \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

# Runtime libs for insightface/opencv (smaller than build stage's set)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy the prebuilt venv from the builder stage
COPY --from=builder /opt/venv /opt/venv

# Non-root user (Playwright base image already has 'pwuser' uid=1000)
WORKDIR /app
COPY --chown=pwuser:pwuser . /app

# insightface downloads models on first use → mount /home/pwuser/.insightface as a volume
# so models survive container rebuilds. Compose handles that.
RUN mkdir -p /home/pwuser/.insightface && chown -R pwuser:pwuser /home/pwuser/.insightface

USER pwuser

EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD curl -fsS http://localhost:8501/_stcore/health || exit 1

CMD ["streamlit", "run", "app/ui/streamlit_app.py"]