"""Minimal OpenTelemetry setup.

We configure a TracerProvider so the FastAPI instrumentation has something to
talk to, but the default exporter is `none`. In the mesh, Istio injects trace
context automatically; swapping `OTEL_TRACES_EXPORTER=otlp` at runtime is
enough to emit spans to a collector.
"""

from opentelemetry import trace
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider

from .settings import settings


def configure_tracing() -> None:
    provider = TracerProvider(resource=Resource.create({SERVICE_NAME: settings.otel_service_name}))
    trace.set_tracer_provider(provider)
