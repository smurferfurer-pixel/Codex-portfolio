from __future__ import annotations

import math
from dataclasses import dataclass

FEATURE_KEYS = [
    "wallet_cluster_quality",
    "entry_timing_quality",
    "bundler_participation",
    "funding_source_risk",
    "historical_pattern_win_rate",
    "liquidity_volatility_context",
]


@dataclass
class SignalFeatures:
    wallet_cluster_quality: float
    entry_timing_quality: float
    bundler_participation: float
    funding_source_risk: float
    historical_pattern_win_rate: float
    liquidity_volatility_context: float

    def as_dict(self) -> dict[str, float]:
        return {
            "wallet_cluster_quality": self.wallet_cluster_quality,
            "entry_timing_quality": self.entry_timing_quality,
            "bundler_participation": self.bundler_participation,
            "funding_source_risk": self.funding_source_risk,
            "historical_pattern_win_rate": self.historical_pattern_win_rate,
            "liquidity_volatility_context": self.liquidity_volatility_context,
        }


def default_weights() -> dict[str, float]:
    return {
        "wallet_cluster_quality": 0.20,
        "entry_timing_quality": 0.20,
        "bundler_participation": 0.15,
        "funding_source_risk": -0.15,
        "historical_pattern_win_rate": 0.20,
        "liquidity_volatility_context": 0.10,
    }


def sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


def weighted_score(features: dict[str, float], weights: dict[str, float]) -> float:
    z = sum(features[k] * weights.get(k, 0.0) for k in FEATURE_KEYS)
    return round(sigmoid(z), 6)


def online_update(weights: dict[str, float], features: dict[str, float], outcome: int, lr: float = 0.05) -> dict[str, float]:
    pred = weighted_score(features, weights)
    error = outcome - pred
    updated = dict(weights)
    for key in FEATURE_KEYS:
        updated[key] = round(updated.get(key, 0.0) + lr * error * features[key], 6)
    return updated
