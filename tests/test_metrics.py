from app.metrics import compute_weekly_kpis, auto_adjust


def test_compute_weekly_kpis_and_profit_factor():
    records = [
        {"predicted_score": 0.9, "outcome": 1, "roi_1h": 0.05, "roi_6h": 0.1, "roi_24h": 0.2},
        {"predicted_score": 0.8, "outcome": 0, "roi_1h": -0.02, "roi_6h": -0.03, "roi_24h": -0.05},
        {"predicted_score": 0.4, "outcome": 1, "roi_1h": 0.01, "roi_6h": 0.02, "roi_24h": 0.04},
    ]
    kpi = compute_weekly_kpis(records, 0.6)
    assert kpi.alert_precision == 0.5
    assert kpi.false_positive_rate == 0.5
    assert kpi.missed_opportunity_rate == 0.5
    assert kpi.profit_factor == 4.0


def test_auto_adjust_tightens_threshold_when_precision_low():
    assert auto_adjust(0.6, precision=0.4, target_precision=0.6) > 0.6
