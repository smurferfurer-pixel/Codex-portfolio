from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import desc

from .db import SessionLocal
from .models import TokenTrack, TxEvent, Alert, SignalObservation, ModelWeight, WeeklyKPI, ScoringConfig, EntityCluster, WalletProfile, WalletTransfer
from .schemas import TrackTokenRequest, EventIn, AlertOut, SignalScoreIn, SignalOutcomeIn, SignalScoreOut, SignalOutcomeUpdateIn, TransferIn, WalletEntityOut
from .detector import bundle_score, severity_from_score
from .scoring import default_weights, weighted_score, online_update, SignalFeatures
from .metrics import compute_weekly_kpis, auto_adjust
from .clustering import decayed_inheritance
from .retraining import retrain_from_records


app = FastAPI(title="Solana Tracker MVP")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/track/token")
def track_token(req: TrackTokenRequest, db: Session = Depends(get_db)):
    existing = db.query(TokenTrack).filter(TokenTrack.mint == req.mint).first()
    if existing:
        return {"status": "already_tracking", "mint": req.mint}
    row = TokenTrack(mint=req.mint)
    db.add(row)
    db.commit()
    return {"status": "tracking_started", "mint": req.mint}


@app.post("/ingest/event")
def ingest_event(ev: EventIn, db: Session = Depends(get_db)):
    row = TxEvent(**ev.model_dump())
    db.add(row)
    db.commit()
    return {"status": "ok", "event_id": row.id}


@app.post("/detect/bundle/{mint}")
def detect_bundle(mint: str, lookback_events: int = 50, db: Session = Depends(get_db)):
    events = (
        db.query(TxEvent)
        .filter(TxEvent.token_mint == mint)
        .order_by(desc(TxEvent.id))
        .limit(lookback_events)
        .all()
    )
    score, reasons = bundle_score(events)
    alert = Alert(
        token_mint=mint,
        alert_type="BUNDLE_SPIKE",
        severity=severity_from_score(score),
        score=score,
        reason_codes=reasons,
        payload={"event_count": len(events), "lookback_events": lookback_events},
    )
    db.add(alert)
    db.commit()
    return {"score": score, "severity": alert.severity, "reasons": reasons, "alert_id": alert.id}


@app.get("/alerts", response_model=list[AlertOut])
def get_alerts(limit: int = 20, db: Session = Depends(get_db)):
    rows = db.query(Alert).order_by(desc(Alert.id)).limit(limit).all()
    return [
        AlertOut(
            id=r.id,
            token_mint=r.token_mint,
            alert_type=r.alert_type,
            severity=r.severity,
            score=r.score,
            reason_codes=r.reason_codes,
            payload=r.payload,
        )
        for r in rows
    ]



def _get_config(db: Session) -> ScoringConfig:
    cfg = db.query(ScoringConfig).first()
    if not cfg:
        cfg = ScoringConfig(score_threshold=0.6, learning_rate=0.05, target_precision=0.6)
        db.add(cfg)
        db.commit()
    return cfg


def _get_weights(db: Session) -> dict[str, float]:
    rows = db.query(ModelWeight).all()
    if not rows:
        defaults = default_weights()
        for k, v in defaults.items():
            db.add(ModelWeight(feature_name=k, weight=v))
        db.commit()
        return defaults
    return {r.feature_name: r.weight for r in rows}


@app.post("/score/signal", response_model=SignalScoreOut)
def score_signal(payload: SignalScoreIn, db: Session = Depends(get_db)):
    weights = _get_weights(db)
    features = SignalFeatures(
        wallet_cluster_quality=payload.wallet_cluster_quality,
        entry_timing_quality=payload.entry_timing_quality,
        bundler_participation=payload.bundler_participation,
        funding_source_risk=payload.funding_source_risk,
        historical_pattern_win_rate=payload.historical_pattern_win_rate,
        liquidity_volatility_context=payload.liquidity_volatility_context,
    ).as_dict()
    score = weighted_score(features, weights)
    obs = SignalObservation(token_mint=payload.token_mint, features=features, predicted_score=score)
    db.add(obs)
    db.commit()
    return SignalScoreOut(observation_id=obs.id, score=score, weights=weights)


