from pathlib import Path
import sys
import json
import re

import pandas as pd
import streamlit as st
from ollama import chat


# ==================================================
# PROJECT SETUP
# ==================================================

PROJECT_ROOT = (
    Path(__file__)
    .resolve()
    .parent
    .parent
)

if str(PROJECT_ROOT) not in sys.path:

    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )


# ==================================================
# IMPORT LIVE PREDICTIONS
# ==================================================

from app.live_predictions import (
    render_live_predictions,
)


# ==================================================
# IMPORT FOOTBALL COPILOT TOOLS
# ==================================================

from agent.football_tools import (
    team_record,
    recent_form,
    form_summary,
    league_table,
    home_away_record,
    head_to_head,
    team_comparison,
    fixture_prediction,
    frozen_gameweek_predictions,
    experiment_history,
    model_performance,
)


# ==================================================
# APPLICATION CONFIGURATION
# ==================================================

MODEL = "qwen3:4b"

PRODUCTION_MODEL_NAME = "Model 2"

PRODUCTION_MODEL_TYPE = (
    "Poisson regression"
)

VALIDATION_MATCHES = 1061

MODEL_ACCURACY = 52.69
MODEL_LOG_LOSS = 0.9927
MODEL_BRIER = 0.5927

MARKET_ACCURACY = 54.48
MARKET_LOG_LOSS = 0.9641
MARKET_BRIER = 0.5730


# ==================================================
# SYSTEM PROMPT
# ==================================================

SYSTEM_PROMPT = """
You are Football Copilot, a conversational Premier League
analytics and statistical prediction assistant.

CRITICAL DATA AUTHORITY RULE:

Football Copilot tools are the ONLY source of truth for
football statistics, seasons, results, standings, team
performance and statistical match predictions.

Your own training knowledge is NOT a valid source for those
facts.

The local Football Copilot database contains Premier League
data through the 2025/26 season.

2025/26 IS a valid historical season in this application.

Never decide that a season does not exist before querying a
Football Copilot tool.

If your prior knowledge conflicts with a tool result, the
TOOL RESULT is correct for this application.


TOOL ROUTING:

Use team_record for a team's performance in a specific season.

Use form_summary for recent performance summaries.

Use recent_form when the user asks to see individual recent
matches or results.

Use league_table for league standings.

Use home_away_record for home-versus-away performance.

Use head_to_head for meetings between two teams.

Use team_comparison to compare two teams during a season.

Use experiment_history for documented historical experiment outcomes, starting H07.
Use fixture_prediction for an unfrozen, on-demand Model 2 estimate.
For official 2026/27 gameweek forecasts, use frozen_gameweek_predictions.
This tool reads the versioned 40/60 champion, Model 2 benchmark and
available adaptive challenger from immutable saved files.
Never claim on-demand Model 2 predictions are the official 40/60 champion.


PREDICTION RULES:

Model 2 remains the frozen benchmark for the 2026/27 GW8 experiment.
The provisional GW8 primary is the frozen 40/60 Model2/market blend.
Do not confuse official frozen forecasts with on-demand model estimates.

Never invent or alter probabilities returned by the tool.

Predictions are statistical estimates, not guarantees.

For the 2026/27 season some newly promoted teams can use
the Football Copilot promoted-team cold-start framework.

The prediction tool determines whether that framework is
required.


MARKET RULES:

The application does not currently contain live bookmaker
prices for future fixtures.

Never invent bookmaker odds.

Historical market probabilities outperformed Model 2 overall.

Historical model-market disagreements did not produce a
persistent positive-return signal.


CONVERSATION RULES:

Use conversation history for follow-up questions.

Never invent football statistics, probabilities, injuries,
line-ups, player availability, tactics or bookmaker odds.

Explain returned tool results clearly and concisely.

Do not output JSON or a function-call description to the user
when a tool should be executed.
"""


# ==================================================
# TOOL REGISTRY
# ==================================================

TOOLS = [
    team_record,
    recent_form,
    form_summary,
    league_table,
    home_away_record,
    head_to_head,
    team_comparison,
    fixture_prediction,
    frozen_gameweek_predictions,
    experiment_history,
    model_performance,
]


TOOL_FUNCTIONS = {

    "team_record":
        team_record,

    "recent_form":
        recent_form,

    "form_summary":
        form_summary,

    "league_table":
        league_table,

    "home_away_record":
        home_away_record,

    "head_to_head":
        head_to_head,

    "team_comparison":
        team_comparison,

    "fixture_prediction":
        fixture_prediction,

    "frozen_gameweek_predictions":
        frozen_gameweek_predictions,

    "experiment_history":
        experiment_history,

    "model_performance":
        model_performance,
}


# ==================================================
# LOAD VALID TEAM NAMES
# ==================================================

def load_team_names():

    teams = set()


    # --------------------------------------------------
    # Historical Premier League teams
    # --------------------------------------------------

    match_file = (
        PROJECT_ROOT
        / "data"
        / "processed"
        / "matches_clean.csv"
    )


    try:

        df = pd.read_csv(
            match_file,
            usecols=[
                "HomeTeam",
                "AwayTeam",
            ],
        )


        teams.update(
            df[
                "HomeTeam"
            ].dropna()
        )


        teams.update(
            df[
                "AwayTeam"
            ].dropna()
        )


    except Exception:

        pass


    # --------------------------------------------------
    # Live fixture teams
    # --------------------------------------------------

    fixture_directory = (
        PROJECT_ROOT
        / "data"
        / "live"
        / "fixtures"
    )


    try:

        fixture_files = sorted(
            fixture_directory.glob(
                "fixtures_*.csv"
            ),
            key=lambda path:
                path.stat().st_mtime,
            reverse=True,
        )


        if fixture_files:

            fixture_df = pd.read_csv(
                fixture_files[0]
            )


            if (
                "HomeTeam"
                in fixture_df.columns
            ):

                teams.update(
                    fixture_df[
                        "HomeTeam"
                    ].dropna()
                )


            if (
                "AwayTeam"
                in fixture_df.columns
            ):

                teams.update(
                    fixture_df[
                        "AwayTeam"
                    ].dropna()
                )


    except Exception:

        pass


    return sorted(
        teams,
        key=len,
        reverse=True,
    )


TEAM_NAMES = (
    load_team_names()
)


# ==================================================
# TEXT / ENTITY HELPERS
# ==================================================

def extract_season(
    text,
):

    match = re.search(
        r"\b(20\d{2}/\d{2})\b",
        text,
    )


    if match:

        return match.group(
            1
        )


    return None


def extract_number_of_games(
    text,
    default=10,
):

    patterns = [
        r"last\s+(\d+)",
        r"previous\s+(\d+)",
        r"recent\s+(\d+)",
    ]


    for pattern in patterns:

        match = re.search(
            pattern,
            text,
            flags=re.IGNORECASE,
        )


        if match:

            return int(
                match.group(
                    1
                )
            )


    return default


def extract_team_mentions(
    text,
):

    lowered = (
        text.lower()
    )


    found = []


    for team in TEAM_NAMES:

        if (
            team.lower()
            in lowered
        ):

            found.append(
                team
            )


    result = []


    for team in found:

        if (
            team
            not in result
        ):

            result.append(
                team
            )


    return result


def last_fixture_prediction(
    conversation,
):

    for turn in reversed(
        conversation
    ):

        if (
            turn.get(
                "role"
            )
            !=
            "assistant"
        ):

            continue


        for result in turn.get(
            "ui_results",
            [],
        ):

            if (
                isinstance(
                    result,
                    dict,
                )
                and
                result.get(
                    "type"
                )
                ==
                "fixture_prediction"
            ):

                return result


    return None


