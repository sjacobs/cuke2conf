# ------------------------------
# Stage 1: Build (Wheel bauen)
# ------------------------------
FROM python:3.12-slim AS build
ENV PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_NO_CACHE_DIR=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends build-essential && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY pyproject.toml README.md LICENSE /app/
COPY src/ /app/src/
RUN python -m pip install --upgrade build && python -m build   # erzeugt dist/<paket>-<version>-py3-none-any.whl

# ------------------------------
# Stage 2: Runtime (schlank)
# ------------------------------
FROM python:3.12-slim
ENV PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_NO_CACHE_DIR=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
ARG APP_USER=cuke
ARG APP_UID=10001
RUN adduser --disabled-password --gecos "" --uid ${APP_UID} ${APP_USER}
WORKDIR /work

# Wichtig: Original-Dateinamen beibehalten
COPY --from=build /app/dist/*.whl /tmp/

# 1) Wheel installieren (per Glob)
# 2) Optional: requests für --publish (entspricht eurem [publish]-Extra)
RUN python -m pip install --no-cache-dir /tmp/*.whl \
 && python -m pip install --no-cache-dir "requests>=2.31,<3" \
 && rm -f /tmp/*.whl

ENV CONFLUENCE_BASE_URL="" \
    CONFLUENCE_USER="" \
    CONFLUENCE_TOKEN=""
USER ${APP_USER}
ENTRYPOINT ["cuke2conf"]
CMD ["--help"]