@app.post("/score/outcome/{observation_id}")
def update_signal_outcome(observation_id: int, payload: SignalOutcomeUpdateIn, db: Session = Depends(get_db)):
    obs = db.query(SignalObservation).filter(SignalObservation.id == observation_id).first()
    if not obs:
        return {"status": "not_found"}
    if payload.outcome not in (0, 1):
        return {"status": "invalid_outcome"}

    weights = _get_weights(db)
    cfg = _get_config(db)
    updated = online_update(weights, obs.features, payload.outcome, lr=cfg.learning_rate)
    for feature_name, weight in updated.items():
        row = db.query(ModelWeight).filter(ModelWeight.feature_name == feature_name).first()
        row.weight = weight
    obs.outcome = payload.outcome
    obs.roi_1h = payload.roi_1h
    obs.roi_6h = payload.roi_6h
    obs.roi_24h = payload.roi_24h
    db.commit()
    return {"status": "updated", "weights": updated}


@app.get("/score/weights")
def get_weights(db: Session = Depends(get_db)):
    return _get_weights(db)


@app.post("/kpi/weekly/recompute")
def recompute_weekly_kpi(db: Session = Depends(get_db)):
    cfg = _get_config(db)
    rows = db.query(SignalObservation).all()
    records = [
        {
            "predicted_score": r.predicted_score,
            "outcome": r.outcome,
            "roi_1h": r.roi_1h or 0.0,
            "roi_6h": r.roi_6h or 0.0,
            "roi_24h": r.roi_24h or 0.0,
        }
        for r in rows
        if r.outcome is not None
    ]
    kpi = compute_weekly_kpis(records, cfg.score_threshold)

    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone.utc)
    week_start = now - timedelta(days=now.weekday())
    snap = WeeklyKPI(
        week_start=week_start,
        alert_precision=kpi.alert_precision,
        median_roi_1h=kpi.median_roi_1h,
        median_roi_6h=kpi.median_roi_6h,
        median_roi_24h=kpi.median_roi_24h,
        false_positive_rate=kpi.false_positive_rate,
        missed_opportunity_rate=kpi.missed_opportunity_rate,
        profit_factor=kpi.profit_factor,
    )
    db.add(snap)
    cfg.score_threshold = auto_adjust(cfg.score_threshold, kpi.alert_precision, cfg.target_precision)
    db.commit()
    return {
        "kpi": {
            "alert_precision": kpi.alert_precision,
            "median_roi_1h": kpi.median_roi_1h,
            "median_roi_6h": kpi.median_roi_6h,
            "median_roi_24h": kpi.median_roi_24h,
            "false_positive_rate": kpi.false_positive_rate,
            "missed_opportunity_rate": kpi.missed_opportunity_rate,
            "profit_factor": kpi.profit_factor,
        },
        "new_score_threshold": cfg.score_threshold,
    }


@app.get("/kpi/latest")
def get_latest_kpi(db: Session = Depends(get_db)):
    row = db.query(WeeklyKPI).order_by(desc(WeeklyKPI.id)).first()
    if not row:
        return {"status": "empty"}
    return {
        "week_start": row.week_start,
        "alert_precision": row.alert_precision,
        "median_roi_1h": row.median_roi_1h,
        "median_roi_6h": row.median_roi_6h,
        "median_roi_24h": row.median_roi_24h,
        "false_positive_rate": row.false_positive_rate,
        "missed_opportunity_rate": row.missed_opportunity_rate,
        "profit_factor": row.profit_factor,
    }



