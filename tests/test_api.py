import pytest
from fastapi.testclient import TestClient

from AI_observer.api import app




def test_health():
    with TestClient(app) as client:
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"


def test_metrics_no_model():
    with TestClient(app) as client:
        r = client.get("/metrics/performance?model_id=9999")
        assert r.status_code == 200
        assert r.json()["count"] == 0


def test_model_registration_metrics_and_alerts():
    import time
    unique_name = f"demo-{int(time.time()*1000)}"
    with TestClient(app) as client:
        # register model
        r = client.post("/models", params={"name": unique_name, "version": "v1", "description": "demo model"})
        assert r.status_code == 200
        model_id = r.json()["id"]

        r = client.get("/models")
        assert r.status_code == 200
        assert any(model["id"] == model_id for model in r.json())

        # ingest data
        for i in range(30):
            body = {"model_id": model_id, "predicted_label": "A" if i % 2 == 0 else "B", "true_label": "A", "confidence": 0.9, "latency_ms": 10.0, "feature_data": {"f1": i}}
            r = client.post("/ingest", json=body)
            assert r.status_code == 200

        r = client.get(f"/metrics/data_quality?model_id={model_id}")
        assert r.status_code == 200
        assert r.json()["total"] == 30

        r = client.get(f"/metrics/feature_drift?model_id={model_id}&feature_name=f1")
        assert r.status_code == 200
        assert r.json()["drift_score"] >= 0

        r = client.post("/alerts/rule", params={"model_id": model_id, "metric": "drift_score", "operator": ">", "threshold": 0.1})
        assert r.status_code == 200

        r = client.get(f"/alerts/evaluate?model_id={model_id}")
        assert r.status_code == 200
        assert isinstance(r.json(), list)


def test_drift_and_policy_enforcement():
    model_id = 2048
    with TestClient(app) as client:
        # create policies
        r = client.post("/governance/policy", params={"model_id": model_id, "policy_type": "accuracy", "threshold": 0.8})
        assert r.status_code == 200

        r = client.post("/governance/policy", params={"model_id": model_id, "policy_type": "drift", "threshold": 0.1})
        assert r.status_code == 200

        # ingest baseline records (high accuracy, stable labels)
        for _ in range(30):
            client.post("/ingest", json={"model_id": model_id, "predicted_label": "A", "true_label": "A", "confidence": 0.95})

        # ingest recent records (lower accuracy, label shift)
        for i in range(30):
            label = "A" if i % 3 == 0 else "B"
            client.post("/ingest", json={"model_id": model_id, "predicted_label": label, "true_label": "A", "confidence": 0.5 if label == "B" else 0.95})

        drift_resp = client.get(f"/metrics/drift?model_id={model_id}")
        assert drift_resp.status_code == 200
        assert drift_resp.json()["psi"] >= 0

        compliance_resp = client.get(f"/governance/compliance?model_id={model_id}")
        assert compliance_resp.status_code == 200
        policy_results = compliance_resp.json()
        assert any(res["policy_type"] == "accuracy" and res["compliant"] is False for res in policy_results)
        assert any(res["policy_type"] == "drift" for res in policy_results)

