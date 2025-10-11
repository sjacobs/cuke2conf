# ------------------------------
# Stage 1: Build (Wheel bauen)
# ------------------------------
FROM python:alpine AS build
ENV PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_NO_CACHE_DIR=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apk --no-cache upgrade \
    && apk --no-cache add ca-certificates tzdata build-base \
    && update-ca-certificates

COPY README.md LICENSE /app/
COPY dist/* /app/dist/

# ------------------------------
# Stage 2: Runtime (schlank)
# ------------------------------
FROM python:alpine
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
