# =============================================================
# VoiceboxJP — All-in-one production Dockerfile for Fly.io
# Runs: VOICEVOX engine + FastAPI backend + Astro static frontend
# =============================================================

# ─── Stage 1: Build Astro frontend ───
FROM node:22-slim AS frontend-builder
WORKDIR /build
COPY web/package*.json ./
RUN npm ci --ignore-scripts
COPY web/ ./
RUN npm run build


# ─── Stage 2: Production image (based on VOICEVOX engine) ───
FROM voicevox/voicevox_engine:cpu-ubuntu20.04-latest

USER root

# Install Python 3.11, Nginx, Supervisor
RUN apt-get update && \
    apt-get install -y --no-install-recommends software-properties-common && \
    add-apt-repository -y ppa:deadsnakes/ppa && \
    apt-get update && \
    apt-get install -y --no-install-recommends \
        python3.11 python3.11-venv python3.11-distutils \
        nginx supervisor curl ffmpeg && \
    rm -rf /var/lib/apt/lists/* && \
    curl -sS https://bootstrap.pypa.io/get-pip.py | python3.11

WORKDIR /app

# Install Python dependencies (FastAPI, uvicorn, etc.)
COPY pyproject.toml ./
RUN python3.11 -m pip install --no-cache-dir .

# Copy application code
COPY voiceflow/ ./voiceflow/
RUN python3.11 -m pip install --no-cache-dir -e .

# Copy built Astro frontend from Stage 1
COPY --from=frontend-builder /build/dist /app/static

# Copy deployment configs
COPY deploy/nginx.conf /etc/nginx/nginx.conf
COPY deploy/supervisord.conf /etc/supervisor/conf.d/app.conf

# Remove default nginx site
RUN rm -f /etc/nginx/sites-enabled/default

EXPOSE 8080

CMD ["supervisord", "-n", "-c", "/etc/supervisor/conf.d/app.conf"]
