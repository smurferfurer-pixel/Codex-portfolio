from collections import Counter
from .models import TxEvent


def bundle_score(events: list[TxEvent]) -> tuple[float, list[str]]:
    if not events:
        return 0.0, []

    unique_wallets = len({e.wallet_address for e in events})
    slots = [e.slot for e in events]
    slot_span = (max(slots) - min(slots)) + 1
    fees = [e.priority_fee_lamports for e in events]
    event_types = Counter(e.event_type for e in events)

    temporal_burst = min(25.0, (len(events) / max(1, slot_span)) * 5)
    wallet_density = min(20.0, unique_wallets * 2)
    fee_similarity = 15.0 if max(fees) - min(fees) < 5000 else 5.0
    swap_focus = 20.0 if (event_types.get("SWAP_BUY", 0) + event_types.get("SWAP_SELL", 0)) / len(events) > 0.7 else 8.0
    activity_size = min(20.0, len(events) * 1.2)

    score = temporal_burst + wallet_density + fee_similarity + swap_focus + activity_size

    reasons = []
    if temporal_burst > 15:
        reasons.append("TEMPORAL_BURST")
    if fee_similarity >= 15:
        reasons.append("PRIORITY_FEE_SIMILARITY")
    if swap_focus >= 20:
        reasons.append("SWAP_HEAVY_CLUSTER")

    return min(100.0, round(score, 2)), reasons


def severity_from_score(score: float) -> str:
    if score >= 85:
        return "CRITICAL"
    if score >= 70:
        return "HIGH"
    if score >= 40:
        return "MEDIUM"
    return "LOW"
