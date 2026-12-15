"""Prospectively recorded adaptive v1.0 retirement decision.

The original GW8-GW15 experiment is immutable. From GW16 onwards the active
release comprises Model2 benchmark, market-only external comparator, and the
fixed 40/60 provisional primary. No adaptive forecast is to be generated,
scored or included in a post-retirement comparison.

DO NOT change any old frozen file or the original adaptive calculation code.
"""
from pathlib import Path

RETIREMENT_FIRST_GAMEWEEK = 16
LAST_REGISTERED_ADAPTIVE_GAMEWEEK = 15
ACTIVE_APPROACHES = (
    "Model2_v1.0",
    "Market_only_GW15",
    "Model2_OpeningMarket_40_60_v1.0",
)
ADAPTIVE_LABEL = "AdaptiveMarketConfidence_v1.0"


def adaptive_eligible(gameweek: int) -> bool:
    if not 1 <= gameweek <= 38:
        raise ValueError("Invalid 2026/27 gameweek")
    return 8 <= gameweek <= LAST_REGISTERED_ADAPTIVE_GAMEWEEK


def require_no_adaptive_release(root: Path, gameweek: int):
    """Fail closed if a retired challenger is accidentally frozen for GW16+."""
    if gameweek < RETIREMENT_FIRST_GAMEWEEK:
        return
    folder = Path(root) / "data/live/challenger_predictions"
    stem = f"2026_27_gw{gameweek:02d}_adaptive_confidence_v1"
    if any((folder / (stem + ext)).exists() for ext in (".csv", ".json")):
        raise ValueError(f"GW{gameweek} contains retired adaptive v1.0 artifact")


def expected_approaches(gameweek: int) -> tuple[str, ...]:
    return ACTIVE_APPROACHES + ((ADAPTIVE_LABEL,) if adaptive_eligible(gameweek) else ())