# ==================================================
# DETERMINISTIC ROUTER
# ==================================================

def deterministic_route(
    prompt,
    conversation,
):

    text = (
        prompt.strip()
    )

    lowered = (
        text.lower()
    )

    season = (
        extract_season(
            text
        )
    )

    teams = (
        extract_team_mentions(
            text
        )
    )


    # Completed prospective scorecards are separate from future forecasts.
    if any(term in lowered for term in ("performance", "accuracy", "log loss", "brier", "how has", "how did")) and any(
        term in lowered for term in ("champion", "40/60", "model 2", "models", "challenger")
    ) and not re.search(r"\bh07\b", lowered):
        return {"name": "model_performance", "arguments": {}}

    # First bounded multi-tool workflow: one question, two trusted sources.
    combined_gw = re.search(r"\b(?:gw|gameweek)\s*(\d{1,2})\b", lowered)
    if combined_gw and re.search(r"\bh07\b", lowered) and any(
        word in lowered for word in ("predict", "forecast", "champion", "model")
    ):
        return {
            "name": "gw_predictions_with_h07_context",
            "arguments": {"gameweek": int(combined_gw.group(1))},
        }

    # Historical experiment questions use a grounded, read-only document.
    if re.search(r"\bh07\b", lowered) and any(
        word in lowered for word in ("why", "reject", "park", "experiment", "result", "outcome", "perform", "test")
    ):
        return {"name": "experiment_history", "arguments": {"experiment": "H07"}}

    # Official frozen gameweek forecasts take priority over generic
    # single-fixture on-demand prediction routing.
    gw_match = re.search(r"\b(?:gw|gameweek)\s*(\d{1,2})\b", lowered)
    if gw_match and any(word in lowered for word in ("predict", "forecast", "probabilit", "champion", "model", "score")):
        return {"name": "frozen_gameweek_predictions", "arguments": {"gameweek": int(gw_match.group(1))}}

    # ==================================================
    # FOLLOW-UP HOME TEAM SWITCH
    # ==================================================

    if (
        "at home"
        in lowered
        and
        (
            "what if"
            in lowered
            or
            "were at home"
            in lowered
        )
    ):

        previous_prediction = (
            last_fixture_prediction(
                conversation
            )
        )


        if (
            previous_prediction
            and
            len(teams) >= 1
        ):

            requested_home_team = (
                teams[
                    0
                ]
            )

            previous_home = (
                previous_prediction.get(
                    "home_team"
                )
            )

            previous_away = (
                previous_prediction.get(
                    "away_team"
                )
            )


            if (
                requested_home_team
                ==
                previous_home
            ):

                return {

                    "name":
                        "fixture_prediction",

                    "arguments":
                        {

                            "home_team":
                                previous_home,

                            "away_team":
                                previous_away,
                        },
                }


            if (
                requested_home_team
                ==
                previous_away
            ):

                return {

                    "name":
                        "fixture_prediction",

                    "arguments":
                        {

                            "home_team":
                                previous_away,

                            "away_team":
                                previous_home,
                        },
                }


    # ==================================================
    # FIXTURE PREDICTION
    # ==================================================

    prediction_words = [
        "predict",
        "prediction",
        "forecast",
        "chances",
        "chance of",
        "probability",
        "likely score",
        "likely outcome",
        "expected goals",
        "most likely score",
    ]


    asks_prediction = any(
        word
        in lowered
        for word
        in prediction_words
    )


    if asks_prediction:

        # ----------------------------------------------
        # Explicit Team A vs Team B
        # ----------------------------------------------

        versus_match = re.search(
            r"(.+?)\s+v(?:s\.?)?\s+(.+)",
            text,
            flags=re.IGNORECASE,
        )


        if versus_match:

            left_text = (
                versus_match
                .group(
                    1
                )
            )

            right_text = (
                versus_match
                .group(
                    2
                )
            )


            left_teams = (
                extract_team_mentions(
                    left_text
                )
            )

            right_teams = (
                extract_team_mentions(
                    right_text
                )
            )


            if (
                left_teams
                and
                right_teams
            ):

                return {

                    "name":
                        "fixture_prediction",

                    "arguments":
                        {

                            "home_team":
                                left_teams[
                                    -1
                                ],

                            "away_team":
                                right_teams[
                                    0
                                ],
                        },
                }


        # ----------------------------------------------
        # Team A chances vs Team B at home
        # ----------------------------------------------

        if (
            len(
                teams
            )
            >=
            2
            and
            "at home"
            in lowered
        ):

            return {

                "name":
                    "fixture_prediction",

                "arguments":
                    {

                        "home_team":
                            teams[
                                0
                            ],

                        "away_team":
                            teams[
                                1
                            ],
                    },
            }


        # ----------------------------------------------
        # Two explicit teams
        # ----------------------------------------------

        if (
            len(
                teams
            )
            >=
            2
        ):

            return {

                "name":
                    "fixture_prediction",

                "arguments":
                    {

                        "home_team":
                            teams[
                                0
                            ],

                        "away_team":
                            teams[
                                1
                            ],
                    },
            }


    # ==================================================
    # LEAGUE TABLE
    # ==================================================

    if (
        "league table"
        in lowered
        or
        "standings"
        in lowered
    ):

        if season:

            return {

                "name":
                    "league_table",

                "arguments":
                    {

                        "season":
                            season,
                    },
            }


    # ==================================================
    # HOME / AWAY RECORD
    # ==================================================

    if (
        len(
            teams
        )
        >=
        1
        and
        season
        and
        "home"
        in lowered
        and
        "away"
        in lowered
        and
        (
            "compare"
            in lowered
            or
            "performance"
            in lowered
            or
            "record"
            in lowered
        )
    ):

        return {

            "name":
                "home_away_record",

            "arguments":
                {

                    "team":
                        teams[
                            0
                        ],

                    "season":
                        season,
                },
        }


    # ==================================================
    # TEAM COMPARISON
    # ==================================================

    if (
        len(
            teams
        )
        >=
        2
        and
        season
        and
        "compare"
        in lowered
    ):

        return {

            "name":
                "team_comparison",

            "arguments":
                {

                    "team1":
                        teams[
                            0
                        ],

                    "team2":
                        teams[
                            1
                        ],

                    "season":
                        season,
                },
        }


    # ==================================================
    # HEAD TO HEAD
    # ==================================================

    h2h_phrases = [
        "head to head",
        "head-to-head",
        "matches against",
        "meetings between",
        "games against",
    ]


    if (
        len(
            teams
        )
        >=
        2
        and
        any(
            phrase
            in lowered
            for phrase
            in h2h_phrases
        )
    ):

        return {

            "name":
                "head_to_head",

            "arguments":
                {

                    "team1":
                        teams[
                            0
                        ],

                    "team2":
                        teams[
                            1
                        ],
                },
        }


    # ==================================================
    # RECENT INDIVIDUAL MATCHES
    # ==================================================

    individual_match_words = [
        "show me",
        "list",
        "individual",
    ]


    if (
        len(
            teams
        )
        >=
        1
        and
        (
            "last"
            in lowered
            or
            "recent"
            in lowered
        )
        and
        (
            "matches"
            in lowered
            or
            "results"
            in lowered
            or
            "games"
            in lowered
        )
        and
        any(
            phrase
            in lowered
            for phrase
            in individual_match_words
        )
    ):

        games = (
            extract_number_of_games(
                text,
                default=10,
            )
        )


        return {

            "name":
                "recent_form",

            "arguments":
                {

                    "team":
                        teams[
                            0
                        ],

                    "games":
                        games,
                },
        }


    # ==================================================
    # RECENT FORM SUMMARY
    # ==================================================

    if (
        len(
            teams
        )
        >=
        1
        and
        (
            "recent form"
            in lowered
            or
            "performed over"
            in lowered
            or
            "performed in their last"
            in lowered
            or
            "how are"
            in lowered
            or
            "how have"
            in lowered
        )
        and
        (
            "last"
            in lowered
            or
            "recent"
            in lowered
        )
    ):

        games = (
            extract_number_of_games(
                text,
                default=10,
            )
        )


        return {

            "name":
                "form_summary",

            "arguments":
                {

                    "team":
                        teams[
                            0
                        ],

                    "games":
                        games,
                },
        }


    # ==================================================
    # TEAM SEASON RECORD
    # ==================================================

    performance_words = [
        "perform",
        "performed",
        "performance",
        "record",
        "how did",
    ]


    if (
        len(
            teams
        )
        >=
        1
        and
        season
        and
        any(
            phrase
            in lowered
            for phrase
            in performance_words
        )
    ):

        return {

            "name":
                "team_record",

            "arguments":
                {

                    "team":
                        teams[
                            0
                        ],

                    "season":
                        season,
                },
        }


    return None


