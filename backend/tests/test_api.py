import importlib
import json

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client(trained, monkeypatch):
    monkeypatch.setenv("ETT_ARTEFACTS_DIR", str(trained["artefacts"]))
    monkeypatch.setenv("ETT_HF_REPO", "")
    monkeypatch.setenv("ETT_CORS_ORIGINS", "https://ett-predictor.netlify.app")
    monkeypatch.setenv("ETT_CORS_ORIGIN_REGEX", r"^https://[a-z0-9-]+--ett-predictor\.netlify\.app$")
    import api.main

    module = importlib.reload(api.main)
    with TestClient(module.app) as c:
        yield c


@pytest.fixture
def sample_csv(trained) -> bytes:
    entry = json.loads((trained["samples"] / "index.json").read_text())[0]
    return (trained["samples"] / entry["file"]).read_bytes()


def test_health(client):
    body = client.get("/api/health").json()
    assert body["status"] == "ok"
    assert body["routes"] == ["bremerhaven_hamburg", "felixstowe_rotterdam"]


def test_models_endpoint(client):
    routes = client.get("/api/models").json()["routes"]
    assert len(routes) == 2
    assert {m["key"] for m in routes[0]["models"]} == {"linear", "knn", "svr", "random_forest", "xgboost"}
    assert routes[0]["ensemble_test_metrics"]["mae"] > 0


def test_predict_with_demo_sample(client, sample_csv):
    response = client.post("/api/predict", files={"file": ("sample.csv", sample_csv, "text/csv")})
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["estimated_travel_time"] > 0
    assert 0 <= body["remaining_travel_time"] <= body["estimated_travel_time"]
    assert len(body["models"]) == 5
    assert sum(m["weight"] for m in body["models"]) == pytest.approx(1.0)


def test_predict_unknown_route(client, sample_csv):
    text = sample_csv.decode().replace("BREMERHAVEN", "KIEL").replace("FELIXSTOWE", "KIEL")
    response = client.post("/api/predict", files={"file": ("x.csv", text.encode(), "text/csv")})
    assert response.status_code == 404
    assert "Available" in response.json()["detail"]


def test_predict_missing_columns(client):
    response = client.post("/api/predict", files={"file": ("x.csv", b"a,b\n1,2\n", "text/csv")})
    assert response.status_code == 400
    assert "Missing columns" in response.json()["detail"]


def test_predict_rejects_large_files(client, monkeypatch):
    import api.main

    monkeypatch.setattr(api.main, "MAX_UPLOAD_BYTES", 10)
    response = client.post("/api/predict", files={"file": ("x.csv", b"0" * 100, "text/csv")})
    assert response.status_code == 413


@pytest.mark.parametrize(
    ("origin", "allowed"),
    [
        ("https://ett-predictor.netlify.app", True),
        ("https://deploy-preview-3--ett-predictor.netlify.app", True),
        ("https://evil.example.com", False),
        ("https://deploy-preview-3--other-site.netlify.app", False),
    ],
)
def test_cors(client, origin, allowed):
    response = client.options("/api/predict", headers={"Origin": origin, "Access-Control-Request-Method": "POST"})
    assert (response.headers.get("access-control-allow-origin") == origin) is allowed
