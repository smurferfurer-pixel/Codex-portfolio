from app.scoring import default_weights, online_update, weighted_score


def test_weighted_score_in_unit_interval():
    features = {
        "wallet_cluster_quality": 0.8,
        "entry_timing_quality": 0.7,
        "bundler_participation": 0.4,
        "funding_source_risk": 0.2,
        "historical_pattern_win_rate": 0.6,
        "liquidity_volatility_context": 0.5,
    }
    score = weighted_score(features, default_weights())
    assert 0.0 <= score <= 1.0


def test_online_update_increases_positive_signal_weights_after_win():
    features = {
        "wallet_cluster_quality": 1.0,
        "entry_timing_quality": 1.0,
        "bundler_participation": 1.0,
        "funding_source_risk": 0.0,
        "historical_pattern_win_rate": 1.0,
        "liquidity_volatility_context": 1.0,
    }
    weights = default_weights()
    updated = online_update(weights, features, outcome=1)
    assert updated["wallet_cluster_quality"] > weights["wallet_cluster_quality"]
    assert updated["entry_timing_quality"] > weights["entry_timing_quality"]