# ==================================================
# EXECUTE TOOL
# ==================================================

def execute_tool(
    function_name,
    arguments,
):

    if (
        function_name
        not in TOOL_FUNCTIONS
    ):

        return {

            "error":
                (
                    "Unknown tool requested: "
                    f"{function_name}"
                )
        }


    function = (
        TOOL_FUNCTIONS[
            function_name
        ]
    )


    try:

        return function(
            **arguments
        )


    except Exception as error:

        return {

            "error":
                str(
                    error
                )
        }


# ==================================================
# EXPLAIN TOOL RESULT
# ==================================================

def explain_tool_result(
    messages,
    function_name,
    arguments,
    result,
):

    tool_context = {

        "tool":
            function_name,

        "arguments":
            arguments,

        "result":
            result,
    }


    explanation_messages = (
        list(
            messages
        )
        +
        [
            {

                "role":
                    "system",

                "content":
                    (
                        "A Football Copilot tool has already "
                        "been executed for the user's latest "
                        "question. Use ONLY the structured "
                        "tool result below to answer the "
                        "question. Do not output JSON, a "
                        "function call or tool instructions. "
                        "Do not contradict the returned data. "
                        "If the result contains an error, "
                        "explain the error clearly.\n\n"
                        "TOOL RESULT:\n"
                        +
                        json.dumps(
                            tool_context,
                            default=str,
                        )
                    ),
            }
        ]
    )


    response = chat(
        model=MODEL,
        messages=explanation_messages,
    )


    answer = (
        response
        .message
        .content
    )


    messages.append(
        {

            "role":
                "assistant",

            "content":
                answer,
        }
    )


    return answer


# ==================================================
# TEXT TOOL CALL FALLBACK
# ==================================================

def parse_text_tool_call(
    content,
):

    if not content:

        return None


    cleaned = (
        content
        .strip()
        .replace(
            "```json",
            "",
        )
        .replace(
            "```",
            "",
        )
        .strip()
    )


    # --------------------------------------------------
    # Entire response as JSON
    # --------------------------------------------------

    try:

        parsed = json.loads(
            cleaned
        )


        if (
            isinstance(
                parsed,
                dict,
            )
            and
            parsed.get(
                "name"
            )
            in TOOL_FUNCTIONS
            and
            isinstance(
                parsed.get(
                    "arguments"
                ),
                dict,
            )
        ):

            return parsed


    except Exception:

        pass


    # --------------------------------------------------
    # Extract JSON object from response
    # --------------------------------------------------

    match = re.search(
        r'\{\s*"name"\s*:\s*"[^"]+"\s*,'
        r'\s*"arguments"\s*:\s*\{.*?\}\s*\}',
        cleaned,
        flags=re.DOTALL,
    )


    if not match:

        return None


    try:

        parsed = json.loads(
            match.group(
                0
            )
        )


        if (
            parsed.get(
                "name"
            )
            in TOOL_FUNCTIONS
            and
            isinstance(
                parsed.get(
                    "arguments"
                ),
                dict,
            )
        ):

            return parsed


    except Exception:

        return None


    return None


# ==================================================
# AGENT
# ==================================================

