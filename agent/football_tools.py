from analytics.football_analytics import (
    get_team_record,
    get_team_form,
    get_form_summary,
    get_league_table,
    get_home_away_record,
    get_head_to_head,
    compare_teams,
)

from prediction.fixture_predictor import (
    predict_fixture as run_fixture_prediction
)


def team_record(
    team: str,
    season: str,
):
    """
    Get a team's overall Premier League record
    for a specific season.
    """

    result = get_team_record(
        team,
        season
    )

    return {
        "type":
            "team_record",

        "data":
            result.to_dict(
                orient="records"
            ),
    }


def recent_form(
    team: str,
    games: int = 10,
):
    """
    Get a team's most recent Premier League matches.
    """

    result = get_team_form(
        team,
        games
    )

    return {
        "type":
            "recent_form",

        "data":
            result.to_dict(
                orient="records"
            ),
    }


def _current_season_form(team: str, games: int):
    """Read verified 2026/27 result snapshots without modifying DuckDB or forecasts."""
    from pathlib import Path
    import pandas as pd

    folder = Path(__file__).resolve().parent.parent / "data/live/results"
    files = sorted(folder.glob("2026_27_gw??_results.csv"))
    all_matches = []
    seen = set()
    verified_gameweeks = {}
    for file in files:
        frame = pd.read_csv(file)
        required = {"Season", "FixtureId", "FixtureDate", "HomeTeam", "AwayTeam",
                    "Status", "ActualHomeGoals", "ActualAwayGoals"}
        if not required.issubset(frame.columns):
            continue
        if len(frame) != 10 or (frame["Status"] != "FINISHED").any():
            continue
        if frame[["FixtureId", "FixtureDate"]].duplicated().any():
            continue
        if not (frame["Season"] == "2026/27").all():
            continue
        # Only fully complete, consistent snapshot files can be sources.
        if ("Gameweek" not in frame.columns or "ResultTimestamp" not in frame.columns
                or frame["FixtureId"].duplicated().any()
                or frame["ActualHomeGoals"].isna().any()
                or frame["ActualAwayGoals"].isna().any()):
            continue
        import re
        fixture_file = re.fullmatch(r"2026_27_gw(\d{2})_results\.csv", file.name)
        if not fixture_file:
            continue
        gw = int(fixture_file.group(1))
        if not frame["Gameweek"].eq(gw).all():
            continue
        captures = pd.to_datetime(frame["ResultTimestamp"], utc=True, errors="coerce")
        # GW10 has a missing capture-time cell despite all ten matches
        # being FINISHED and the scorelines valid. Missing capture metadata
        # must not silently delete verified match results from a last-N
        # window. Never invent that missing capture timestamp.
        verified_gameweeks[gw] = {
            "snapshot_as_of_utc": (
                captures.max().isoformat() if captures.notna().any() else None),
            "capture_metadata_complete": bool(captures.notna().all()),
            "last_match_date": str(frame["FixtureDate"].max()),
        }
        for _, row in frame.iterrows():
            key = (str(row["FixtureDate"]), str(row["HomeTeam"]), str(row["AwayTeam"]))
            if key in seen:
                continue
            seen.add(key)
            home, away = str(row["HomeTeam"]), str(row["AwayTeam"])
            hg, ag = row["ActualHomeGoals"], row["ActualAwayGoals"]
            if pd.isna(hg) or pd.isna(ag) or int(hg) < 0 or int(ag) < 0:
                continue
            if team == home or team == away:
                gf, ga = (int(hg), int(ag)) if team == home else (int(ag), int(hg))
                all_matches.append((str(row["FixtureDate"]), gf, ga, key,
                                    "Home" if team == home else "Away"))
    # Fill an incomplete current-season window using completed 2025/26 matches.
    # Historical analytics data is read-only and must precede 2026/27 results.
    if len(all_matches) < games:
        try:
            historical = get_team_form(team, games)
            for _, row in historical.iterrows():
                if str(row["Season"]) != "2025/26":
                    continue
                gf, ga = int(row["GoalsFor"]), int(row["GoalsAgainst"])
                date = str(row["Date"])[:10]
                venue = {"h": "Home", "home": "Home",
                         "a": "Away", "away": "Away"}.get(
                             str(row.get("Venue", "")).strip().lower())
                all_matches.append((date, gf, ga,
                                    ("2025/26", date, str(row["Opponent"])), venue))
        except ValueError:
            # Newly promoted sides may not have a 2025/26 Premier League record.
            pass
    all_matches.sort(key=lambda item: (item[0], item[3]), reverse=True)
    matches = all_matches[:games]
    # Archive freshness is a saved source timestamp, not a live API claim.
    latest_gw = max(verified_gameweeks, default=None)
    freshness = {
        "latest_completed_gameweek": latest_gw,
        "latest_result_date": (
            verified_gameweeks[latest_gw]["last_match_date"] if latest_gw is not None else None),
        "result_snapshot_as_of_utc": (
            verified_gameweeks[latest_gw]["snapshot_as_of_utc"] if latest_gw is not None else None),
        "verified_completed_gameweeks": sorted(verified_gameweeks),
        "freshness_note": "Repository-archived completed results only; not a live fixture feed.",
    }
    if not matches:
        return {"type": "form_summary", "season": "2026/27",
                "source": "data/live/results/2026_27_gw??_results.csv",
                "requested_games": games, **freshness, "data": []}
    seasons = sorted({"2025/26" if m[0] < "2026-07-01" else "2026/27" for m in matches}, reverse=True)
    wins = sum(m[1] > m[2] for m in matches)
    draws = sum(m[1] == m[2] for m in matches)
    losses = len(matches) - wins - draws
    points = 3 * wins + draws
    # Scoreline patterns are facts, not claims about *causes* of defending.
    # Matches are sorted most recent first. The previous-five split is only
    # available when the requested window contains at least ten actual games.
    defensive_breakdown = {
        "CleanSheets": sum(m[2] == 0 for m in matches),
        "Conceded2Plus": sum(m[2] >= 2 for m in matches),
    }
    # Venue splits refer to the SAME recent-match window as the overall totals.
    # Incomplete historic venue metadata must not produce a confident conclusion.
    venue_split = {}
    for venue in ("Home", "Away"):
        subset = [m for m in matches if m[4] == venue]
        conceded = sum(m[2] for m in subset)
        scored = sum(m[1] for m in subset)
        venue_split[venue] = {
            "Played": len(subset),
            "GoalsFor": scored,
            "GoalsForPerGame": round(scored / len(subset), 2) if subset else None,
            "GoalsAgainst": conceded,
            "GoalsAgainstPerGame": round(conceded / len(subset), 2) if subset else None,
        }
    venue_known = sum(m[4] in ("Home", "Away") for m in matches)
    if len(matches) >= 10:
        defensive_breakdown.update({
            "ConcededRecent5": sum(m[2] for m in matches[:5]),
            "ConcededPrevious5": sum(m[2] for m in matches[5:10]),
            "ScoredRecent5": sum(m[1] for m in matches[:5]),
            "ScoredPrevious5": sum(m[1] for m in matches[5:10]),
            "PointsRecent5": sum(3 if m[1] > m[2] else 1 if m[1] == m[2] else 0
                                 for m in matches[:5]),
            "PointsPrevious5": sum(3 if m[1] > m[2] else 1 if m[1] == m[2] else 0
                                   for m in matches[5:10]),
        })
    current_used = sum(m[0] >= "2026-07-01" for m in matches)
    return {"type": "form_summary", "season": ", ".join(seasons),
            "source": "verified 2026/27 gameweek results snapshots and 2025/26 DuckDB team_match_stats",
            "requested_games": games, **freshness,
            "current_season_matches_used": current_used,
            "previous_season_matches_used": len(matches) - current_used,
            "data": [{**defensive_breakdown,
                      "VenueKnown": venue_known, "VenueSplit": venue_split,
                      "Played": len(matches), "Won": wins, "Drawn": draws,
                      "Lost": losses, "Points": points,
                      "PointsPerGame": round(points / len(matches), 2),
                      "GoalsFor": sum(m[1] for m in matches),
                      "GoalsAgainst": sum(m[2] for m in matches)}]}


