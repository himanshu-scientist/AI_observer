from datetime import datetime
from sqlalchemy import Column, DateTime, Float, Integer, JSON, String, Text

from .db import Base


class ModelProfile(Base):
    __tablename__ = "model_profiles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(128), unique=True, index=True, nullable=False)
    version = Column(String(64), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class InferenceRecord(Base):
    __tablename__ = "inference_records"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, nullable=False)
    predicted_label = Column(String(128), nullable=False)
    true_label = Column(String(128), nullable=True)
    confidence = Column(Float, nullable=True)
    latency_ms = Column(Float, nullable=True)
    request_size = Column(Float, nullable=True)
    feature_data = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class GovernanceEvent(Base):
    __tablename__ = "governance_events"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, nullable=False)
    event_type = Column(String(64), nullable=False)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class GovernancePolicy(Base):
    __tablename__ = "governance_policies"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, nullable=False)
    policy_type = Column(String(64), nullable=False)
    threshold = Column(Float, nullable=False)
    enabled = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)


class AlertRule(Base):
    __tablename__ = "alert_rules"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, nullable=False)
    metric = Column(String(64), nullable=False)
    operator = Column(String(8), nullable=False)
    threshold = Column(Float, nullable=False)
    active = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)


class CostUsage(Base):
    __tablename__ = "cost_usage"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, nullable=False)
    inference_count = Column(Integer, default=0)
    total_cpu_ms = Column(Float, default=0.0)
    total_cost = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
