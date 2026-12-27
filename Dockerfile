# Stage 1: Build Tailwind CSS
FROM node:22-bookworm-slim AS frontend

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY tailwind.config.js ./
COPY src/static/css/input.css ./src/static/css/
COPY src/templates ./src/templates
COPY src/static/js ./src/static/js

RUN npm run build:css

# Stage 2: Python application
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# System dependencies for mysqlclient + Node.js for CSS rebuilds with volume mounts
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    default-libmysqlclient-dev \
    pkg-config \
    curl \
    ca-certificates \
    gnupg \
    && curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt requirements-dev.txt requirements-ai.txt ./
RUN pip install -r requirements-dev.txt && pip install -r requirements-ai.txt

COPY . .

# Frontend build artifacts and tooling (supports `npm run build:css` on container start)
COPY --from=frontend /app/node_modules ./node_modules
COPY --from=frontend /app/src/static/css/main.css ./src/static/css/main.css

ENV PYTHONPATH=/app:/app/src
ENV DJANGO_SETTINGS_MODULE=config.settings.development

EXPOSE 8002

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8002", "--chdir", "src", "--workers", "2", "--timeout", "120"]
