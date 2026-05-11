from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ClusterUpdate:
    entity_id: int
    inherited_score: float
    is_new_wallet: bool


def decayed_inheritance(score: float, decay: float = 0.85) -> float:
    return round(max(0.0, score * decay), 6)
