from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ModelProfileCreate(BaseModel):
    name: str
    version: str
    description: Optional[str] = None


class ModelProfile(BaseModel):
    id: int
    name: str
    version: str
    description: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class InferenceIn(BaseModel):
    model_id: int
    predicted_label: str
    true_label: Optional[str] = None
    confidence: Optional[float] = None
    latency_ms: Optional[float] = None
    feature_data: Optional[dict] = None


class InferenceOut(InferenceIn):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True


class GovernanceEventOut(BaseModel):
    id: int
    model_id: int
    event_type: str
    details: Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True


class GovernancePolicyIn(BaseModel):
    model_id: int
    policy_type: str
    threshold: float
    enabled: Optional[int] = 1


class GovernancePolicyOut(GovernancePolicyIn):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True


class ComplianceResult(BaseModel):
    model_id: int
    policy_type: str
    observed_value: float
    threshold: float
    compliant: bool


class DataQualityOut(BaseModel):
    model_id: int
    total: int
    missing_true_label: int
    missing_pred_label: int
    missing_feature_data: int


class FeatureDriftOut(BaseModel):
    model_id: int
    feature_name: str
    baseline_mean: Optional[float]
    recent_mean: Optional[float]
    drift_score: float


class AlertRuleIn(BaseModel):
    model_id: int
    metric: str
    operator: str
    threshold: float


class AlertRuleOut(AlertRuleIn):
    id: int
    active: int
    created_at: datetime

    class Config:
        orm_mode = True


class CostSummary(BaseModel):
    model_id: int
    inference_count: int
    total_cpu_ms: float
    total_cost: float

    class Config:
        orm_mode = True
