from urllib.parse import parse_qs, urlparse

import httpx
from pytest_httpx import HTTPXMock
from typer.testing import CliRunner

from mesh_health.cli import app

runner = CliRunner()


def _scalar_response(value: float) -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "status": "success",
            "data": {
                "resultType": "vector",
                "result": [{"metric": {}, "value": [0, str(value)]}],
            },
        },
    )


def _mock_healthy(httpx_mock: HTTPXMock) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        q = parse_qs(urlparse(str(request.url)).query)["query"][0]
        # Availability query contains `demo_api_errors_total / ...`.
        if "demo_api_errors_total" in q and "1 - " in q:
            return _scalar_response(1.0)
        # Everything else is a count/ratio that should be zero.
        return _scalar_response(0.0)

    httpx_mock.add_callback(handler, is_reusable=True, is_optional=True)


def _mock_breached(httpx_mock: HTTPXMock) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        q = parse_qs(urlparse(str(request.url)).query)["query"][0]
        if "demo_api_errors_total" in q and "1 - " in q:
            return _scalar_response(0.0)  # availability crashes
        return _scalar_response(0.0)

    httpx_mock.add_callback(handler, is_reusable=True, is_optional=True)


def test_cli_all_pass(httpx_mock: HTTPXMock):
    _mock_healthy(httpx_mock)
    result = runner.invoke(app, ["--prom", "http://p", "--slo", "0.995", "--namespace", "demo"])
    assert result.exit_code == 0, result.output
    assert "All checks passed" in result.output


def test_cli_breach(httpx_mock: HTTPXMock):
    _mock_breached(httpx_mock)
    result = runner.invoke(app, ["--prom", "http://p", "--slo", "0.995", "--namespace", "demo"])
    assert result.exit_code == 1, result.output
