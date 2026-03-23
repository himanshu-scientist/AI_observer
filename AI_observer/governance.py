from sqlalchemy.orm import Session

from . import models


def record_event(db: Session, model_id: int, event_type: str, details: str = ""):
    event = models.GovernanceEvent(model_id=model_id, event_type=event_type, details=details)
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def compliance_overview(db: Session, model_id: int):
    events = db.query(models.GovernanceEvent).filter(models.GovernanceEvent.model_id == model_id).all()
    violations = [e for e in events if "violation" in e.event_type.lower()]
    return {"model_id": model_id, "violations": len(violations), "events": events}


def create_model(db: Session, name: str, version: str, description: str = ""):
    model = models.ModelProfile(name=name, version=version, description=description)
    db.add(model)
    db.commit()
    db.refresh(model)
    return model


def list_models(db: Session):
    return db.query(models.ModelProfile).all()


def create_policy(db: Session, model_id: int, policy_type: str, threshold: float, enabled: int = 1):
    policy = models.GovernancePolicy(model_id=model_id, policy_type=policy_type, threshold=threshold, enabled=enabled)
    db.add(policy)
    db.commit()
    db.refresh(policy)
    return policy


def list_policies(db: Session, model_id: int):
    return db.query(models.GovernancePolicy).filter(models.GovernancePolicy.model_id == model_id).all()


def evaluate_policies(db: Session, model_id: int, performance: float, drift_psi: float):
    active = db.query(models.GovernancePolicy).filter(models.GovernancePolicy.model_id == model_id, models.GovernancePolicy.enabled == 1).all()
    results = []
    for policy in active:
        if policy.policy_type == "accuracy":
            compliant = performance is not None and performance >= policy.threshold
            observed = performance or 0.0
        elif policy.policy_type == "drift":
            compliant = drift_psi <= policy.threshold
            observed = drift_psi
        else:
            compliant = True
            observed = 0.0

        if not compliant:
            record_event(db, model_id, "violation", f"{policy.policy_type} breach (observed={observed}, threshold={policy.threshold})")

        results.append({
            "model_id": model_id,
            "policy_type": policy.policy_type,
            "observed_value": observed,
            "threshold": policy.threshold,
            "compliant": compliant,
        })
    return results


def create_alert_rule(db: Session, model_id: int, metric: str, operator: str, threshold: float):
    rule = models.AlertRule(model_id=model_id, metric=metric, operator=operator, threshold=threshold)
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule


def list_alert_rules(db: Session, model_id: int):
    return db.query(models.AlertRule).filter(models.AlertRule.model_id == model_id, models.AlertRule.active == 1).all()


def evaluate_alerts(db: Session, model_id: int, quality: dict, drift: dict, performance: dict):
    rules = list_alert_rules(db, model_id)
    checks = []
    metrics = {
        "missing_true_label": quality.get("missing_true_label", 0),
        "missing_pred_label": quality.get("missing_pred_label", 0),
        "drift_score": drift.get("drift_score", 0) if isinstance(drift, dict) else 0,
        "accuracy": performance.get("accuracy", 0) if isinstance(performance, dict) else 0,
    }

    for rule in rules:
        value = metrics.get(rule.metric)
        if value is None:
            continue
        if rule.operator == ">" and value > rule.threshold:
            triggered = True
        elif rule.operator == "<" and value < rule.threshold:
            triggered = True
        else:
            triggered = False

        checks.append({
            "rule_id": rule.id,
            "metric": rule.metric,
            "operator": rule.operator,
            "threshold": rule.threshold,
            "value": value,
            "triggered": triggered,
        })

    return checks


