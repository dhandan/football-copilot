"""GW14 current-season data freshness: full real app and tool-to-screen acceptance.

Uses the repository's real completed-match CSVs, not mocked answers and never
performs an external API request or changes frozen pre-match evidence.
"""
from pathlib import Path
import os
import unittest
from unittest.mock import patch

import pandas as pd
from streamlit.testing.v1 import AppTest

from agent.football_tools import form_summary
from agent.product_conversation_v2 import ProductConversation


ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/"data/live/results"
APP=ROOT/"app/streamlit_app.py"
PREVIEW=ROOT/"app/v2_groq_preview.py"


def independent_last_ten(team):
    """Recompute source totals from saved FPL results, not the V2 form helper."""
    all_games=[]
    used_ids=set()
    for path in sorted(RESULTS.glob("2026_27_gw??_results.csv")):
        source=pd.read_csv(path)
        if len(source)!=10 or not source.Status.eq("FINISHED").all():
            continue
        for row in source.itertuples(index=False):
            if int(row.FixtureId) in used_ids:
                raise AssertionError("A fixture was counted twice")
            used_ids.add(int(row.FixtureId))
            if team not in (row.HomeTeam,row.AwayTeam):
                continue
            gf,ga=(int(row.ActualHomeGoals),int(row.ActualAwayGoals))
            if row.AwayTeam==team:
                gf,ga=ga,gf
            all_games.append((str(row.FixtureDate),int(row.FixtureId),gf,ga,
                              int(row.Gameweek)))
    games=sorted(all_games,reverse=True)[:10]
    if len(games)!=10:
        raise AssertionError("Insufficient current-season games to validate")
    return {
        "Played":len(games),
        "GoalsFor":sum(x[2] for x in games),
        "GoalsAgainst":sum(x[3] for x in games),
        "Points":sum(3 if x[2]>x[3] else 1 if x[2]==x[3] else 0 for x in games),
        "Gameweeks":{x[4] for x in games},
    }


class GW14CurrentSeasonAppAcceptance(unittest.TestCase):
    def test_source_freshness_direct_tool_and_gw14_actual_match(self):
        latest=pd.read_csv(RESULTS/"2026_27_gw14_results.csv")
        self.assertEqual(len(latest),10)
        self.assertTrue(latest.Status.eq("FINISHED").all())
        captured=pd.to_datetime(latest.ResultTimestamp,utc=True).max().isoformat()
        self.assertEqual(str(latest.FixtureDate.max()),"2026-12-06")
        for team in ("Chelsea","Liverpool","Man United","Man City"):
            actual=independent_last_ten(team)
            result=form_summary(team,10,season="2026/27")
            self.assertEqual(result["latest_completed_gameweek"],14)
            self.assertEqual(result["latest_result_date"],"2026-12-06")
            self.assertEqual(result["result_snapshot_as_of_utc"],captured)
            self.assertEqual(result["previous_season_matches_used"],0)
            self.assertIn(14,actual["Gameweeks"])
            for key in ("Played","GoalsFor","GoalsAgainst","Points"):
                self.assertEqual(int(result["data"][0][key]),actual[key],
                                 f"{team} {key}")
        self.assertIn("GW14",str((RESULTS/"2026_27_gw14_results.csv").name).upper())

    def test_2026_27_conversation_has_freshness_in_visible_answer(self):
        bot=ProductConversation()
        answer=bot.ask("Compare Chelsea and Liverpool over their last 10 Premier League matches",
                       thread_id="gw14-freshness")
        self.assertTrue(answer["complete"],answer["trace"])
        self.assertEqual(answer["route"],"deterministic_investigation")
        self.assertEqual(answer["freshness"]["latest_completed_gameweek"],14)
        self.assertIn("Latest archived completed gameweek: GW14",answer["answer"])
        self.assertIn("2026-12-07T17:53:45",answer["answer"])
        self.assertIn("not a live feed",answer["answer"])
        self.assertEqual(answer["planner_requests"],0)
        rows={e["arguments"]["team"]:e["result"]["data"][0]
              for e in answer["evidence"] if e["tool"]=="form_summary"}
        for team in ("Chelsea","Liverpool"):
            calculated=independent_last_ten(team)
            for key in ("GoalsFor","GoalsAgainst","Points"):
                self.assertEqual(int(rows[team][key]),calculated[key])

    def test_legacy_historical_season_has_no_current_season_freshness_label(self):
        bot=ProductConversation()
        answer=bot.ask("Compare Arsenal and Liverpool's last 10 matches in 2023/24",
                       thread_id="historical-isolation")
        self.assertTrue(answer["complete"],answer["trace"])
        self.assertIn("Historical season: 2023/24",answer["answer"])
        self.assertNotIn("Latest archived completed gameweek: GW14",answer["answer"])
        self.assertIsNone(answer.get("freshness"))

    def test_streamlit_production_current_gw14_freshness_visible_outside_expander(self):
        app=AppTest.from_file(str(APP),default_timeout=45).run()
        self.assertEqual(len(app.exception),0,list(app.exception))
        app.chat_input[0].set_value(
            "Compare Chelsea and Liverpool over their last 10 Premier League matches"
        ).run()
        self.assertEqual(len(app.exception),0,list(app.exception))
        messages=app.session_state["conversation"]
        self.assertTrue(messages[-1]["v2_verified"])
        self.assertIn("Latest archived completed gameweek: GW14",messages[-1]["content"])
        self.assertTrue(any("GW14" in element.value for element in app.markdown))
        self.assertTrue(any(e.label=="Verified statistics and sources"
                            for e in app.get("expander")))
        self.assertEqual(app.session_state["debug_info"][-1]["routing"],
                         "product_v2_verified")

    def test_private_preview_works_without_groq_and_shows_gw14_provenance(self):
        with patch.dict(os.environ,{"FOOTBALL_GROQ_ENABLED":"0"}):
            app=AppTest.from_file(str(PREVIEW),default_timeout=45).run()
            self.assertEqual(len(app.exception),0,list(app.exception))
            app.chat_input[0].set_value(
                "Compare Chelsea and Liverpool over their last 10 Premier League matches"
            ).run()
            self.assertEqual(len(app.exception),0,list(app.exception))
            messages=app.session_state["v2_private_messages"]
            self.assertIn("Latest archived completed gameweek: GW14",messages[-1]["content"])
            self.assertIn("0 Groq request",messages[-1]["status"])
            self.assertTrue(any("GW14" in x.value for x in app.markdown))

    def test_conversational_followup_preserves_current_freshness(self):
        bot=ProductConversation()
        first=bot.ask("How has Chelsea scored over its last ten matches?",
                      thread_id="current-chain")
        self.assertTrue(first["complete"])
        second=bot.ask("What about Liverpool?",thread_id="current-chain")
        self.assertTrue(second["complete"],second["trace"])
        self.assertEqual(second["freshness"]["latest_completed_gameweek"],14)
        self.assertIn("Latest archived completed gameweek: GW14",second["answer"])
        self.assertEqual([e["arguments"] for e in second["evidence"]
                          if e["tool"]=="form_summary"],
                         [{"team":"Liverpool","games":10}])

if __name__=="__main__":
    unittest.main()
