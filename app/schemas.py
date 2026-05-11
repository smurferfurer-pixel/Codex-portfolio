from pydantic import BaseModel
from typing import List, Dict, Any


class TrackTokenRequest(BaseModel):
    mint: str


class EventIn(BaseModel):
    signature: str
    slot: int
    token_mint: str
    wallet_address: str
    event_type: str
    amount_ui: float
    priority_fee_lamports: int = 0


class AlertOut(BaseModel):
    id: int
    token_mint: str
    alert_type: str
    severity: str
    score: float
    reason_codes: List[str]
    payload: Dict[str, Any]


class SignalScoreIn(BaseModel):
    token_mint: str
    wallet_cluster_quality: float
    entry_timing_quality: float
    bundler_participation: float
    funding_source_risk: float
    historical_pattern_win_rate: float
    liquidity_volatility_context: float


class SignalOutcomeIn(BaseModel):
    outcome: int


class SignalScoreOut(BaseModel):
    observation_id: int
    score: float
    weights: Dict[str, float]


class SignalOutcomeUpdateIn(BaseModel):
    outcome: int
    roi_1h: float = 0.0
    roi_6h: float = 0.0
    roi_24h: float = 0.0


class TransferIn(BaseModel):
    source_wallet: str
    destination_wallet: str
    token_mint: str | None = None
    amount_ui: float = 0.0
    slot: int
    source_suspicion_score: float = 0.0
    source_skill_score: float = 0.0


class WalletEntityOut(BaseModel):
    wallet_address: str
    entity_id: int
    inherited_from: str | None
    inherited_score: float
