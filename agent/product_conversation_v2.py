"""Integrated, facts-first product route for the private Football Copilot V2.

No new planning model. Supported completed-match questions use existing
verified read-only tools, conversational scope and audited conclusions.
Unsupported/prediction requests go to the existing V2 Conversation, if an
explicitly configured provider is available. This is NOT production promotion.
"""
from __future__ import annotations

from dataclasses import replace
import re

from agent.historical_verified_v2 import answer_full_season

from agent.investigator_v2 import Investigator, parse_scope, requirements
from scripts.audit_v2_investigator_answers import audit_answer


class _CompiledPlanner:
    """Choose exact read-only requirements without a remote model."""
    def __init__(self):
        self.first = []
        self.later = []
        self.calls = 0

    def configure(self, scope):
        compiled = requirements(scope)
        self.first = compiled[:3]
        self.later = compiled[3:]
        if scope.investigate_why and not scope.opposition and len(scope.teams) == 2:
            candidate = {"name": "compare_opponent_strength", "arguments": {
                "team1": scope.teams[0], "team2": scope.teams[1],
                "games": scope.games}}
            if scope.games is not None and candidate not in compiled:
                self.later.append(candidate)
        self.calls = 0

    def __call__(self, instruction):
        self.calls += 1
        if "Second and FINAL pass" in instruction:
            return self.later[:3]
        return self.first


def suggested_followups(scope) -> list[str]:
    """Two grounded next questions based only on the previous verified scope.

    These are suggestions, never hidden background tool calls.  A fresh query
    still goes through the normal deterministic parser and evidence audit.
    """
    if not scope or not scope.teams or scope.games is None:
        return []
    if not 1 <= scope.games <= 30:
        return []
    if len(scope.teams) == 2:
        a, b = scope.teams
        prefix = f"Compare {a} and {b}"
        if scope.focus == "attack":
            choices = [
                f"{prefix}'s defending over their last {scope.games} matches.",
                f"How does {a} versus {b} home and away scoring compare over their last {scope.games} matches?",
            ]
        else:
            choices = [
                f"{prefix}'s goals scored over their last {scope.games} matches.",
                f"How do {a} and {b} compare defensively at home and away over their last {scope.games} matches?",
            ]
        return choices
    team = scope.teams[0]
    if scope.trend:
        return [f"How has {team}'s attacking record changed over its most recent five matches compared with the previous five?"]
    return [
        f"Has {team}'s defence improved over its most recent five matches compared with the previous five?",
        f"How has {team} scored over its last {scope.games} matches?",
    ]


def general_comparison_lead(question: str, scope, evidence: list[dict]) -> str | None:
    """Answer open compare-form questions across points, scoring and defending.

    Specific goal/defensive/venue/opponent/H2H questions retain their existing
    specialist answer. Every stated number comes from the two verified rows.
    """
    import re
    if (len(scope.teams) != 2 or scope.games is None or scope.trend
            or scope.h2h or scope.opposition or scope.venues
            or scope.investigate_why
            or not re.search(r"\b(?:compare|comparison)\b", question, re.I)
            or re.search(
                r"\b(?:defen[sc](?:e|ive(?:ly)?)|defend|conced|attack|scor|"
                r"goals?|home|away|opponent|points?|ppg)\b", question, re.I)):
        return None
    rows = {e["arguments"]["team"]: e["result"]["data"][0]
            for e in evidence if e.get("tool") == "form_summary"
            and "result" in e}
    a, b = scope.teams
    if set(rows) != {a, b}:
        return None
    ra, rb = rows[a], rows[b]
    if int(ra["Played"]) != scope.games or int(rb["Played"]) != scope.games:
        return None
    pa, pb = int(ra["Points"]), int(rb["Points"])
    fa, fb = int(ra["GoalsFor"]), int(rb["GoalsFor"])
    ga, gb = int(ra["GoalsAgainst"]), int(rb["GoalsAgainst"])
    points = (f"{a} and {b} earned {pa} points each" if pa == pb else
              f"{a if pa > pb else b} earned more points "
              f"({a} {pa}, {b} {pb})")
    attack = (f"both scored {fa} goals" if fa == fb else
              f"{a if fa > fb else b} scored more goals "
              f"({fa} versus {fb})")
    defence = (f"both conceded {ga}" if ga == gb else
               f"{a if ga < gb else b} conceded fewer "
               f"({ga} versus {gb})")
    season_label = f" in {scope.season}" if scope.season else ""
    return (f"Over their last {scope.games} matches{season_label}, {points}; "
            f"{attack}; and {defence}. "
            "This compares observed results, not underlying causes.")


