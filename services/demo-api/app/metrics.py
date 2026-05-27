"""Prometheus metrics registered once at import time.

We expose the classic RED signals, plus a build_info gauge so Grafana
dashboards can join metrics to the running version.
"""

from prometheus_client import CollectorRegistry, Counter, Gauge, Histogram

from . import __version__

registry = CollectorRegistry()

REQUESTS = Counter(
    "demo_api_requests_total",
    "Total HTTP requests served, labelled by method/path/status_class.",
    labelnames=("method", "path", "status_class"),
    registry=registry,
)

ERRORS = Counter(
    "demo_api_errors_total",
    "Total HTTP requests that returned a 5xx.",
    labelnames=("method", "path"),
    registry=registry,
)

LATENCY = Histogram(
    "demo_api_request_duration_seconds",
    "HTTP request latency in seconds.",
    labelnames=("method", "path"),
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10),
    registry=registry,
)

BUILD_INFO = Gauge(
    "demo_api_build_info",
    "Always 1. Labels carry build metadata so dashboards can pivot on version.",
    labelnames=("version",),
    registry=registry,
)
BUILD_INFO.labels(version=__version__).set(1)