def form_summary(
    team: str,
    games: int = 10,
    season: str = None,
):
    """
    Summarise a team's recent performance.
    """

    if season == "2026/27":
        return _current_season_form(team, games)

    result = get_form_summary(
        team,
        games,
        season=season,
    )

    return {
        "type":
            "form_summary",
        "season": season or "all available seasons",
        "source": (f"historical Premier League DuckDB team_match_stats, "
                   f"season {season}" if season else
                   "historical Premier League DuckDB team_match_stats, all seasons"),

        "data":
            result.to_dict(
                orient="records"
            ),
    }


def league_table(
    season: str,
):
    """
    Get the Premier League table for a season.
    """

    result = get_league_table(
        season
    )

    result = result.reset_index()

    return {
        "type":
            "league_table",

        "data":
            result.to_dict(
                orient="records"
            ),
    }


def home_away_record(
    team: str,
    season: str,
):
    """
    Compare a team's home and away performance.
    """

    result = get_home_away_record(
        team,
        season
    )

    return {
        "type":
            "home_away_record",

        "data":
            result.to_dict(
                orient="records"
            ),
    }


def head_to_head(
    team1: str,
    team2: str,
):
    """
    Get historical Premier League meetings
    between two teams.
    """

    result = get_head_to_head(
        team1,
        team2
    )

    return {
        "type":
            "head_to_head",

        "data":
            result.to_dict(
                orient="records"
            ),
    }


