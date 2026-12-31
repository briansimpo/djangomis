
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app

WORKDIR /app

# System dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    libpango-1.0-0 \
    libpango1.0-dev \
    libcairo2 \
    libcairo2-dev \
    libffi-dev \
    libgdk-pixbuf-2.0-0 \
    libpangocairo-1.0-0 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies separately for better build caching
COPY requirements/production.txt /tmp/production.txt

RUN pip install --upgrade pip setuptools wheel \
    && pip install -r /tmp/production.txt

# Copy application source
COPY . .

# Create a non-root application user
RUN groupadd --system djangospice \
    && useradd --system \
        --gid djangospice \
        --home-dir /app \
        --no-create-home \
        djangospice \
    && mkdir -p \
        /app/media \
        /app/staticfiles \
        /app/tmp \
        /app/temp \
    && chown -R djangospice:djangospice \
        /app/media \
        /app/staticfiles \
        /app/tmp \
        /app/temp

# Container entrypoint
COPY docker/entrypoint.sh /entrypoint.sh

RUN chmod +x /entrypoint.sh

USER djangospice

ENTRYPOINT ["/entrypoint.sh"]
