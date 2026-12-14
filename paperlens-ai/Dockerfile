# PaperLens AI — production container
# python:3.11-slim matches the required runtime and provides Chroma's native wheel.
FROM python:3.11-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    HF_HOME=/app/data/runtime/hf_cache \
    SENTENCE_TRANSFORMERS_HOME=/app/data/runtime/st_cache \
    STREAMLIT_SERVER_PORT=8501 \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
    DATA_DIR=/app/data \
    CHROMA_DIR=/app/data/chroma \
    UPLOAD_DIR=/app/data/uploads \
    PAPERLENS_DB=/app/data/paperlens.db

# curl is needed for the container health check; build tools are required by
# chroma-hnswlib when no binary wheel matches the platform.
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt ./
# CPU-only PyTorch keeps the image small (no CUDA payload); Sentence-Transformers
# simply uses CPU inference for the all-MiniLM-L6-v2 embedding model.
RUN pip install --upgrade pip \
    && pip install --index-url https://download.pytorch.org/whl/cpu torch \
    && pip install -r requirements.txt

# Pre-download the default embedding model so the container never needs network at runtime.
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

COPY . .

# Non-root runtime user with ownership of the persistent volume mount point.
RUN groupadd --system --gid 1000 appuser \
    && useradd --system --uid 1000 --gid appuser --create-home appuser \
    && mkdir -p /app/data/uploads /app/data/chroma /app/data/runtime /app/data/sample_papers \
    && chown -R appuser:appuser /app/data /app

USER appuser

EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=10s --start-period=90s --retries=3 \
    CMD curl --fail --silent http://127.0.0.1:8501/_stcore/health || exit 1

CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
