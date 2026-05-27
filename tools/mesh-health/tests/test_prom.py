import pytest
from pytest_httpx import HTTPXMock

from mesh_health.prom import PromClient, PromError


def _ok_vector(value: float) -> dict:
    return {
        "status": "success",
        "data": {
            "resultType": "vector",
            "result": [{"metric": {}, "value": [1700000000, str(value)]}],
        },
    }


def test_query_vector(httpx_mock: HTTPXMock):
    httpx_mock.add_response(url="http://p/api/v1/query?query=up", json=_ok_vector(0.997))
    client = PromClient(base_url="http://p")
    assert client.query("up") == pytest.approx(0.997)


def test_query_empty_result(httpx_mock: HTTPXMock):
    httpx_mock.add_response(
        url="http://p/api/v1/query?query=missing",
        json={"status": "success", "data": {"resultType": "vector", "result": []}},
    )
    client = PromClient(base_url="http://p")
    assert client.query("missing") == 0.0


def test_query_prom_error(httpx_mock: HTTPXMock):
    httpx_mock.add_response(
        url="http://p/api/v1/query?query=bad",
        json={"status": "error", "error": "parse error"},
    )
    client = PromClient(base_url="http://p")
    with pytest.raises(PromError):
        client.query("bad")


def test_query_http_error(httpx_mock: HTTPXMock):
    httpx_mock.add_response(url="http://p/api/v1/query?query=up", status_code=500, text="boom")
    client = PromClient(base_url="http://p")
    with pytest.raises(PromError):
        client.query("up")
