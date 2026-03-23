from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session
from pathlib import Path

from . import config, db, governance, monitoring, cost, models, schemas

app = FastAPI(title="AI Observer", version="0.1.0")

webapp_path = Path(__file__).resolve().parent.parent / "webapp"
app.mount("/webapp", StaticFiles(directory=str(webapp_path)), name="webapp")

@app.get("/", response_class=HTMLResponse)
def web_ui():
    html_file = webapp_path / "index.html"
    return html_file.read_text()


@app.on_event("startup")
def startup_event():
    models.Base.metadata.create_all(bind=db.engine)

    inspector = inspect(db.engine)
    if "inference_records" in inspector.get_table_names():
        cols = [c["name"] for c in inspector.get_columns("inference_records")]
        if "feature_data" not in cols:
            with db.engine.begin() as conn:
                conn.execute(text("ALTER TABLE inference_records ADD COLUMN feature_data JSON"))


@app.get("/health")
def health():
    return {"status": "ok", "service": "AI Observer"}


@app.post("/models", response_model=schemas.ModelProfile)
def create_model(name: str, version: str, description: str = "", db_session: Session = Depends(db.get_db)):
    return governance.create_model(db_session, name, version, description)


@app.get("/models")
def list_models(db_session: Session = Depends(db.get_db)):
    return [schemas.ModelProfile.from_orm(m) for m in governance.list_models(db_session)]


@app.post("/ingest", response_model=schemas.InferenceOut)
def ingest_inference(payload: schemas.InferenceIn, db_session: Session = Depends(db.get_db)):
    return monitoring.ingest_inference(db_session, payload)


@app.get("/metrics/performance")
def metrics_performance(model_id: int, evaluate_policies: bool = False, db_session: Session = Depends(db.get_db)):
    performance = monitoring.get_performance(db_session, model_id)
    if evaluate_policies:
        drift = monitoring.get_drift(db_session, model_id)
        perf_score = performance.get("accuracy") or 0.0
        psi = drift.get("psi") or 0.0
        policy_results = governance.evaluate_policies(db_session, model_id, perf_score, psi)
        return {"performance": performance, "drift": drift, "policy_results": policy_results}
    return performance


@app.get("/metrics/drift")
def metrics_drift(model_id: int, db_session: Session = Depends(db.get_db)):
    return monitoring.get_drift(db_session, model_id)


@app.get("/metrics/data_quality", response_model=schemas.DataQualityOut)
def metrics_data_quality(model_id: int, db_session: Session = Depends(db.get_db)):
    return monitoring.get_data_quality(db_session, model_id)


@app.get("/metrics/feature_drift", response_model=schemas.FeatureDriftOut)
def metrics_feature_drift(model_id: int, feature_name: str, db_session: Session = Depends(db.get_db)):
    return monitoring.get_feature_drift(db_session, model_id, feature_name)


@app.post("/governance/event", response_model=schemas.GovernanceEventOut)
def governance_event(model_id: int, event_type: str, details: str = "", db_session: Session = Depends(db.get_db)):
    return governance.record_event(db_session, model_id, event_type, details)


@app.post("/alerts/rule", response_model=schemas.AlertRuleOut)
def create_alert_rule(model_id: int, metric: str, operator: str, threshold: float, db_session: Session = Depends(db.get_db)):
    return governance.create_alert_rule(db_session, model_id, metric, operator, threshold)


@app.get("/alerts/rules")
def list_alert_rules(model_id: int, db_session: Session = Depends(db.get_db)):
    rules = governance.list_alert_rules(db_session, model_id)
    return [schemas.AlertRuleOut.from_orm(r) for r in rules]


@app.get("/alerts/evaluate")
def evaluate_alerts(model_id: int, db_session: Session = Depends(db.get_db)):
    quality = monitoring.get_data_quality(db_session, model_id)
    drift = monitoring.get_drift(db_session, model_id)
    performance = monitoring.get_performance(db_session, model_id)
    return governance.evaluate_alerts(db_session, model_id, quality, drift, performance)


@app.post("/governance/policy", response_model=schemas.GovernancePolicyOut)
def create_policy(model_id: int, policy_type: str, threshold: float, enabled: int = 1, db_session: Session = Depends(db.get_db)):
    return governance.create_policy(db_session, model_id, policy_type, threshold, enabled)


@app.get("/governance/policies")
def list_policies(model_id: int, db_session: Session = Depends(db.get_db)):
    policies = governance.list_policies(db_session, model_id)
    return [schemas.GovernancePolicyOut.from_orm(p) for p in policies]


@app.get("/governance/compliance")
def governance_compliance(model_id: int, db_session: Session = Depends(db.get_db)):
    performance = monitoring.get_performance(db_session, model_id)
    drift = monitoring.get_drift(db_session, model_id)
    perf_score = performance.get("accuracy") or 0.0
    psi = drift.get("psi") or 0.0
    return governance.evaluate_policies(db_session, model_id, perf_score, psi)


@app.get("/governance/overview")
def governance_overview(model_id: int, db_session: Session = Depends(db.get_db)):
    return governance.compliance_overview(db_session, model_id)


@app.post("/cost/record")
def cost_record(model_id: int, inference_count: int, total_cpu_ms: float, total_cost: float, db_session: Session = Depends(db.get_db)):
    return cost.record_cost(db_session, model_id, inference_count, total_cpu_ms, total_cost)


@app.get("/cost/summary")
def cost_summary(model_id: int, db_session: Session = Depends(db.get_db)):
    return cost.summary_cost(db_session, model_id)
