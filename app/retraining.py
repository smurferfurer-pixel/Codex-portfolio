from __future__ import annotations

from datetime import datetime, timedelta, timezone

from .scoring import FEATURE_KEYS, default_weights


def retrain_from_records(records: list[dict], window_days: int = 30) -> dict[str, float]:
    # lightweight rolling-window retrain: feature/outcome covariance style update
    cutoff = datetime.now(timezone.utc) - timedelta(days=window_days)
    filtered = [r for r in records if r.get("created_at") and r["created_at"] >= cutoff and r.get("outcome") in (0, 1)]
    if not filtered:
        return default_weights()

    n = len(filtered)
    mean_outcome = sum(r["outcome"] for r in filtered) / n
    new_weights: dict[str, float] = {}
    for key in FEATURE_KEYS:
        mean_feature = sum(r["features"].get(key, 0.0) for r in filtered) / n
        cov = sum((r["features"].get(key, 0.0) - mean_feature) * (r["outcome"] - mean_outcome) for r in filtered) / n
        new_weights[key] = round(cov, 6)

    return new_weights