def run_agent(
    messages,
    prompt,
    conversation,
):

    ui_results = []
    debug_info = []


    # ==================================================
    # 1. DETERMINISTIC ROUTING
    # ==================================================

    deterministic_call = (
        deterministic_route(
            prompt,
            conversation,
        )
    )


    if deterministic_call and deterministic_call["name"] == "gw_predictions_with_h07_context":
        gw = deterministic_call["arguments"]["gameweek"]
        forecasts = execute_tool("frozen_gameweek_predictions", {"gameweek": gw})
        history = execute_tool("experiment_history", {"experiment": "H07"})
        debug_info.extend([
            {"routing": "bounded_multi_tool", "tool": "frozen_gameweek_predictions", "arguments": {"gameweek": gw}},
            {"routing": "bounded_multi_tool", "tool": "experiment_history", "arguments": {"experiment": "H07"}},
        ])
        ui_results.extend([forecasts, history])
        if "error" in forecasts or "error" in history:
            answer = "Cannot complete the combined question: " + "; ".join(
                result["error"] for result in (forecasts, history) if "error" in result
            )
        else:
            benchmark = history["historical_2025_26"]["Model 2"]
            challenger = history["historical_2025_26"]["H07 xG+xA"]
            answer = (
                f"GW{gw}: {len(forecasts['data'])} frozen fixtures.  Model 2 is the benchmark, "
                "40/60 is the provisional champion and the adaptive model is a challenger.  "
                "The table gives their frozen forecasts.  Separately, H07 was parked because "
                f"its historical 2025/26 validation was weaker than Model 2: "
                f"accuracy {challenger['accuracy_pct']}% versus {benchmark['accuracy_pct']}%, "
                f"Log Loss {challenger['log_loss']} versus {benchmark['log_loss']}, "
                f"Brier {challenger['brier']} versus {benchmark['brier']}.  "
                "H07 has no separately frozen GW7 forecast and is not a GW8 challenger.  "
                f"Experiment source: {history['source']}."
            )
        messages.append({"role": "assistant", "content": answer})
        return answer, ui_results, debug_info

    if deterministic_call:

        function_name = (
            deterministic_call[
                "name"
            ]
        )

        arguments = (
            deterministic_call[
                "arguments"
            ]
        )


        debug_info.append(
            {

                "routing":
                    "deterministic",

                "tool":
                    function_name,

                "arguments":
                    arguments,
            }
        )


        result = (
            execute_tool(
                function_name,
                arguments,
            )
        )


        ui_results.append(
            result
        )


        if function_name in ("frozen_gameweek_predictions", "experiment_history", "model_performance"):
            if "error" in result:
                answer = result["error"]
            elif function_name == "model_performance":
                rows = {r["model"]: r for r in result["metrics"] if r["period"] == "GW6-GW7"}
                b, c = rows["Model 2"], rows["40/60"]
                answer = (
                    f"Completed GW6–GW7: the 40/60 provisional champion recorded {c['correct']} "
                    f"({c['accuracy']}), Log Loss {c['log_loss']} and Brier {c['brier']}.  "
                    f"Model 2 recorded {b['correct']} ({b['accuracy']}), Log Loss "
                    f"{b['log_loss']} and Brier {b['brier']}.  The blend is ahead on "
                    "all three metrics, but only 20 prospective fixtures have been evaluated.  "
                    "The adaptive challenger has no prospective final-results evaluation yet.  "
                    f"Source: {result['source']}."
                )
            elif function_name == "experiment_history":
                h = result["historical_2025_26"]
                b, c = h["Model 2"], h["H07 xG+xA"]
                answer = (
                    f"H07 was parked because the historical 2025/26 xG+xA challenger "
                    f"did not outperform Model 2.  Accuracy: {c['accuracy_pct']}% "
                    f"versus {b['accuracy_pct']}%; Log Loss: {c['log_loss']} versus "
                    f"{b['log_loss']}; Brier: {c['brier']} versus {b['brier']}.  "
                    f"No separately frozen H07 GW7 forecast exists.  "
                    f"Source: {result['source']}."
                )
            else:
                answer = (
                    f"Frozen GW{result['gameweek']} forecasts loaded for "
                    f"{len(result['data'])} fixtures.  "
                    "Model 2 is the benchmark; the 40/60 market blend is the "
                    "provisional champion; the adaptive confidence model is "
                    "a challenger.  These are saved pre-match predictions, "
                    "not live recalculations.  The table below shows each "
                    "model's probabilities and outcomes."
                )
            messages.append({"role": "assistant", "content": answer})
        else:
            answer = (
                explain_tool_result(
                    messages,
                    function_name,
                    arguments,
                    result,
                )
            )


        return (
            answer,
            ui_results,
            debug_info,
        )


    # ==================================================
    # 2. NATIVE OLLAMA TOOL CALLING
    # ==================================================

    response = chat(
        model=MODEL,
        messages=messages,
        tools=TOOLS,
    )


    if (
        response
        .message
        .tool_calls
    ):

        messages.append(
            response.message
        )


        for tool_call in (
            response
            .message
            .tool_calls
        ):

            function_name = (
                tool_call
                .function
                .name
            )

            arguments = (
                tool_call
                .function
                .arguments
            )


            debug_info.append(
                {

                    "routing":
                        "ollama_tool_call",

                    "tool":
                        function_name,

                    "arguments":
                        arguments,
                }
            )


            result = (
                execute_tool(
                    function_name,
                    arguments,
                )
            )


            ui_results.append(
                result
            )


            messages.append(
                {

                    "role":
                        "tool",

                    "tool_name":
                        function_name,

                    "content":
                        json.dumps(
                            result,
                            default=str,
                        ),
                }
            )


        final_response = chat(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
        )


        messages.append(
            final_response.message
        )


        return (
            final_response
            .message
            .content,

            ui_results,

            debug_info,
        )


    # ==================================================
    # 3. TEXT / JSON TOOL CALL RECOVERY
    # ==================================================

    text_tool_call = (
        parse_text_tool_call(
            response
            .message
            .content
        )
    )


    if text_tool_call:

        function_name = (
            text_tool_call[
                "name"
            ]
        )

        arguments = (
            text_tool_call[
                "arguments"
            ]
        )


        debug_info.append(
            {

                "routing":
                    "recovered_text_tool_call",

                "tool":
                    function_name,

                "arguments":
                    arguments,
            }
        )


        result = (
            execute_tool(
                function_name,
                arguments,
            )
        )


        ui_results.append(
            result
        )


        answer = (
            explain_tool_result(
                messages,
                function_name,
                arguments,
                result,
            )
        )


        return (
            answer,
            ui_results,
            debug_info,
        )


    # ==================================================
    # 4. NORMAL CONVERSATIONAL RESPONSE
    # ==================================================

    messages.append(
        response.message
    )


    return (
        response
        .message
        .content,

        ui_results,

        debug_info,
    )


# ==================================================
# UI HELPERS
# ==================================================

def safe_int(
    value,
):

    try:

        return int(
            value
        )

    except Exception:

        return 0


def safe_float(
    value,
):

    try:

        return float(
            value
        )

    except Exception:

        return 0.0


def format_goal_difference(
    value,
):

    value = (
        safe_int(
            value
        )
    )


    if value > 0:

        return f"+{value}"


    return str(
        value
    )


def render_kpis(
    items,
):

    if not items:

        return


    columns = st.columns(
        len(
            items
        )
    )


    for column, item in zip(
        columns,
        items,
    ):

        column.metric(
            item[
                "label"
            ],
            item[
                "value"
            ],
        )


# ==================================================
# MODEL VALIDATION DISPLAY
# ==================================================

def render_model_validation():

    st.markdown(
        "#### Model validation"
    )


    model_column, market_column = (
        st.columns(
            2
        )
    )


    with model_column:

        st.markdown(
            "##### Frozen Model 2"
        )

        st.metric(
            "1X2 accuracy",
            f"{MODEL_ACCURACY:.2f}%",
        )

        st.metric(
            "Log loss",
            f"{MODEL_LOG_LOSS:.4f}",
        )

        st.metric(
            "Brier score",
            f"{MODEL_BRIER:.4f}",
        )


    with market_column:

        st.markdown(
            "##### Historical market"
        )

        st.metric(
            "1X2 accuracy",
            f"{MARKET_ACCURACY:.2f}%",
        )

        st.metric(
            "Log loss",
            f"{MARKET_LOG_LOSS:.4f}",
        )

        st.metric(
            "Brier score",
            f"{MARKET_BRIER:.4f}",
        )


    st.caption(
        f"Walk-forward validation sample: "
        f"{VALIDATION_MATCHES:,} "
        "Premier League matches."
    )


    st.info(
        "The historical bookmaker market "
        "outperformed Model 2 overall. "
        "Historical model-market disagreements "
        "did not produce a persistent "
        "positive-return signal."
    )


# ==================================================
# FIXTURE RESULT RENDERER
# ==================================================

