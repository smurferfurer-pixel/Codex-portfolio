from __future__ import annotations

from dataclasses import dataclass
from statistics import median


@dataclass
class WeeklyKPI:
    alert_precision: float
    median_roi_1h: float
    median_roi_6h: float
    median_roi_24h: float
    false_positive_rate: float
    missed_opportunity_rate: float
    profit_factor: float


def safe_median(values: list[float]) -> float:
    return round(median(values), 6) if values else 0.0


def compute_weekly_kpis(records: list[dict], score_threshold: float) -> WeeklyKPI:
    if not records:
        return WeeklyKPI(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)

    alerted = [r for r in records if r["predicted_score"] >= score_threshold]
    profitable = [r for r in records if r.get("outcome") == 1]

    true_pos = [r for r in alerted if r.get("outcome") == 1]
    false_pos = [r for r in alerted if r.get("outcome") == 0]
    missed = [r for r in records if r["predicted_score"] < score_threshold and r.get("outcome") == 1]

    alert_precision = len(true_pos) / len(alerted) if alerted else 0.0
    false_positive_rate = len(false_pos) / len(alerted) if alerted else 0.0
    missed_opportunity_rate = len(missed) / len(profitable) if profitable else 0.0

    roi1 = [r.get("roi_1h", 0.0) for r in alerted]
    roi6 = [r.get("roi_6h", 0.0) for r in alerted]
    roi24 = [r.get("roi_24h", 0.0) for r in alerted]

    gross_wins = sum(max(0.0, r.get("roi_24h", 0.0)) for r in alerted)
    gross_losses = sum(abs(min(0.0, r.get("roi_24h", 0.0))) for r in alerted)
    profit_factor = (gross_wins / gross_losses) if gross_losses > 0 else (gross_wins if gross_wins > 0 else 0.0)

    return WeeklyKPI(
        alert_precision=round(alert_precision, 6),
        median_roi_1h=safe_median(roi1),
        median_roi_6h=safe_median(roi6),
        median_roi_24h=safe_median(roi24),
        false_positive_rate=round(false_positive_rate, 6),
        missed_opportunity_rate=round(missed_opportunity_rate, 6),
        profit_factor=round(profit_factor, 6),
    )


def auto_adjust(score_threshold: float, precision: float, target_precision: float = 0.6) -> float:
    if precision < target_precision:
        return min(0.95, round(score_threshold + 0.02, 6))
    return max(0.4, round(score_threshold - 0.01, 6))
