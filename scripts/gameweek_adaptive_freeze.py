"""Version-locked, write-once adaptive shadow for any 2026/27 gameweek.

Reuses the original accepted GW15 builder (registered GW8 formula). Never
changes champion, recalibrates odds, or uses post-match data.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from scripts.freeze_gw15_adaptive import build, VERSION, RULE
from scripts.gameweek_release_gate import fixture_keys, timestamp
from scripts.gameweek_model_governance import adaptive_eligible


def freeze(root: Path, gameweek: int):
    root = Path(root)
    if not adaptive_eligible(gameweek):
        raise ValueError("Adaptive v1.0 retired after GW15; refuse new official shadow release")
    prefix = f"2026_27_gw{gameweek:02d}"
    live = root / "data/live"
    model_path = live / "predictions" / f"{prefix}_predictions.csv"
    markets = sorted((live / "market").glob(f"{prefix}_opening_market_official_*.csv"))
    output = live / "challenger_predictions" / f"{prefix}_adaptive_confidence_v1.csv"
    manifest = output.with_suffix(".json")
    if output.exists() or manifest.exists():
        raise FileExistsError("Original adaptive release exists; refusing overwrite")
    if not model_path.is_file() or len(markets) != 1:
        raise ValueError("Exactly one model and original official market required")
    model = pd.read_csv(model_path)
    market = pd.read_csv(markets[0])
    if len(model) != 10 or len(market) != 10:
        raise ValueError("Exactly ten frozen model and market rows required")
    if set(model.ModelVersion) != {"Model2_v1.0"}:
        raise ValueError("Model2 version not registered")
    if fixture_keys(model.to_dict("records"), gameweek) != fixture_keys(market.to_dict("records"), gameweek):
        raise ValueError("Model and market fixtures disagree")
    if "SnapshotTimestamp" not in market or "KickoffUTC" not in model:
        raise ValueError("Source timestamps missing")
    for r in model.to_dict("records"):
        if timestamp(str(r["PredictionTimestamp"])) >= timestamp(str(r["KickoffUTC"])):
            raise ValueError("Model capture occurred after kickoff")
    model_kickoff = {(r["FixtureDate"],r["HomeTeam"],r["AwayTeam"]):timestamp(str(r["KickoffUTC"])) for r in model.to_dict("records")}
    for r in market.to_dict("records"):
        key = (r["FixtureDate"],r["HomeTeam"],r["AwayTeam"])
        if timestamp(str(r["SnapshotTimestamp"])) >= model_kickoff[key]:
            raise ValueError("Market capture occurred after kickoff")
    out = build(model, market, gameweek)
    metadata = {
        "version": VERSION, "gameweek": gameweek, "status": "ProspectiveChallenger",
        "frozen_utc": datetime.now(timezone.utc).isoformat(),
        "original_registration": "2026-10-23T09:43:21.823146+00:00",
        "rule": RULE, "model_source": str(model_path.relative_to(root)),
        "market_source": str(markets[0].relative_to(root)),
        "model_sha256": hashlib.sha256(model_path.read_bytes()).hexdigest(),
        "market_sha256": hashlib.sha256(markets[0].read_bytes()).hexdigest(),
        "fixtures": len(out), "note": "Unpromoted original adaptive shadow. Issue #41 pending."
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as f:
        out.to_csv(f, index=False)
    with manifest.open("x", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    return output, manifest