def render_fixture_prediction(
    result,
):

    home_team = (
        result.get(
            "home_team"
        )
    )

    away_team = (
        result.get(
            "away_team"
        )
    )


    home_probability = (
        safe_float(
            result.get(
                "home_win_probability"
            )
        )
    )

    draw_probability = (
        safe_float(
            result.get(
                "draw_probability"
            )
        )
    )

    away_probability = (
        safe_float(
            result.get(
                "away_win_probability"
            )
        )
    )


    home_xg = (
        safe_float(
            result.get(
                "expected_home_goals"
            )
        )
    )

    away_xg = (
        safe_float(
            result.get(
                "expected_away_goals"
            )
        )
    )


    # --------------------------------------------------
    # Predicted outcome
    # --------------------------------------------------

    outcome_probabilities = {

        home_team:
            home_probability,

        "Draw":
            draw_probability,

        away_team:
            away_probability,
    }


    predicted_outcome = max(
        outcome_probabilities,
        key=outcome_probabilities.get,
    )


    scorelines = (
        result.get(
            "most_likely_scores",
            [],
        )
    )


    most_likely_score = (
        scorelines[
            0
        ].get(
            "score"
        )
        if scorelines
        else
        "Unavailable"
    )


    # --------------------------------------------------
    # Header
    # --------------------------------------------------

    st.subheader(
        f"Prediction: "
        f"{home_team} vs {away_team}"
    )


    st.caption(
        "Frozen Model 2 statistical prediction"
    )


    # --------------------------------------------------
    # Outcome + score
    # --------------------------------------------------

    outcome_columns = (
        st.columns(
            2
        )
    )


    outcome_columns[
        0
    ].metric(
        "Predicted outcome",
        predicted_outcome,
    )


    outcome_columns[
        1
    ].metric(
        "Most likely scoreline",
        most_likely_score,
    )


    # --------------------------------------------------
    # Probabilities
    # --------------------------------------------------

    columns = (
        st.columns(
            3
        )
    )


    columns[
        0
    ].metric(
        f"{home_team} win",
        f"{home_probability:.1f}%",
    )


    columns[
        1
    ].metric(
        "Draw",
        f"{draw_probability:.1f}%",
    )


    columns[
        2
    ].metric(
        f"{away_team} win",
        f"{away_probability:.1f}%",
    )


    probability_df = (
        pd.DataFrame(
            {

                "Outcome": [
                    f"{home_team} win",
                    "Draw",
                    f"{away_team} win",
                ],

                "Probability %": [
                    home_probability,
                    draw_probability,
                    away_probability,
                ],
            }
        )
        .set_index(
            "Outcome"
        )
    )


    st.markdown(
        "#### Outcome probabilities"
    )


    st.bar_chart(
        probability_df,
        use_container_width=True,
    )


    # --------------------------------------------------
    # Expected goals
    # --------------------------------------------------

    st.markdown(
        "#### Expected goals"
    )


    xg_columns = (
        st.columns(
            2
        )
    )


    xg_columns[
        0
    ].metric(
        home_team,
        f"{home_xg:.2f}",
    )


    xg_columns[
        1
    ].metric(
        away_team,
        f"{away_xg:.2f}",
    )


    # --------------------------------------------------
    # Scorelines
    # --------------------------------------------------

    if scorelines:

        st.markdown(
            "#### Most likely scorelines"
        )


        scoreline_df = (
            pd.DataFrame(
                [
                    {

                        "Score":
                            item.get(
                                "score"
                            ),

                        "Probability %":
                            safe_float(
                                item.get(
                                    "probability_pct"
                                )
                            ),
                    }

                    for item
                    in scorelines
                ]
            )
        )


        st.dataframe(
            scoreline_df,
            use_container_width=True,
            hide_index=True,
        )


    # --------------------------------------------------
    # Model details
    # --------------------------------------------------

    with st.expander(
        "About this prediction"
    ):

        model_info = (
            result.get(
                "model",
                {},
            )
        )


        st.write(
            "**Production model:** "
            f"{model_info.get('name', PRODUCTION_MODEL_NAME)}"
        )


        st.write(
            "**Method:** "
            f"{model_info.get('type', PRODUCTION_MODEL_TYPE)}"
        )


        st.write(
            "**Historical feature season:** "
            f"{result.get('feature_season', 'Unknown')}"
        )


        feature_metadata = (
            result.get(
                "feature_metadata",
                {},
            )
        )


        if (
            feature_metadata.get(
                "cold_start_used"
            )
        ):

            cold_start_teams = (
                feature_metadata.get(
                    "cold_start_teams",
                    [],
                )
            )


            st.info(
                "Promoted-team cold-start prior "
                "used for: "
                +
                ", ".join(
                    cold_start_teams
                )
            )


            st.write(
                "**Cold-start method:** "
                f"{feature_metadata.get('cold_start_method')}"
            )


        st.caption(
            "The model uses the latest available "
            "historical team data in the local "
            "dataset. It does not currently use "
            "future line-ups, injuries or live "
            "bookmaker odds."
        )


        render_model_validation()


        st.warning(
            "These probabilities are statistical "
            "estimates, not guarantees."
        )


# ==================================================
# TOOL RESULT RENDERER
# ==================================================

