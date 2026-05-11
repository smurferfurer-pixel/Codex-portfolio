from app.detector import bundle_score, severity_from_score


class DummyEvent:
    def __init__(self, wallet_address: str, slot: int, priority_fee_lamports: int, event_type: str):
        self.wallet_address = wallet_address
        self.slot = slot
        self.priority_fee_lamports = priority_fee_lamports
        self.event_type = event_type


def test_bundle_score_empty_events_returns_zero_and_no_reasons():
    score, reasons = bundle_score([])
    assert score == 0.0
    assert reasons == []


def test_bundle_score_detects_swap_heavy_temporal_burst_and_fee_similarity():
    events = [
        DummyEvent("w1", 100, 1000, "SWAP_BUY"),
        DummyEvent("w2", 100, 1200, "SWAP_SELL"),
        DummyEvent("w3", 101, 900, "SWAP_BUY"),
        DummyEvent("w4", 101, 1100, "SWAP_SELL"),
        DummyEvent("w5", 101, 1050, "SWAP_BUY"),
        DummyEvent("w6", 101, 950, "SWAP_BUY"),
    ]

    score, reasons = bundle_score(events)

    assert score > 40
    assert "TEMPORAL_BURST" in reasons
    assert "PRIORITY_FEE_SIMILARITY" in reasons
    assert "SWAP_HEAVY_CLUSTER" in reasons


def test_severity_from_score_thresholds():
    assert severity_from_score(0) == "LOW"
    assert severity_from_score(39.99) == "LOW"
    assert severity_from_score(40) == "MEDIUM"
    assert severity_from_score(69.99) == "MEDIUM"
    assert severity_from_score(70) == "HIGH"
    assert severity_from_score(84.99) == "HIGH"
    assert severity_from_score(85) == "CRITICAL"
