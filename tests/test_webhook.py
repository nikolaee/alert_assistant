import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

ROOT = Path(__file__).resolve().parents[1]
client = TestClient(app, raise_server_exceptions=False)


def post(name: str):
    payload = json.loads((ROOT / name).read_text(encoding="utf-8"))
    return client.post("/webhook", json=payload)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_empty_alerts_returns_empty_dict():
    response = post("test_edge/payload_empty_alerts.json")
    assert response.status_code == 200
    assert response.json() == {}


def test_invalid_alerts_returns_422():
    response = post("test_edge/payload_bad_enter.json")
    assert response.status_code == 422


def test_missing_fingerprint_returns_422():
    response = post("test_edge/payload_no_fp.json")
    assert response.status_code == 422


def test_ssh_rule_and_duplicate():
    first = post("payloads/payload_ssh.json")
    assert first.status_code == 200
    body = first.json()
    assert "f1e2d3c4b5a69788" in body
    assert "Rule: critical SSH" in body["f1e2d3c4b5a69788"]["reasoning"]

    second = post("payloads/payload_ssh.json")
    assert second.status_code == 200
    assert second.json() == {}