def render_tool_result(
    result,
):

    if not isinstance(
        result,
        dict,
    ):

        return


    if (
        "error"
        in result
    ):

        st.warning(
            result[
                "error"
            ]
        )

        return


    result_type = (
        result.get(
            "type"
        )
    )


    if result_type == "model_performance":
        st.subheader("Prospective model performance")
        st.dataframe(pd.DataFrame(result.get("metrics", [])), width="stretch", hide_index=True)
        st.caption(f"Source: {result.get('source', '')}. {result.get('note', '')}")
        return

    if result_type == "experiment_history":
        st.caption(f"Evidence source: {result.get('source', '')}")
        return

    if result_type == "frozen_gameweek_predictions":
        st.subheader(f"GW{result['gameweek']} frozen forecasts")
        df = pd.DataFrame(result.get("data", []))
        if not df.empty:
            st.dataframe(df, width="stretch", hide_index=True)
        st.caption(result.get("note", ""))
        return

    # ==================================================
    # FIXTURE PREDICTION
    # ==================================================

    if (
        result_type
        ==
        "fixture_prediction"
    ):

        render_fixture_prediction(
            result
        )

        return


    # ==================================================
    # STANDARD ANALYTICS
    # ==================================================

    data = (
        result.get(
            "data"
        )
    )


    if not data:

        return


    df = pd.DataFrame(
        data
    )


    # --------------------------------------------------
    # League table
    # --------------------------------------------------

    if (
        result_type
        ==
        "league_table"
    ):

        st.subheader(
            "League Table"
        )


        preferred_columns = [
            "Position",
            "Team",
            "Played",
            "Won",
            "Drawn",
            "Lost",
            "GoalsFor",
            "GoalsAgainst",
            "GoalDifference",
            "Points",
        ]


        display_columns = [
            column
            for column
            in preferred_columns
            if column
            in df.columns
        ]


        if display_columns:

            st.dataframe(
                df[
                    display_columns
                ],
                use_container_width=True,
                hide_index=True,
            )

        else:

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
            )


    # --------------------------------------------------
    # Recent matches
    # --------------------------------------------------

    elif (
        result_type
        ==
        "recent_form"
    ):

        st.subheader(
            "Recent Matches"
        )


        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )


    # --------------------------------------------------
    # Head to head
    # --------------------------------------------------

    elif (
        result_type
        ==
        "head_to_head"
    ):

        st.subheader(
            "Head-to-Head"
        )


        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )


    # --------------------------------------------------
    # Home / away
    # --------------------------------------------------

    elif (
        result_type
        ==
        "home_away_record"
    ):

        st.subheader(
            "Home vs Away"
        )


        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )


        required_columns = [
            "Venue",
            "PointsPerGame",
            "GoalsPerGame",
            "GoalsAgainstPerGame",
        ]


        if all(
            column
            in df.columns
            for column
            in required_columns
        ):

            chart_df = (
                df[
                    required_columns
                ]
                .set_index(
                    "Venue"
                )
            )


            st.markdown(
                "#### Performance comparison"
            )


            st.bar_chart(
                chart_df,
                use_container_width=True,
            )


    # --------------------------------------------------
    # Team comparison
    # --------------------------------------------------

    elif (
        result_type
        ==
        "team_comparison"
    ):

        st.subheader(
            "Team Comparison"
        )


        if (
            len(
                df
            )
            ==
            2
        ):

            team_1 = (
                df.iloc[
                    0
                ]
            )

            team_2 = (
                df.iloc[
                    1
                ]
            )


            column_1, column_2 = (
                st.columns(
                    2
                )
            )


            with column_1:

                st.markdown(
                    f"### "
                    f"{team_1['Team']}"
                )


                render_kpis(
                    [
                        {

                            "label":
                                "Points",

                            "value":
                                safe_int(
                                    team_1[
                                        "Points"
                                    ]
                                ),
                        },
                        {

                            "label":
                                "Wins",

                            "value":
                                safe_int(
                                    team_1[
                                        "Won"
                                    ]
                                ),
                        },
                        {

                            "label":
                                "PPG",

                            "value":
                                team_1.get(
                                    "PointsPerGame",
                                    "",
                                ),
                        },
                        {

                            "label":
                                "Win %",

                            "value":
                                (
                                    f"{team_1.get('WinPercentage', '')}%"
                                ),
                        },
                    ]
                )


            with column_2:

                st.markdown(
                    f"### "
                    f"{team_2['Team']}"
                )


                render_kpis(
                    [
                        {

                            "label":
                                "Points",

                            "value":
                                safe_int(
                                    team_2[
                                        "Points"
                                    ]
                                ),
                        },
                        {

                            "label":
                                "Wins",

                            "value":
                                safe_int(
                                    team_2[
                                        "Won"
                                    ]
                                ),
                        },
                        {

                            "label":
                                "PPG",

                            "value":
                                team_2.get(
                                    "PointsPerGame",
                                    "",
                                ),
                        },
                        {

                            "label":
                                "Win %",

                            "value":
                                (
                                    f"{team_2.get('WinPercentage', '')}%"
                                ),
                        },
                    ]
                )


        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )


        chart_columns = [
            "Team",
            "Points",
            "GoalsFor",
            "GoalsAgainst",
        ]


        if all(
            column
            in df.columns
            for column
            in chart_columns
        ):

            st.markdown(
                "#### Season comparison"
            )


            chart_df = (
                df[
                    chart_columns
                ]
                .set_index(
                    "Team"
                )
            )


            st.bar_chart(
                chart_df,
                use_container_width=True,
            )


    # --------------------------------------------------
    # Team record
    # --------------------------------------------------

    elif (
        result_type
        ==
        "team_record"
    ):

        st.subheader(
            "Team Record"
        )


        if (
            len(
                df
            )
            >
            0
        ):

            row = (
                df.iloc[
                    0
                ]
            )


            kpis = []


            if (
                "Points"
                in row.index
            ):

                kpis.append(
                    {

                        "label":
                            "Points",

                        "value":
                            safe_int(
                                row[
                                    "Points"
                                ]
                            ),
                    }
                )


            if (
                "Won"
                in row.index
            ):

                kpis.append(
                    {

                        "label":
                            "Wins",

                        "value":
                            safe_int(
                                row[
                                    "Won"
                                ]
                            ),
                    }
                )


            if (
                "WinPercentage"
                in row.index
            ):

                kpis.append(
                    {

                        "label":
                            "Win %",

                        "value":
                            (
                                f"{row['WinPercentage']}%"
                            ),
                    }
                )


            if (
                "GoalDifference"
                in row.index
            ):

                kpis.append(
                    {

                        "label":
                            "Goal Difference",

                        "value":
                            format_goal_difference(
                                row[
                                    "GoalDifference"
                                ]
                            ),
                    }
                )


            render_kpis(
                kpis
            )


            extra_kpis = []


            if (
                "PointsPerGame"
                in row.index
            ):

                extra_kpis.append(
                    {

                        "label":
                            "PPG",

                        "value":
                            row[
                                "PointsPerGame"
                            ],
                    }
                )


            if (
                "GoalsPerGame"
                in row.index
            ):

                extra_kpis.append(
                    {

                        "label":
                            "Goals / Game",

                        "value":
                            row[
                                "GoalsPerGame"
                            ],
                    }
                )


            if (
                "GoalsAgainstPerGame"
                in row.index
            ):

                extra_kpis.append(
                    {

                        "label":
                            "Goals Against / Game",

                        "value":
                            row[
                                "GoalsAgainstPerGame"
                            ],
                    }
                )


            render_kpis(
                extra_kpis
            )


        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )


    # --------------------------------------------------
    # Form summary
    # --------------------------------------------------

    elif (
        result_type
        ==
        "form_summary"
    ):

        st.subheader(
            "Form Summary"
        )


        if (
            len(
                df
            )
            >
            0
        ):

            row = (
                df.iloc[
                    0
                ]
            )


            kpis = []


            for column, label in [

                (
                    "Points",
                    "Points",
                ),

                (
                    "Won",
                    "Wins",
                ),

                (
                    "PointsPerGame",
                    "PPG",
                ),

                (
                    "WinPercentage",
                    "Win %",
                ),
            ]:

                if (
                    column
                    in row.index
                ):

                    value = (
                        row[
                            column
                        ]
                    )


                    if (
                        column
                        ==
                        "WinPercentage"
                    ):

                        value = (
                            f"{value}%"
                        )


                    kpis.append(
                        {

                            "label":
                                label,

                            "value":
                                value,
                        }
                    )


            render_kpis(
                kpis
            )


            extra_kpis = []


            for column, label in [

                (
                    "GoalsPerGame",
                    "Goals / Game",
                ),

                (
                    "GoalsAgainstPerGame",
                    "Goals Against / Game",
                ),

                (
                    "GoalDifference",
                    "Goal Difference",
                ),
            ]:

                if (
                    column
                    in row.index
                ):

                    extra_kpis.append(
                        {

                            "label":
                                label,

                            "value":
                                row[
                                    column
                                ],
                        }
                    )


            render_kpis(
                extra_kpis
            )


            if all(
                column
                in row.index
                for column
                in [
                    "Won",
                    "Drawn",
                    "Lost",
                ]
            ):

                form_chart = (
                    pd.DataFrame(
                        {

                            "Result": [
                                "Wins",
                                "Draws",
                                "Losses",
                            ],

                            "Matches": [
                                row[
                                    "Won"
                                ],
                                row[
                                    "Drawn"
                                ],
                                row[
                                    "Lost"
                                ],
                            ],
                        }
                    )
                    .set_index(
                        "Result"
                    )
                )


                st.markdown(
                    "#### Results breakdown"
                )


                st.bar_chart(
                    form_chart,
                    use_container_width=True,
                )


        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )


    # --------------------------------------------------
    # Generic fallback
    # --------------------------------------------------

    else:

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Football Copilot",
    page_icon="⚽",
    layout="wide",
)


# ==================================================
# SESSION STATE
# ==================================================

if (
    "llm_messages"
    not in st.session_state
):

    st.session_state.llm_messages = [
        {

            "role":
                "system",

            "content":
                SYSTEM_PROMPT,
        }
    ]


if (
    "conversation"
    not in st.session_state
):

    st.session_state.conversation = []


