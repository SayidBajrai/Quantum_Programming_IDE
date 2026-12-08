# Quanta Studio — reproducible Linux container
FROM python:3.12-slim-bookworm

RUN apt-get update && apt-get install -y --no-install-recommends \
    nodejs npm \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY package.json package-lock.json tsconfig.json ./
COPY scripts ./scripts
COPY frontend ./frontend
COPY backend ./backend
COPY config.json quanta_studio_entry.py pyproject.toml README.md LICENSE ./
COPY resources ./resources

RUN pip install --no-cache-dir -r backend/requirements.txt \
    && npm ci \
    && python scripts/ensure_frontend.py --force \
    && pip install --no-cache-dir -e .

ENV QUANTAS_HOST=0.0.0.0
ENV QUANTAS_PORT=5010
ENV QUANTAS_DEBUG=0
# Bind 0.0.0.0 inside containers so port mapping works; host default remains 127.0.0.1.
EXPOSE 5010

CMD ["quantastudio"]
