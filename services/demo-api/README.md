# demo-api

FastAPI service that exists to exercise every observability / mesh feature of the `azure-platform-forge` stack:

- Prometheus metrics at `/metrics` (`prometheus_client`) — RED signals (requests, errors, duration).
- OpenTelemetry-ready (tracer provider configured, exporter defaults to `none` so the mesh can add tracing transparently).
- Liveness `/healthz` and readiness `/healthz/ready` probes.
- A `/fail` endpoint that 500s on demand, so you can trigger burn-rate alerts.
- A `/slow` endpoint that sleeps `n` ms, so you can exercise Istio retries/timeouts and p99 dashboards.

## Local run

```bash
uv sync --all-extras
uv run uvicorn app.main:app --reload
curl localhost:8000/ localhost:8000/healthz localhost:8000/metrics
```

## Test

```bash
uv run pytest
```
