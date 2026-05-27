# syntax=docker/dockerfile:1.9
FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# ---- builder --------------------------------------------------------------
FROM base AS builder
RUN pip install --no-cache-dir uv==0.5.11
COPY pyproject.toml ./
COPY app ./app
RUN uv pip install --system --no-cache .

# ---- runtime --------------------------------------------------------------
FROM base AS runtime
RUN addgroup --system --gid 10001 app && \
    adduser --system --uid 10001 --ingroup app --home /home/app app
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY app ./app

USER 10001:10001
EXPOSE 8000

HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/healthz').status==200 else 1)"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
