"""demo-api entrypoint.

Exposes a handful of endpoints chosen to exercise:
- RED metrics (`/`, `/hello`)
- Error rate / burn-rate alerts (`/fail`)
- Timeouts, retries, p99 latency graphs (`/slow`)
- Health probes (`/healthz`, `/healthz/ready`)
- Prometheus scrape (`/metrics`)
"""

from __future__ import annotations

import asyncio
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, Request, Response
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from .metrics import ERRORS, LATENCY, REQUESTS, registry
from .tracing import configure_tracing


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_tracing()
    yield


app = FastAPI(
    title="demo-api",
    version="0.1.0",
    lifespan=lifespan,
)
FastAPIInstrumentor.instrument_app(app)


def _status_class(status_code: int) -> str:
    return f"{status_code // 100}xx"


@app.middleware("http")
async def record_metrics(request: Request, call_next):
    # /metrics should not observe itself; it would pollute latency histograms.
    if request.url.path == "/metrics":
        return await call_next(request)

    start = time.perf_counter()
    route = request.scope.get("route")
    path_template = route.path if route else request.url.path
    try:
        response = await call_next(request)
        status_code = response.status_code
    except Exception:
        status_code = 500
        ERRORS.labels(request.method, path_template).inc()
        raise
    finally:
        elapsed = time.perf_counter() - start
        LATENCY.labels(request.method, path_template).observe(elapsed)
        REQUESTS.labels(request.method, path_template, _status_class(status_code)).inc()
        if status_code >= 500:
            ERRORS.labels(request.method, path_template).inc()

    return response


@app.get("/")
async def root():
    return {"service": "demo-api", "version": app.version}


@app.get("/hello")
async def hello(name: str = "world"):
    return {"message": f"hello, {name}"}


@app.get("/slow")
async def slow(ms: int = Query(500, ge=0, le=10_000)):
    """Sleep the request deliberately; used to exercise timeouts / p99."""
    await asyncio.sleep(ms / 1000)
    return {"slept_ms": ms}


@app.get("/fail")
async def fail(code: int = Query(500, ge=400, le=599)):
    """Return the requested error code. Used to trigger burn-rate alerts."""
    raise HTTPException(status_code=code, detail=f"deliberate {code}")


@app.get("/healthz", include_in_schema=False)
async def healthz():
    return {"status": "ok"}


@app.get("/healthz/ready", include_in_schema=False)
async def ready():
    return {"status": "ready"}


@app.get("/metrics", include_in_schema=False)
async def metrics():
    return Response(generate_latest(registry), media_type=CONTENT_TYPE_LATEST)
