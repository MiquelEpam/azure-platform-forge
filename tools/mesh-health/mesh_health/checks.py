"""Health checks expressed as PromQL expressions + threshold predicates."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from .prom import PromClient, PromError


@dataclass(slots=True)
class Check:
    name: str
    promql: str
    passed: Callable[[float], bool]
    fail_message: str

    def run(self, prom: PromClient) -> tuple[bool, float, str | None]:
        try:
            value = prom.query(self.promql)
        except PromError as exc:
            return False, 0.0, str(exc)
        return self.passed(value), value, None


def build_checks(namespace: str, slo: float, window: str = "5m") -> list[Check]:
    """SLO = desired availability (0-1). Error budget = 1 - slo."""
    budget = 1 - slo

    return [
        Check(
            name=f"demo-api availability >= {slo:.3f}",
            promql=(
                f"1 - ("
                f"sum(rate(demo_api_errors_total[{window}])) / "
                f"clamp_min(sum(rate(demo_api_requests_total[{window}])), 1e-9)"
                f")"
            ),
            passed=lambda v: v >= slo or v == 1.0,  # 1.0 when no traffic yet
            fail_message=f"availability below SLO (budget of {budget:.3%})",
        ),
        Check(
            name="mesh 5xx ratio < 2%",
            promql=(
                f'sum(rate(istio_requests_total{{response_code=~"5..",'
                f'destination_service_namespace="{namespace}"}}[{window}])) / '
                f"clamp_min(sum(rate(istio_requests_total{{"
                f'destination_service_namespace="{namespace}"}}[{window}])), 1e-9)'
            ),
            passed=lambda v: v < 0.02,
            fail_message="mesh 5xx ratio above 2%",
        ),
        Check(
            name="no crash-looping pods",
            promql=(
                f"sum(rate(kube_pod_container_status_restarts_total{{"
                f'namespace="{namespace}"}}[10m]))'
            ),
            passed=lambda v: v < (3 / 600),  # <3 restarts in 10 min
            fail_message="pods restarting too often",
        ),
        Check(
            name="no pending pods",
            promql=(f'sum(kube_pod_status_phase{{namespace="{namespace}",phase="Pending"}})'),
            passed=lambda v: v < 1,
            fail_message="at least one pod stuck in Pending",
        ),
    ]
