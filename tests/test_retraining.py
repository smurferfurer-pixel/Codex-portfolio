from datetime import datetime, timedelta, timezone

from app.retraining import retrain_from_records


def test_retrain_from_records_uses_window_and_returns_feature_weights():
    now = datetime.now(timezone.utc)
    records = [
        {
            "features": {
                "wallet_cluster_quality": 1.0,
                "entry_timing_quality": 0.7,
                "bundler_participation": 0.6,
                "funding_source_risk": 0.1,
                "historical_pattern_win_rate": 0.9,
                "liquidity_volatility_context": 0.4,
            },
            "outcome": 1,
            "created_at": now,
        },
        {
            "features": {
                "wallet_cluster_quality": 0.2,
                "entry_timing_quality": 0.3,
                "bundler_participation": 0.2,
                "funding_source_risk": 0.7,
                "historical_pattern_win_rate": 0.1,
                "liquidity_volatility_context": 0.5,
            },
            "outcome": 0,
            "created_at": now - timedelta(days=2),
        },
    ]

    weights = retrain_from_records(records, window_days=30)
    assert "wallet_cluster_quality" in weights
    assert weights["wallet_cluster_quality"] > 0
