from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["service"] == "demo-api"


def test_healthz_and_ready():
    assert client.get("/healthz").status_code == 200
    assert client.get("/healthz/ready").status_code == 200


def test_hello_default():
    r = client.get("/hello")
    assert r.status_code == 200
    assert r.json() == {"message": "hello, world"}


def test_hello_name():
    r = client.get("/hello", params={"name": "forge"})
    assert r.json() == {"message": "hello, forge"}


def test_slow_zero_ms():
    r = client.get("/slow", params={"ms": 0})
    assert r.status_code == 200
    assert r.json() == {"slept_ms": 0}


def test_fail_default():
    r = client.get("/fail")
    assert r.status_code == 500


def test_fail_custom_code():
    r = client.get("/fail", params={"code": 418})
    assert r.status_code == 418


def test_metrics_exposition():
    # Prime the counters first.
    client.get("/")
    client.get("/fail")
    r = client.get("/metrics")
    assert r.status_code == 200
    body = r.text
    assert "demo_api_requests_total" in body
    assert "demo_api_request_duration_seconds_bucket" in body
    assert "demo_api_build_info" in body