def team_comparison(
    team1: str,
    team2: str,
    season: str,
):
    """
    Compare two Premier League teams.
    """

    result = compare_teams(
        team1,
        team2,
        season
    )

    return {
        "type":
            "team_comparison",

        "data":
            result.to_dict(
                orient="records"
            ),
    }


def fixture_prediction(
    home_team: str,
    away_team: str,
):
    """
    Predict the probabilities of a future Premier League
    fixture using the Model 2 Poisson prediction engine.

    Args:
        home_team: The home team.
        away_team: The away team.

    Returns:
        Home win, draw and away win probabilities,
        expected goals and likely scorelines.
    """

    return run_fixture_prediction(
        home_team,
        away_team,
    )

def frozen_gameweek_predictions(gameweek: int = 8):
    """Read previously frozen, immutable match forecasts. No live recomputation."""
    from pathlib import Path
    import pandas as pd

    gw = int(gameweek)
    if not 1 <= gw <= 38:
        return {"type": "frozen_gameweek_predictions", "error": "Gameweek must be 1 to 38."}
    root = Path(__file__).resolve().parent.parent / "data" / "live"
    prefix = f"2026_27_gw{gw:02d}"
    base_path = root / "predictions" / f"{prefix}_predictions.csv"
    if not base_path.exists():
        return {"type": "frozen_gameweek_predictions", "gameweek": gw, "error": "No frozen forecasts found for this gameweek."}
    model = pd.read_csv(base_path)
    if len(model) != 10:
        return {"type": "frozen_gameweek_predictions", "gameweek": gw, "error": "Incomplete frozen benchmark; refusing to present."}
    keys = ["FixtureDate", "HomeTeam", "AwayTeam"]
    if model[keys].duplicated().any():
        return {"type": "frozen_gameweek_predictions", "gameweek": gw, "error": "Duplicate benchmark fixtures."}
    blend_path = root / "challenger_predictions" / f"{prefix}_market_shadow_predictions.csv"
    adaptive_path = root / "challenger_predictions" / f"{prefix}_adaptive_confidence_v1.csv"
    combined = model.copy()
    variants = []
    if blend_path.exists():
        blend = pd.read_csv(blend_path)
        if len(blend) != 10 or blend[keys].duplicated().any():
            return {"type": "frozen_gameweek_predictions", "gameweek": gw, "error": "Incomplete or duplicate 40/60 forecast."}
        combined = combined.merge(
            blend[keys + ["ShadowHomeProbability", "ShadowDrawProbability", "ShadowAwayProbability", "ShadowPredictedResult"]],
            on=keys, validate="one_to_one", how="left"
        )
        if combined["ShadowHomeProbability"].isna().any():
            return {"type": "frozen_gameweek_predictions", "gameweek": gw, "error": "Champion fixtures do not match benchmark."}
        variants.append("Model2_OpeningMarket_40_60_v1.0")
    if adaptive_path.exists():
        adaptive = pd.read_csv(adaptive_path)
        if len(adaptive) != 10 or adaptive[keys].duplicated().any():
            return {"type": "frozen_gameweek_predictions", "gameweek": gw, "error": "Incomplete adaptive forecast."}
        combined = combined.merge(
            adaptive[keys + ["HomeProbability", "DrawProbability", "AwayProbability", "PredictedResult"]].rename(columns={
                "HomeProbability": "AdaptiveHomeProbability", "DrawProbability": "AdaptiveDrawProbability",
                "AwayProbability": "AdaptiveAwayProbability", "PredictedResult": "AdaptivePredictedResult"
            }),
            on=keys, validate="one_to_one", how="left"
        )
        if combined["AdaptiveHomeProbability"].isna().any():
            return {"type": "frozen_gameweek_predictions", "gameweek": gw, "error": "Adaptive fixtures do not match benchmark."}
        variants.append("AdaptiveMarketConfidence_v1.0")
    columns = keys + ["ModelVersion", "PredictedResult", "MostLikelyScore",
                      "HomeWinProbability", "DrawProbability", "AwayWinProbability"]
    columns += [c for c in ["ShadowHomeProbability", "ShadowDrawProbability", "ShadowAwayProbability",
                             "ShadowPredictedResult", "AdaptiveHomeProbability", "AdaptiveDrawProbability",
                             "AdaptiveAwayProbability", "AdaptivePredictedResult"] if c in combined]
    output = combined[columns].where(pd.notnull(combined[columns]), None)
    return {
        "type": "frozen_gameweek_predictions",
        "gameweek": gw,
        "source": str(base_path.relative_to(root.parent.parent)),
        "models": ["Model2_v1.0"] + variants,
        "note": "Model 2 supplies historical most-likely scorelines; blended forecasts do not generate their own exact scores. All probabilities come from frozen files.",
        "data": output.to_dict(orient="records")
    }


