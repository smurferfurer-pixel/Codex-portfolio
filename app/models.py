from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.sql import func
from .db import Base


class TokenTrack(Base):
    __tablename__ = "token_tracks"
    id = Column(Integer, primary_key=True, index=True)
    mint = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class TxEvent(Base):
    __tablename__ = "tx_events"
    id = Column(Integer, primary_key=True)
    signature = Column(String, index=True, nullable=False)
    slot = Column(Integer, index=True, nullable=False)
    token_mint = Column(String, index=True, nullable=False)
    wallet_address = Column(String, index=True, nullable=False)
    event_type = Column(String, nullable=False)
    amount_ui = Column(Float, nullable=False)
    priority_fee_lamports = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True)
    token_mint = Column(String, index=True, nullable=False)
    alert_type = Column(String, nullable=False)
    severity = Column(String, nullable=False)
    score = Column(Float, nullable=False)
    reason_codes = Column(JSON, nullable=False)
    payload = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class SignalObservation(Base):
    __tablename__ = "signal_observations"
    id = Column(Integer, primary_key=True)
    token_mint = Column(String, index=True, nullable=False)
    features = Column(JSON, nullable=False)
    predicted_score = Column(Float, nullable=False)
    outcome = Column(Integer, nullable=True)
    roi_1h = Column(Float, nullable=True)
    roi_6h = Column(Float, nullable=True)
    roi_24h = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ModelWeight(Base):
    __tablename__ = "model_weights"
    id = Column(Integer, primary_key=True)
    feature_name = Column(String, unique=True, index=True, nullable=False)
    weight = Column(Float, nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class WeeklyKPI(Base):
    __tablename__ = "weekly_kpis"
    id = Column(Integer, primary_key=True)
    week_start = Column(DateTime(timezone=True), index=True, nullable=False)
    alert_precision = Column(Float, nullable=False)
    median_roi_1h = Column(Float, nullable=False)
    median_roi_6h = Column(Float, nullable=False)
    median_roi_24h = Column(Float, nullable=False)
    false_positive_rate = Column(Float, nullable=False)
    missed_opportunity_rate = Column(Float, nullable=False)
    profit_factor = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ScoringConfig(Base):
    __tablename__ = "scoring_config"
    id = Column(Integer, primary_key=True)
    score_threshold = Column(Float, nullable=False, default=0.6)
    learning_rate = Column(Float, nullable=False, default=0.05)
    target_precision = Column(Float, nullable=False, default=0.6)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class EntityCluster(Base):
    __tablename__ = "entity_clusters"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=True)
    suspicion_score = Column(Float, nullable=False, default=0.0)
    skill_score = Column(Float, nullable=False, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class WalletProfile(Base):
    __tablename__ = "wallet_profiles"
    id = Column(Integer, primary_key=True)
    wallet_address = Column(String, unique=True, index=True, nullable=False)
    entity_id = Column(Integer, index=True, nullable=False)
    inherited_from = Column(String, nullable=True)
    inherited_score = Column(Float, nullable=False, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class WalletTransfer(Base):
    __tablename__ = "wallet_transfers"
    id = Column(Integer, primary_key=True)
    source_wallet = Column(String, index=True, nullable=False)
    destination_wallet = Column(String, index=True, nullable=False)
    token_mint = Column(String, nullable=True)
    amount_ui = Column(Float, nullable=False, default=0.0)
    slot = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
