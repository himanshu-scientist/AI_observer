from sqlalchemy.orm import Session

from . import models


def record_cost(db: Session, model_id: int, inference_count: int, total_cpu_ms: float, total_cost: float):
    usage = models.CostUsage(
        model_id=model_id,
        inference_count=inference_count,
        total_cpu_ms=total_cpu_ms,
        total_cost=total_cost,
    )
    db.add(usage)
    db.commit()
    db.refresh(usage)
    return usage


def summary_cost(db: Session, model_id: int):
    rows = db.query(models.CostUsage).filter(models.CostUsage.model_id == model_id).all()
    if not rows:
        return {"model_id": model_id, "inference_count": 0, "total_cpu_ms": 0.0, "total_cost": 0.0}

    return {
        "model_id": model_id,
        "inference_count": sum(row.inference_count for row in rows),
        "total_cpu_ms": sum(row.total_cpu_ms for row in rows),
        "total_cost": sum(row.total_cost for row in rows),
    }