def experiment_history(experiment: str):
    """Read a versioned project experiment note, never infer missing results."""
    from pathlib import Path
    notes = {"H07": "docs/experiments/H07_PLAYER_INTELLIGENCE.md"}
    code = experiment.strip().upper()
    if code not in notes:
        return {"type": "experiment_history", "error": f"No approved experiment document for {code}."}
    path = Path(__file__).resolve().parent.parent / notes[code]
    if not path.is_file():
        return {"type": "experiment_history", "error": "Experiment document not found."}
    content = path.read_text(encoding="utf-8-sig")
    final_heading = "## Final decision: park H07"
    final_note = content.split(final_heading, 1)[-1].strip() if final_heading in content else None
    return {
        "type": "experiment_history", "experiment": code,
        "source": notes[code],
        "status": "Parked / no deployable improvement established",
        "historical_2025_26": {
            "Model 2": {"accuracy_pct": 51.85, "log_loss": 1.0263, "brier": 0.6152},
            "H07 xG+xA": {"accuracy_pct": 51.28, "log_loss": 1.0279, "brier": 0.6168},
        },
        "decision": "Do not promote H07. Historical 2025/26 validation did not beat frozen Model 2.",
        "final_decision_note": final_note[:3000] if final_note else "See source document.",
        "note": "Historical experiment, not a GW8 prospective forecast. No separately frozen H07 GW7 forecast."
    }