def verified_form_freshness(evidence: list[dict]) -> dict | None:
    """Attach exactly the source snapshot metadata behind the answer."""
    forms = [e["result"] for e in evidence
             if e.get("tool") == "form_summary" and "result" in e
             and e["result"].get("latest_completed_gameweek") is not None]
    if not forms:
        return None
    identifiers = {(r["latest_completed_gameweek"], r["result_snapshot_as_of_utc"],
                    r["latest_result_date"]) for r in forms}
    if len(identifiers) != 1:
        return None
    gw, as_of, last_date = identifiers.pop()
    if not all(isinstance(r.get("verified_completed_gameweeks"),list) and
               gw in r["verified_completed_gameweeks"] for r in forms):
        return None
    return {"latest_completed_gameweek": gw,
            "snapshot_as_of_utc": as_of,
            "latest_result_date": last_date,
            "season": "2026/27",
            "cross_season_matches": sum(int(r.get("previous_season_matches_used",0))
                                        for r in forms),
            "form_rows": len(forms),
            "source": "archived 2026/27 completed-result CSVs"}


class ProductConversation:
    """A single session with deterministic investigation and legacy fallback."""

    def __init__(self, legacy=None):
        self.legacy = legacy
        self.planner = _CompiledPlanner()
        self.investigator = Investigator(self.planner)

    def ask(self, question: str, thread_id: str = "product") -> dict:
        previous = self.investigator.context.get(thread_id)
        scope = parse_scope(question, previous)
        # Never hijack prediction/H07/performance enquiries.  They belong to
        # the original V2 experience, which remains unchanged.
        # An explicitly historical season or future/prediction question must
        # NOT be answered using the live recent-form window, even when a
        # previous turn had a last-N scope. Delegate to the existing V2 route.
        non_form_intent = bool(re.search(
            r"\b(?:predict(?:ion(?:s)?|ed|s|ing)?|forecast(?:s)?|odds|betting|"
            r"upcoming|next\s+(?:fixture|match|game)|"
            r"gameweek|gw\s*\d{1,2})\b",
            question, re.I))
        # A completed historical season has its own strictly reconciled,
        # read-only route. Distinguish explicit last-N questions from a full
        # season or a season-specific venue/H2H request; never quietly turn
        # last-N form into a complete season.
        historical = bool(scope.season and scope.season != "2026/27")
        explicit_window = bool(re.search(
            r"\b(?:last|past|previous|those|these|latest|most\s+recent)\s+"
            r"(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)\b",
            question, re.I))
        full_requested = bool(re.search(
            r"\b(?:full|whole|entire|complete)\s+season\b|"
            r"\bseason(?:al)?\s+(?:record|stats|statistics|comparison)\b",
            question, re.I))
        complete_season_route = bool(
            historical and not non_form_intent and not scope.opposition
            and not scope.trend and not explicit_window
            and (full_requested or scope.games is None
                 or scope.venues or scope.h2h))
        if complete_season_route:
            try:
                output = answer_full_season(replace(scope,games=None))
            except (ValueError, KeyError, TypeError, IndexError):
                return {
                    "answer": ("The complete historical season, venue or head-to-head "
                               "records could not be fully reconciled against the "
                               "Premier League database. No partial statistics or "
                               "unsupported conclusions will be shown."),
                    "evidence": [], "trace": ["historical_evidence_unavailable"],
                    "complete": False, "route": "verified_historical_unavailable",
                    "planner_requests": 0, "followups": [],
                }
            self.investigator.context[thread_id] = replace(scope,games=None)
            return output
        # Historical form aggregation is verified for a *named season and
        # last-N window*. Historic venue splits, two-window trends, H2H
        # season filters and opponent-strength features require separate
        # evidence contracts; delegate rather than present current form.
        unverified_historical_dimension = bool(
            scope.season and scope.season != "2026/27"
            and (scope.venues or scope.trend or scope.h2h or scope.opposition))
        eligible = (not non_form_intent and not unverified_historical_dimension
                    and bool(requirements(scope))
                    and (scope.games is not None or scope.h2h))
        if eligible:
            self.planner.configure(scope)
            result = self.investigator.ask(question, thread_id=thread_id)
            evidence = result.get("evidence", [])
            has_context = any(e.get("tool") == "compare_opponent_strength"
                              and "result" in e for e in evidence)
            render_scope = replace(scope, opposition=True) if has_context else scope
            issues = (audit_answer(result["answer"], render_scope, evidence)
                      if result["complete"] else [])
            if issues:
                # Never display an apparently complete but ungrounded response.
                return {
                    "answer": ("The match data was retrieved but the generated "
                               "comparison failed verification. No conclusion "
                               "will be presented."),
                    "evidence": evidence,
                    "trace": result["trace"] + ["answer_audit_failed"],
                    "complete": False,
                    "route": "verified_data_rejected",
                    "planner_requests": 0,
                }
            if result["complete"]:
                general = general_comparison_lead(question, scope, evidence)
                if general:
                    marker = "### Verified football evidence"
                    if result["answer"].startswith("### Answer\n") and marker in result["answer"]:
                        result["answer"] = ("### Answer\n" + general + "\n\n" + marker
                                            + result["answer"].split(marker, 1)[1])
            if result["complete"] and scope.season and scope.season != "2026/27":
                # The final view must identify the requested historical season
                # conspicuously, not only in the tool citation at the bottom.
                # The underlying numerical answer has already been audited.
                title = "### Answer\n"
                if result["answer"].startswith(title):
                    result["answer"] = result["answer"].replace(
                        title, title + f"**Historical season: {scope.season}.**\n\n", 1)
            freshness = (verified_form_freshness(evidence)
                         if result["complete"] and (scope.season is None or scope.season=="2026/27")
                         else None)
            if freshness:
                # Verified metadata, not a guessed 'live now' claim. Place
                # above the numeric answer, outside Streamlit's source expander.
                intro = ("**Latest archived completed gameweek: GW"
                         f"{freshness['latest_completed_gameweek']} (2026/27).** "
                         f"Last match date: {freshness['latest_result_date']}. "
                         f"Snapshot captured: {freshness['snapshot_as_of_utc']}. "
                         "This is repository data, **not a live feed**.")
                if freshness["cross_season_matches"]:
                    intro += (" The requested form windows include "
                              f"{freshness['cross_season_matches']} matches from 2025/26 "
                              "across the teams shown.")
                marker = "### Verified football evidence"
                if marker in result["answer"]:
                    # Keep the established audited numeric lead intact.
                    # Show freshness just before evidence is collapsed by the
                    # Streamlit UI, even for single-team answers with no lead.
                    result["answer"] = result["answer"].replace(
                        marker, intro + "\n\n" + marker, 1)
                else:
                    result["answer"] += "\n\n" + intro
            followups = suggested_followups(scope) if result["complete"] else []
            if scope.season and scope.season != "2026/27":
                followups = [q.rstrip(".") + f" in {scope.season}."
                             for q in followups]
            return {**result, "route": "deterministic_investigation",
                    "planner_requests": 0, "followups": followups,
                    "freshness": freshness}
        if self.legacy is None:
            return {
                "answer": ("That question isn't currently supported by the "
                           "verified form investigator. Ask about a named team "
                           "and a last-N match window, or enable the private "
                           "Groq preview for other supported V2 questions."),
                "evidence": [], "trace": ["unsupported_without_groq"],
                "complete": False, "route": "unsupported",
                "planner_requests": 0,
            }
        result = self.legacy.ask(question, thread_id=thread_id)
        return {**result, "route": "legacy_v2",
                "planner_requests": None}
