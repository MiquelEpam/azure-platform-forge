"""Thin Prometheus HTTP API client. Only the bits we actually need."""

from __future__ import annotations

from dataclasses import dataclass

import httpx


class PromError(RuntimeError):
    """Raised when Prometheus returns an error or is unreachable."""


@dataclass(slots=True)
class PromClient:
    base_url: str
    timeout: float = 10.0

    def query(self, promql: str) -> float:
        """Run an instant query and return the scalar/first-vector value as float.

        Returns 0.0 for empty results — callers decide whether that is healthy.
        """
        try:
            resp = httpx.get(
                f"{self.base_url.rstrip('/')}/api/v1/query",
                params={"query": promql},
                timeout=self.timeout,
            )
        except httpx.HTTPError as exc:
            raise PromError(f"cannot reach Prometheus at {self.base_url}: {exc}") from exc

        if resp.status_code != 200:
            raise PromError(f"prom HTTP {resp.status_code}: {resp.text[:200]}")

        payload = resp.json()
        if payload.get("status") != "success":
            raise PromError(f"prom query error: {payload.get('error', 'unknown')}")

        data = payload["data"]
        result_type = data["resultType"]
        result = data["result"]

        if not result:
            return 0.0

        if result_type == "scalar":
            return float(result[1])
        if result_type in ("vector", "matrix"):
            first = result[0]
            value = first["value"] if result_type == "vector" else first["values"][-1]
            return float(value[1])

        raise PromError(f"unsupported resultType: {result_type}")