def model_performance():
    """Read the latest documented prospective scorecard, without inventing GW8 results."""
    from pathlib import Path
    import re
    source = "docs/gameweeks/GW07.md"
    path = Path(__file__).resolve().parent.parent / source
    if not path.exists():
        return {"type": "model_performance", "error": "Verified performance report unavailable."}
    doc = path.read_text(encoding="utf-8-sig")
    section = doc.split("### Prospective performance", 1)
    if len(section) < 2:
        return {"type": "model_performance", "error": "No prospective scorecard in report."}
    section = section[1].split("### Findings", 1)[0]
    rows = []
    for line in section.splitlines():
        parts = [part.strip() for part in line.strip().strip("|").split("|")]
        if len(parts) == 6 and parts[0] in ("GW6", "GW7", "GW6-GW7") and parts[1] in ("Model 2", "40/60"):
            rows.append({"period": parts[0], "model": parts[1],
                         "correct": parts[2], "accuracy": parts[3],
                         "log_loss": parts[4], "brier": parts[5]})
    if len(rows) != 6:
        return {"type": "model_performance", "error": "Scorecard incomplete or changed; refusing to infer missing results."}
    # GW7 is retained as historical evidence. GW8 is the newer completed
    # report, not a replacement for the original 20-match comparison.
    gw8_source = "docs/gameweeks/GW08.md"
    gw8_path = Path(__file__).resolve().parent.parent / gw8_source
    latest = []
    if gw8_path.exists():
        gw8_doc = gw8_path.read_text(encoding="utf-8-sig")
        section = gw8_doc.split("## GW8 prospective results", 1)
        if len(section) == 2:
            section = section[1].split("## Comparable prospective", 1)[0]
            names = {
                "Frozen market-only implied probabilities": "Market only",
                "Frozen 40/60 market–Model 2 blend": "40/60",
                "Frozen adaptive-confidence blend (GW8 prospective challenger)": "Adaptive",
                "Frozen Model 2 benchmark": "Model 2",
            }
            for line in section.splitlines():
                parts = [p.strip() for p in line.strip().strip("|").split("|")]
                if len(parts) == 5 and parts[0] in names:
                    latest.append({"period": "GW8", "model": names[parts[0]],
                                   "correct": parts[1], "accuracy": parts[2],
                                   "log_loss": parts[3], "brier": parts[4]})
    if len(latest) != 4:
        return {"type": "model_performance", "error": "Verified GW8 report missing or incomplete; refusing stale performance."}
    return {"type": "model_performance", "source": gw8_source,
            "historical_source": source,
            "completed_period": "GW8 (10 matches), with GW6-GW7 historical comparison",
            "metrics": rows,
            "latest_metrics": latest,
            "note": "GW8 has completed and been evaluated. The 40/60 blend remains a provisional candidate, not a formally promoted champion. GW8 is only ten matches; no proven winner."}


def next_meeting(team1: str, team2: str):
    """Find the next scheduled league meeting from live official FPL fixtures."""
    from datetime import datetime, timezone
    import requests

    url = "https://fantasy.premierleague.com/api/fixtures/"
    try:
        fixtures_response = requests.get(url, timeout=12)
        fixtures_response.raise_for_status()
        bootstrap_response = requests.get(
            "https://fantasy.premierleague.com/api/bootstrap-static/", timeout=12
        )
        bootstrap_response.raise_for_status()
        fixtures = fixtures_response.json()
        names = {int(t["id"]): t["name"] for t in bootstrap_response.json()["teams"]}
        aliases = {
            "man city": "manchester city", "man united": "manchester united",
            "tottenham": "tottenham hotspur", "spurs": "tottenham hotspur",
            "nott'm forest": "nottingham forest",
            "brighton": "brighton and hove albion",
        }
        def norm(s):
            return "".join(c for c in aliases.get(s.lower(), s.lower()) if c.isalnum())
        target = {norm(team1), norm(team2)}
        now = datetime.now(timezone.utc)
        upcoming = []
        for fixture in fixtures:
            if fixture.get("finished") or not fixture.get("kickoff_time"):
                continue
            kickoff = datetime.fromisoformat(fixture["kickoff_time"].replace("Z", "+00:00"))
            home = names[int(fixture["team_h"])]
            away = names[int(fixture["team_a"])]
            if kickoff > now and {norm(home), norm(away)} == target:
                upcoming.append((kickoff, home, away, fixture.get("event")))
        if not upcoming:
            return {"type": "next_meeting", "source": url, "fixture": None,
                    "note": "No future league meeting was found in the current FPL schedule."}
        kickoff, home, away, gw = min(upcoming)
        return {"type": "next_meeting", "source": url,
                "fixture": {"HomeTeam": home, "AwayTeam": away,
                            "KickoffUTC": kickoff.isoformat(), "Gameweek": gw}}
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        return {"type": "next_meeting", "source": url, "fixture": None,
                "error": f"Fixture schedule unavailable ({type(exc).__name__})."}