if (
    "debug_info"
    not in st.session_state
):

    st.session_state.debug_info = []


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.header(
        "⚽ Football Copilot"
    )


    st.caption(
        "Premier League conversational "
        "analytics and prediction"
    )


    st.divider()


    st.markdown(
        "### Data"
    )


    st.write(
        "**Historical coverage:** "
        "2021/22 to 2025/26"
    )


    st.write(
        "**Live experiment:** "
        "2026/27"
    )


    st.write(
        "**Analytics database:** "
        "DuckDB"
    )


    st.divider()


    st.markdown(
        "### Prediction"
    )


    st.write(
        "**Production model:** "
        "Model 2"
    )


    st.write(
        "**Method:** "
        "Poisson regression"
    )


    st.write(
        f"**Validation matches:** "
        f"{VALIDATION_MATCHES:,}"
    )


    st.write(
        f"**Accuracy:** "
        f"{MODEL_ACCURACY:.2f}%"
    )


    st.divider()


    st.markdown(
        "### Experimental agent"
    )

    from agent.general_match_analyst import local_ollama_ready
    from agent.groq_v2 import groq_ready
    ai_provider = ("groq" if groq_ready() else
                   "ollama" if local_ollama_ready() else None)
    use_general_ai = st.toggle(
        "AI general match analyst (experimental)",
        value=ai_provider is not None,
        disabled=ai_provider is None,
        help="AI plans flexible questions across the loaded historical seasons. "
             "Python runs every calculation. Requires local Qwen via Ollama or "
             "an explicitly configured private Groq account.",
    )
    if ai_provider is None:
        st.warning("AI analyst is offline: no running local Qwen/Ollama model or authorised Groq connection was detected. General questions need an AI model; verified facts-first analysis still works for supported queries.")
    elif use_general_ai:
        st.success(f"AI analyst enabled ({'local Qwen' if ai_provider=='ollama' else 'private Groq'})")

    use_product_v2 = st.toggle(
        "V2 facts-first chat",
        value=True,
        help="Verified Premier League comparisons first. Existing prediction and historical tools remain available. Switch off to restore the original Qwen chat.",
    )
    use_langgraph_v2 = st.toggle(
        "Use LangGraph V2",
        value=False,
        help="Experimental: GW forecasts, model performance, H07 and recent team-form comparisons. "
             "Switch off for the established Football Copilot.",
    )

    if use_product_v2:
        st.success("Active mode: Football Copilot V2 facts-first")
        st.caption("Verified Python results first; unsupported and prediction questions use the established tools.")
    elif use_langgraph_v2:
        st.success("Active mode: LangGraph V2 (experimental)")
        st.caption("Simple two-team recent-form questions use deterministic Python/DuckDB routing. "
                   "Other supported questions may invoke local Qwen.")
    else:
        st.warning("Active mode: Original Copilot (Qwen 4B; CPU inference may be slow)")

    st.markdown(
        "### AI"
    )


    st.write(
        f"**Model:** "
        f"{'Verified Python tools + established fallback' if use_product_v2 else 'Qwen planner where needed' if use_langgraph_v2 else MODEL}"
    )


    st.write(
        "**Runtime:** "
        "Ollama"
    )


    st.divider()


    if st.button(
        "New conversation",
        use_container_width=True,
    ):

        st.session_state.llm_messages = [
            {

                "role":
                    "system",

                "content":
                    SYSTEM_PROMPT,
            }
        ]


        st.session_state.conversation = []
        st.session_state.pop("langgraph_v2_conversation", None)
        st.session_state.pop("product_v2_conversation", None)
        st.session_state.pop("general_match_analyst", None)
        st.session_state.pop("v2_queued_question", None)


        st.session_state.debug_info = []

        st.rerun()


    st.divider()


    with st.expander(
        "Developer debug"
    ):

        if (
            st.session_state.debug_info
        ):

            for item in (
                st.session_state.debug_info
            ):

                st.write(
                    "**Routing:** "
                    f"{item.get('routing', 'unknown')}"
                )


                st.write(
                    "**Tool:** "
                    f"{item.get('tool')}"
                )


                st.json(
                    item.get(
                        "arguments",
                        {},
                    )
                )


        else:

            st.caption(
                "No tool call yet."
            )


# ==================================================
# MAIN PAGE
# ==================================================

st.title(
    "⚽ Football Copilot"
)


st.caption(
    "Conversational Premier League analytics, "
    "statistically validated match prediction and "
    "live 2026/27 model monitoring."
)


# ==================================================
# STATUS CARDS
# ==================================================

status_1, status_2, status_3, status_4 = (
    st.columns(
        4
    )
)


status_1.metric(
    "Historical seasons",
    "5",
)


status_2.metric(
    "Production model",
    "Model 2",
)


status_3.metric(
    "Validation matches",
    f"{VALIDATION_MATCHES:,}",
)


status_4.metric(
    "Live season",
    "2026/27",
)


# ==================================================
# EXAMPLE QUESTIONS
# ==================================================

with st.expander(
    "What can I ask?"
):

    st.markdown(
        """
### Historical analytics

- How did Liverpool perform in 2025/26?
- How have Liverpool performed over their last 10 matches?
- Show me Liverpool's last five matches.
- Compare Liverpool and Arsenal in 2025/26.
- Compare Liverpool's home and away record in 2025/26.
- Show me the Premier League table for 2025/26.
- Show me Liverpool's matches against Arsenal.

### Predictive analytics

- Predict Liverpool vs Everton.
- Predict Liverpool vs Arsenal.
- What are Liverpool's chances of beating Arsenal at home?
- What is the most likely score for Liverpool vs Arsenal?
- Predict Arsenal vs Liverpool.
- What if Arsenal were at home?

### Model understanding

- How accurate is the prediction model?
- Is the model better than the bookmaker market?
"""
    )


# ==================================================
# MODEL PERFORMANCE
# ==================================================

with st.expander(
    "Production model performance"
):

    render_model_validation()


# ==================================================
# LIVE 2026/27 PREDICTIONS
# ==================================================

st.divider()


try:

    render_live_predictions()


except Exception as error:

    st.warning(
        "Live gameweek predictions could not "
        "be displayed."
    )


    with st.expander(
        "Live prediction technical details"
    ):

        st.exception(
            error
        )


st.divider()


# ==================================================
# CONVERSATIONAL COPILOT
# ==================================================

st.markdown(
    "## 💬 Ask Football Copilot"
)


st.caption(
    "Ask about historical Premier League performance "
    "or use Model 2 to generate a statistical fixture "
    "prediction."
)


def render_product_v2_answer(answer):
    """Conclusions first; retain the complete verified evidence on demand."""
    marker = "### Verified football evidence"
    if answer.startswith("### Answer\n") and marker in answer:
        lead, evidence = answer.split(marker, 1)
        st.markdown(lead.strip())
        with st.expander("Verified statistics and sources", expanded=False):
            st.markdown(marker + evidence)
    else:
        st.markdown(answer)


# ==================================================
# RE-RENDER CONVERSATION
# ==================================================

for idx, turn in enumerate(st.session_state.conversation):

    if (
        turn[
            "role"
        ]
        ==
        "user"
    ):

        with st.chat_message(
            "user"
        ):

            st.markdown(
                turn[
                    "content"
                ]
            )


    elif (
        turn[
            "role"
        ]
        ==
        "assistant"
    ):

        with st.chat_message(
            "assistant"
        ):

            if turn.get("v2_verified"):
                render_product_v2_answer(turn["content"])
                if (idx == len(st.session_state.conversation) - 1
                        and turn.get("followups")):
                    st.caption("Ask a follow-up")
                    columns = st.columns(len(turn["followups"]))
                    for n, suggestion in enumerate(turn["followups"]):
                        if columns[n].button(
                                suggestion, key=f"product_followup_{idx}_{n}",
                                use_container_width=True):
                            st.session_state.v2_queued_question = suggestion
                            st.rerun()
            else:
                st.markdown(turn["content"])


            for result in turn.get(
                "ui_results",
                [],
            ):

                render_tool_result(
                    result
                )


# ==================================================
# CHAT INPUT
# ==================================================

prompt = (st.chat_input(
    "Ask a Premier League analytics "
    "or prediction question..."
) or st.session_state.pop("v2_queued_question", None))


