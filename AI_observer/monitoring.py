from collections import Counter
from math import log
from typing import Dict

from sqlalchemy.orm import Session

from . import models


def ingest_inference(db: Session, inference_body):
    record = models.InferenceRecord(**inference_body.dict())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_data_quality(db: Session, model_id: int):
    records = db.query(models.InferenceRecord).filter(models.InferenceRecord.model_id == model_id).all()
    total = len(records)
    if total == 0:
        return {"model_id": model_id, "total": 0, "missing_true_label": 0, "missing_pred_label": 0, "missing_feature_data": 0}

    missing_true = sum(1 for r in records if not r.true_label)
    missing_pred = sum(1 for r in records if not r.predicted_label)
    missing_feat = sum(1 for r in records if not r.feature_data)
    return {
        "model_id": model_id,
        "total": total,
        "missing_true_label": missing_true,
        "missing_pred_label": missing_pred,
        "missing_feature_data": missing_feat,
    }


def get_feature_drift(db: Session, model_id: int, feature_name: str):
    records = db.query(models.InferenceRecord).filter(models.InferenceRecord.model_id == model_id, models.InferenceRecord.feature_data != None).all()
    if not records:
        return {"model_id": model_id, "feature_name": feature_name, "baseline_mean": None, "recent_mean": None, "drift_score": 0.0}

    valid_values = [r.feature_data.get(feature_name) for r in records if r.feature_data and feature_name in r.feature_data]
    numeric_values = [v for v in valid_values if isinstance(v, (int, float))]
    if len(numeric_values) < 2:
        return {"model_id": model_id, "feature_name": feature_name, "baseline_mean": None, "recent_mean": None, "drift_score": 0.0}

    mid = len(numeric_values) // 2
    baseline = numeric_values[:mid]
    recent = numeric_values[mid:]
    baseline_mean = sum(baseline) / len(baseline)
    recent_mean = sum(recent) / len(recent)
    drift_score = abs(recent_mean - baseline_mean)

    return {
        "model_id": model_id,
        "feature_name": feature_name,
        "baseline_mean": baseline_mean,
        "recent_mean": recent_mean,
        "drift_score": drift_score,
    }


def get_performance(db: Session, model_id: int):
    records = db.query(models.InferenceRecord).filter(models.InferenceRecord.model_id == model_id).all()
    if not records:
        return {"model_id": model_id, "accuracy": None, "count": 0}

    labeled = [r for r in records if r.true_label is not None]
    if not labeled:
        return {"model_id": model_id, "accuracy": None, "count": len(records)}

    correct = sum(1 for r in labeled if r.predicted_label == r.true_label)
    accuracy = correct / len(labeled)
    return {"model_id": model_id, "accuracy": accuracy, "count": len(labeled)}


def _safe_bin_probs(counter: Counter, bins: Dict[str, float], epsilon: float = 1e-6):
    total = sum(counter.values())
    if total == 0:
        return {k: epsilon for k in bins}
    probs = {k: max(counter.get(k, 0) / total, epsilon) for k in bins}
    return probs


def _population_stability_index(baseline: Dict[str, float], current: Dict[str, float]):
    psi = 0.0
    for k, v1 in baseline.items():
        v2 = current.get(k, 1e-6)
        psi += (v1 - v2) * log(v1 / v2)
    return psi


def get_drift(db: Session, model_id: int):
    records = db.query(models.InferenceRecord).filter(models.InferenceRecord.model_id == model_id).order_by(models.InferenceRecord.created_at).all()
    if len(records) < 2:
        return {"model_id": model_id, "psi": 0.0, "status": "nominal", "message": "not enough data"}

    mid = len(records) // 2
    baseline_records = records[:mid]
    recent_records = records[mid:]

    baseline_counter = Counter(r.predicted_label for r in baseline_records if r.predicted_label is not None)
    recent_counter = Counter(r.predicted_label for r in recent_records if r.predicted_label is not None)

    all_labels = set(baseline_counter.keys()) | set(recent_counter.keys())
    baseline_probs = _safe_bin_probs(baseline_counter, {k: 0 for k in all_labels})
    recent_probs = _safe_bin_probs(recent_counter, {k: 0 for k in all_labels})

    psi = _population_stability_index(baseline_probs, recent_probs)
    status = "nominal" if psi < 0.1 else "alert" if psi < 0.25 else "high_drift"

    return {
        "model_id": model_id,
        "psi": round(psi, 6),
        "status": status,
        "baseline_size": len(baseline_records),
        "recent_size": len(recent_records),
    }