def _create_entity(db: Session, suspicion_score: float = 0.0, skill_score: float = 0.0) -> EntityCluster:
    entity = EntityCluster(suspicion_score=suspicion_score, skill_score=skill_score)
    db.add(entity)
    db.flush()
    return entity


def _ensure_wallet_entity(db: Session, wallet: str, suspicion_score: float = 0.0, skill_score: float = 0.0) -> WalletProfile:
    row = db.query(WalletProfile).filter(WalletProfile.wallet_address == wallet).first()
    if row:
        return row
    entity = _create_entity(db, suspicion_score=suspicion_score, skill_score=skill_score)
    row = WalletProfile(wallet_address=wallet, entity_id=entity.id, inherited_score=0.0)
    db.add(row)
    db.flush()
    return row


@app.post("/cluster/ingest-transfer", response_model=WalletEntityOut)
def ingest_transfer(payload: TransferIn, db: Session = Depends(get_db)):
    source = _ensure_wallet_entity(db, payload.source_wallet, payload.source_suspicion_score, payload.source_skill_score)
    dest = db.query(WalletProfile).filter(WalletProfile.wallet_address == payload.destination_wallet).first()

    source_entity = db.query(EntityCluster).filter(EntityCluster.id == source.entity_id).first()

    if not dest:
        inherited = decayed_inheritance(source_entity.suspicion_score)
        dest = WalletProfile(
            wallet_address=payload.destination_wallet,
            entity_id=source.entity_id,
            inherited_from=payload.source_wallet,
            inherited_score=inherited,
        )
        db.add(dest)
    else:
        if dest.entity_id != source.entity_id and dest.inherited_score < decayed_inheritance(source_entity.suspicion_score):
            dest.entity_id = source.entity_id
            dest.inherited_from = payload.source_wallet
            dest.inherited_score = decayed_inheritance(source_entity.suspicion_score)

    transfer = WalletTransfer(
        source_wallet=payload.source_wallet,
        destination_wallet=payload.destination_wallet,
        token_mint=payload.token_mint,
        amount_ui=payload.amount_ui,
        slot=payload.slot,
    )
    db.add(transfer)
    db.commit()

    return WalletEntityOut(
        wallet_address=dest.wallet_address,
        entity_id=dest.entity_id,
        inherited_from=dest.inherited_from,
        inherited_score=dest.inherited_score,
    )


@app.get("/cluster/entity/{wallet}", response_model=WalletEntityOut)
def get_wallet_entity(wallet: str, db: Session = Depends(get_db)):
    row = db.query(WalletProfile).filter(WalletProfile.wallet_address == wallet).first()
    if not row:
        created = _ensure_wallet_entity(db, wallet)
        db.commit()
        row = created
    return WalletEntityOut(
        wallet_address=row.wallet_address,
        entity_id=row.entity_id,
        inherited_from=row.inherited_from,
        inherited_score=row.inherited_score,
    )


@app.get("/cluster/members/{entity_id}")
def get_entity_members(entity_id: int, db: Session = Depends(get_db)):
    members = db.query(WalletProfile).filter(WalletProfile.entity_id == entity_id).all()
    return {"entity_id": entity_id, "wallets": [m.wallet_address for m in members]}


@app.post("/score/retrain")
def retrain_weights(window_days: int = 30, db: Session = Depends(get_db)):
    if window_days < 1:
        return {"status": "invalid_window"}

    rows = db.query(SignalObservation).all()
    records = [
        {
            "features": r.features,
            "outcome": r.outcome,
            "created_at": r.created_at,
        }
        for r in rows
    ]

    updated = retrain_from_records(records, window_days=window_days)

    for feature_name, weight in updated.items():
        row = db.query(ModelWeight).filter(ModelWeight.feature_name == feature_name).first()
        if not row:
            row = ModelWeight(feature_name=feature_name, weight=weight)
            db.add(row)
        else:
            row.weight = weight
    db.commit()
    return {"status": "retrained", "window_days": window_days, "weights": updated}