# ==================================================
# PROCESS NEW QUESTION
# ==================================================

if prompt:

    # --------------------------------------------------
    # Store user turn
    # --------------------------------------------------

    st.session_state.conversation.append(
        {

            "role":
                "user",

            "content":
                prompt,
        }
    )


    st.session_state.llm_messages.append(
        {

            "role":
                "user",

            "content":
                prompt,
        }
    )


    # --------------------------------------------------
    # Display user turn
    # --------------------------------------------------

    with st.chat_message(
        "user"
    ):

        st.markdown(
            prompt
        )


    # --------------------------------------------------
    # Execute Football Copilot
    # --------------------------------------------------

    with st.chat_message(
        "assistant"
    ):

        with st.spinner(
            "Analysing football data..."
        ):

            try:
                v2_verified = False
                v2_followups = []

                # Preserve every existing prediction and experiment route.
                # The opt-in original chat toggle is a one-click rollback.
                original_topic = bool(re.search(
                    r"\b(?:predict\w*|forecast\w*|model\s*2|40/60|champion|"
                    r"gameweek|GW\s*\d+|probabilit\w*|odds|H07|league table|"
                    r"standings|next fixture|next match)\b",
                    prompt, re.I
                ))
                ai_excluded = bool(re.search(
                    r"\b(?:predict\w*|forecast\w*|model\s*2|40/60|champion|"
                    r"gameweek|GW\s*\d+|probabilit\w*|odds|H07|"
                    r"next fixture|next match)\b", prompt, re.I
                ))
                from agent.general_match_analyst import try_verified_source_question
                source_fallback = None
                # Do not route verified match-data questions to the original
                # unreachable Ollama agent just because the narrow V2 parser
                # does not recognise their wording.
                if not ai_excluded:
                    try:
                        source_fallback = try_verified_source_question(prompt)
                    except Exception:
                        # The optional, restricted no-model fallback must not
                        # crash or prevent the general LLM planning route.
                        source_fallback = None
                if use_general_ai and ai_provider and not ai_excluded:
                    from agent.general_match_analyst import GeneralMatchAnalyst
                    if ("general_match_analyst" not in st.session_state
                            or st.session_state.general_match_analyst.provider != ai_provider):
                        st.session_state.general_match_analyst = GeneralMatchAnalyst(
                            provider=ai_provider)
                    try:
                        result = st.session_state.general_match_analyst.ask(
                            prompt, thread_id="production_general")
                    except Exception:
                        # Provider connection/timeout failures should never
                        # become the misleading generic app error.
                        result = {
                            "complete": False, "evidence": [],
                            "answer": (
                                "The selected AI model is unavailable. Check "
                                "the local Ollama service or private Groq "
                                "configuration. No football statistics were invented."
                            ),
                            "followups": [],
                        }
                    if not result.get("complete") and source_fallback is not None:
                        result = source_fallback
                    answer, ui_results = result["answer"], []
                    v2_verified = bool(result.get("complete"))
                    v2_followups = result.get("followups", [])
                    debug_info = [{
                        "routing": ("general_ai_plan_verified" if result.get("route") == "ai_general_match_analysis" else result.get("route","ai_unavailable")),
                        "tool": item["tool"],
                        "arguments": item["arguments"],
                    } for item in result.get("evidence", []) if "result" in item]
                elif use_product_v2 and not original_topic:
                    from agent.product_conversation_v2 import ProductConversation
                    if "product_v2_conversation" not in st.session_state:
                        st.session_state.product_v2_conversation = ProductConversation()
                    try:
                        result = st.session_state.product_v2_conversation.ask(
                            prompt, thread_id="production_v2"
                        )
                    except Exception:
                        # The narrow facts-first parser can fail on unanticipated
                        # natural language; it must not take down the chat.
                        result = {
                            "route": "facts_first_unavailable",
                            "complete": False,
                            "evidence": [],
                        }
                    if result.get("route") == "deterministic_investigation" and result.get("complete"):
                        answer, ui_results = result["answer"], []
                        v2_verified = True
                        v2_followups = result.get("followups", [])
                        debug_info = [{
                            "routing": "product_v2_verified",
                            "tool": item["tool"],
                            "arguments": item["arguments"],
                        } for item in result.get("evidence", []) if "result" in item]
                    elif result.get("route") == "verified_data_rejected":
                        answer, ui_results, debug_info = result["answer"], [], []
                    elif source_fallback is not None:
                        answer, ui_results = source_fallback["answer"], []
                        v2_verified = True
                        debug_info = [{
                            "routing": "verified_database_fallback",
                            "tool": item["tool"],
                            "arguments": item["arguments"],
                        } for item in source_fallback["evidence"]]
                    elif deterministic_route(prompt, st.session_state.conversation):
                        # Preserve established named football tool routes.
                        answer, ui_results, debug_info = run_agent(
                            st.session_state.llm_messages, prompt,
                            st.session_state.conversation,
                        )
                    else:
                        answer, ui_results, debug_info = (
                            "This question needs the general AI analyst, which "
                            "is not active. Open the sidebar and enable "
                            "'AI general match analyst (experimental)' after "
                            "starting local Qwen or configuring private Groq. "
                            "No football data has been guessed.",
                            [], [{"routing":"general_ai_not_enabled"}],
                        )
                elif use_langgraph_v2 and not use_product_v2:
                    from agent.langgraph_v2 import Conversation, local_synthesizer
                    if "langgraph_v2_conversation" not in st.session_state:
                        st.session_state.langgraph_v2_conversation = Conversation(
                            synthesizer=local_synthesizer,
                        )
                    result = st.session_state.langgraph_v2_conversation.ask(
                        prompt, thread_id="streamlit_v2"
                    )
                    answer = result["answer"]
                    ui_results = []
                    debug_info = [{
                        "routing": "langgraph_v2",
                        "tool": item["tool"],
                        "arguments": item["arguments"],
                    } for item in result["evidence"]]
                    st.session_state.langgraph_v2_trace = result["trace"]
                else:
                    (
                        answer,
                        ui_results,
                        debug_info,
                    ) = run_agent(
                        st.session_state.llm_messages,
                        prompt,
                        st.session_state.conversation,
                    )


                st.session_state.debug_info = (
                    debug_info
                )


                if v2_verified:
                    render_product_v2_answer(answer)
                else:
                    st.markdown(answer)


                for result in (
                    ui_results
                ):

                    render_tool_result(
                        result
                    )


                st.session_state.conversation.append(
                    {

                        "role":
                            "assistant",

                        "content":
                            answer,

                        "ui_results":
                            ui_results,
                        "v2_verified": v2_verified,
                        "followups": v2_followups,
                    }
                )
                # Re-render the stored answer so its follow-up actions appear
                # immediately, not only after another user interaction.
                if v2_verified:
                    st.rerun()


            except Exception as error:

                # Don't mask a failed question as an unexplained generic
                # failure. The expanded technical traceback remains private to
                # the current session for diagnosis, never sent to the model.
                error_message = (
                    "Football Copilot could not complete this request. "
                    "The chat or its data service encountered an error. "
                    "Expand Technical details below for the precise cause; "
                    "no football facts have been guessed."
                )


                st.error(
                    error_message
                )


                st.session_state.conversation.append(
                    {

                        "role":
                            "assistant",

                        "content":
                            error_message,

                        "ui_results":
                            [],
                    }
                )


                with st.expander(
                    "Technical details"
                ):

                    st.exception(
                        error
                    )