FROM python:3.11-slim AS builder

ARG NAVIMOW_BUILD_DATE=unknown
ARG NAVIMOW_GIT_COMMIT=unknown

WORKDIR /build
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN python -m pip install --no-cache-dir --prefix=/install .

FROM python:3.11-slim

ARG NAVIMOW_BUILD_DATE=unknown
ARG NAVIMOW_GIT_COMMIT=unknown

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    NAVIMOW_BUILD_DATE=${NAVIMOW_BUILD_DATE} \
    NAVIMOW_GIT_COMMIT=${NAVIMOW_GIT_COMMIT}

RUN groupadd --system navimow2mqtt && useradd --system --gid navimow2mqtt navimow2mqtt
COPY --from=builder /install /usr/local
RUN mkdir -p /app/data && chown -R navimow2mqtt:navimow2mqtt /app

USER navimow2mqtt
WORKDIR /app

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import os; os.kill(1, 0)"]

ENTRYPOINT ["navimow2mqtt"]
