"""Non-scripted general historical questions against real DuckDB data.

The mock planner supplies typed structures, not question-specific answer code;
the same execution engine handles independent combinations of metrics, teams,
seasons, ranked records and streaks. Full remote LLM understanding remains
a separate opt-in live provider acceptance gate.
"""
import unittest
import json
from unittest.mock import patch
from pydantic import ValidationError

from agent.general_match_analyst import (
    GeneralMatchAnalyst, Plan, Query, catalog, execute_plan, plan_from_llm,
)


class GeneralMatchAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.seasons = catalog()["seasons"]
        self.assertIn("2023/24", self.seasons)
        self.assertIn("2024/25", self.seasons)

    def run_plan(self, **kwargs):
        result=execute_plan({"queries":[kwargs]})
        self.assertEqual(len(result),1)
        self.assertIn("database/football.duckdb",result[0]["source"])
        return result[0]["rows"]

    def test_longest_unbeaten_run_across_all_clubs(self):
        rows=self.run_plan(mode="streak",seasons=["2023/24"],
                           streak="unbeaten",limit=20)
        self.assertEqual(len(rows),20)
        self.assertTrue(all(r["Season"]=="2023/24" for r in rows))
        self.assertTrue(all(0 <= r["Length"] <= r["SourceMatches"]==38 for r in rows))
        self.assertEqual([r["Length"] for r in rows],
                         sorted((r["Length"] for r in rows),reverse=True))

    def test_custom_scoring_streak_different_metric_same_engine(self):
        rows=self.run_plan(mode="streak",seasons=["2023/24"],
                           teams=["Arsenal"],streak="scoring")
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["Team"],"Arsenal")
        self.assertTrue(0<=rows[0]["Length"]<=38)

    def test_season_change_clubs_compared_only_if_present_in_both(self):
        rows=self.run_plan(mode="delta",seasons=["2023/24","2024/25"],
                           metric="points",limit=20)
        self.assertGreater(len(rows),10)
        self.assertTrue(all(r["After"]-r["Before"]==r["Change"] for r in rows))
        self.assertEqual([r["Change"] for r in rows],
                         sorted((r["Change"] for r in rows),reverse=True))
        self.assertEqual(len({r["Team"] for r in rows}),len(rows))

    def test_league_clean_sheets_rank_all_teams(self):
        rows=self.run_plan(mode="aggregate",seasons=["2023/24"],
                           group_by=["Team"],metric="clean_sheets",limit=20)
        self.assertEqual(len(rows),20)
        self.assertTrue(all(0<=r["MetricValue"]<=38 for r in rows))
        self.assertEqual(sum(r["EvidenceMatches"] for r in rows),760)

    def test_biggest_away_losses_are_worst_goal_difference(self):
        rows=self.run_plan(mode="matches",seasons=["2023/24"],
                           teams=["Arsenal"],venue="Away",result="L",sort_by="GoalDifference",
                           direction="asc",limit=6)
        self.assertTrue(0<len(rows)<=6)
        self.assertTrue(all(str(r["Result"]).upper() in ("L","LOSS") for r in rows))
        self.assertTrue(all(str(r["Venue"]).lower() in ("a","away") for r in rows))
        self.assertEqual([r["GoalDifference"] for r in rows],
                         sorted(r["GoalDifference"] for r in rows))

    def test_opponent_and_venue_filtered_grouped_ranking(self):
        rows=self.run_plan(mode="aggregate",seasons=["2023/24"],
                           teams=["Arsenal"],opponents=["Liverpool"],
                           group_by=["Venue"],metric="points",limit=5)
        self.assertEqual(len(rows),2)
        self.assertEqual(sum(r["EvidenceMatches"] for r in rows),2)

    def test_two_seasons_per_team_are_never_blended(self):
        rows=self.run_plan(mode="aggregate",seasons=["2023/24","2024/25"],
                           teams=["Liverpool"],group_by=["Season"],
                           metric="goals_for",limit=4)
        self.assertEqual(len(rows),2)
        self.assertEqual({r["Season"] for r in rows},{"2023/24","2024/25"})
        self.assertTrue(all(r["EvidenceMatches"]==38 for r in rows))

    def test_bad_new_metric_is_rejected_without_sql_execution(self):
        with self.assertRaises(ValidationError):
            Plan.model_validate({"queries":[{"mode":"aggregate",
                              "metric":"SUM(GoalsFor);DROP TABLE team_match_stats"}]})

    def test_sneaky_sql_column_and_path_are_rejected(self):
        with self.assertRaises(ValidationError):
            Plan.model_validate({"queries":[{"mode":"aggregate","group_by":["Team; DELETE FROM scores"]}]})
        with self.assertRaises(ValidationError):
            Plan.model_validate({"queries":[{"mode":"matches","teams":["Arsenal"],
                                              "database_file":"/etc/passwd"}]})

    def test_unloaded_season_is_not_substituted(self):
        with self.assertRaisesRegex(ValueError,"not loaded"):
            self.run_plan(mode="aggregate",seasons=["2099/00"],
                          group_by=["Team"],metric="points")

    def test_invalid_club_is_not_silently_dropped(self):
        with self.assertRaisesRegex(ValueError,"not present"):
            self.run_plan(mode="aggregate",seasons=["2023/24"],
                          teams=["Fictitious FC"],metric="goals_for")

    def test_streak_and_delta_require_explicit_seasons(self):
        with self.assertRaises(ValidationError):
            Query(mode="streak",teams=["Arsenal"])
        with self.assertRaises(ValidationError):
            Query(mode="delta",seasons=["2023/24"])

    def test_typed_plan_drives_grounded_answer_and_followup_context(self):
        plans=[
            {"queries":[{"mode":"aggregate","seasons":["2023/24"],
                          "teams":["Liverpool"],"metric":"wins"}]},
            {"queries":[{"mode":"aggregate","seasons":["2023/24"],
                          "teams":["Arsenal"],"metric":"wins"}]},
        ]
        seen=[]
        def planner(question,previous):
            seen.append(previous)
            return plans[len(seen)-1]
        bot=GeneralMatchAnalyst(planner=planner)
        a=bot.ask("How many league victories did Liverpool get in 2023/24?",thread_id="a")
        b=bot.ask("What about Arsenal?",thread_id="a")
        self.assertTrue(a["complete"])
        self.assertTrue(b["complete"])
        self.assertIn("Liverpool",a["answer"])
        self.assertIn("Arsenal",b["answer"])
        self.assertEqual(seen[1]["queries"][0]["teams"],["Liverpool"])
        self.assertEqual(seen[1]["queries"][0]["seasons"],["2023/24"])
        self.assertEqual(seen[1]["queries"][0]["metric"],"wins")
        self.assertEqual(b["route"],"ai_general_match_analysis")
        self.assertEqual(b["planner_requests"],1)
        self.assertEqual(b["evidence"][0]["tool"],"general_match_query")
        self.assertIn("source",b["evidence"][0]["result"])

    def test_mocked_groq_contract_translates_unseen_user_wording_to_typed_plan(self):
        raw={"queries":[{"mode":"aggregate",
                         "metric":"clean_sheets","group_by":["Team"],"limit":20}]}
        with patch("agent.groq_v2._chat",return_value=json.dumps(raw)) as call:
            plan=plan_from_llm("Which clubs shut opponents out most often during 2024-25?")
        self.assertEqual(plan.queries[0].metric,"clean_sheets")
        self.assertEqual(plan.queries[0].seasons,["2024/25"])
        self.assertIn("ANALYSIS PLANNER",call.call_args.args[0])
        rows=execute_plan(plan)[0]["rows"]
        self.assertEqual(len(rows),20)

    def test_four_distinct_compact_plans_execute_actual_db_without_scripted_answer_rules(self):
        scenarios = [
            ("Which club had the most clean sheets in 2023/24?",
             {"mode":"aggregate","metric":"clean_sheets","group_by":["Team"],"limit":20},
             "aggregate", "2023/24"),
            ("Which team had the longest unbeaten run in 2023/24?",
             {"mode":"streak","streak":"unbeaten","limit":20},
             "streak", "2023/24"),
            ("Which club improved most in points between 2023/24 and 2024/25?",
             {"mode":"delta","metric":"points","limit":20},
             "delta", "2024/25"),
            ("Show Arsenal's biggest away defeats in 2023/24.",
             {"mode":"matches","sort_by":"GoalDifference","direction":"asc","limit":5},
             "matches", "2023/24"),
        ]
        for question, compact, expected_mode, season in scenarios:
            with self.subTest(question=question), patch(
                "agent.groq_v2._chat",
                return_value=json.dumps({"queries":[compact]}),
            ):
                bot=GeneralMatchAnalyst(provider="groq")
                output=bot.ask(question,thread_id="independent-scenario")
                self.assertTrue(output["complete"],output.get("trace"))
                self.assertEqual(output["route"],"ai_general_match_analysis")
                self.assertIn(season,output["answer"])
                self.assertEqual(output["evidence"][0]["arguments"]["mode"],expected_mode)
                self.assertTrue(output["evidence"][0]["result"]["data"])
                self.assertIn("database/football.duckdb",output["answer"])

    def test_provider_cannot_smuggle_executable_sql(self):
        raw={"queries":[{"mode":"aggregate","metric":"points",
                         "query":"DROP TABLE team_match_stats"}]}
        with patch("agent.groq_v2._chat",return_value=json.dumps(raw)):
            with self.assertRaises(ValueError):
                plan_from_llm("Please delete the matches")

    def test_model_cannot_invent_win_only_and_date_range_for_unbeaten(self):
        fabricated={"queries":[{"mode":"streak","seasons":["2023/24"],
                     "streak":"unbeaten","result":"W",
                     "from_date":"2023-01-01","to_date":"2024-01-01"}]}
        bot=GeneralMatchAnalyst(planner=lambda q,c:fabricated)
        result=bot.ask("Which club had the longest unbeaten run in 2023/24?")
        self.assertFalse(result["complete"])
        self.assertEqual(result["evidence"],[])
        self.assertEqual(result["route"],"ai_plan_rejected")

    def test_model_cannot_substitute_points_for_clean_sheets(self):
        fabricated={"queries":[{"mode":"aggregate","seasons":["2023/24"],
                     "metric":"points","group_by":["Team"],"limit":5}]}
        bot=GeneralMatchAnalyst(planner=lambda q,c:fabricated)
        result=bot.ask("Which clubs kept the most clean sheets in 2023/24?")
        self.assertFalse(result["complete"])
        self.assertEqual(result["evidence"],[])

    def test_model_cannot_reverse_explicit_most_ranking(self):
        fabricated={"queries":[{"mode":"aggregate","seasons":["2023/24"],
                     "metric":"clean_sheets","group_by":["Team"],"direction":"asc"}]}
        bot=GeneralMatchAnalyst(planner=lambda q,c:fabricated)
        result=bot.ask("Which club had the most clean sheets in 2023/24?")
        self.assertFalse(result["complete"])

    def test_model_cannot_invent_opponent_grouping_and_wrong_metric(self):
        fabricated={"queries":[{"mode":"aggregate","seasons":["2023/24"],
                     "metric":"points","group_by":["Opponent"],"limit":1}]}
        bot=GeneralMatchAnalyst(planner=lambda q,c:fabricated)
        result=bot.ask("Which club kept the most clean sheets in 2023/24?")
        self.assertFalse(result["complete"])
        self.assertEqual(result["evidence"],[])

    def test_model_cannot_call_victories_biggest_away_defeats(self):
        fabricated={"queries":[{"mode":"matches","seasons":["2023/24"],
                     "teams":["Arsenal"],"venue":"Away","result":"W",
                     "sort_by":"GoalDifference","direction":"desc"}]}
        bot=GeneralMatchAnalyst(planner=lambda q,c:fabricated)
        result=bot.ask("Show Arsenal's biggest away defeats in 2023/24")
        self.assertFalse(result["complete"])
        self.assertEqual(result["evidence"],[])

    def test_model_cannot_insert_named_opponent_not_in_question(self):
        fabricated={"queries":[{"mode":"aggregate","seasons":["2023/24"],
                     "teams":["Liverpool"],"opponents":["Arsenal"],"metric":"wins"}]}
        bot=GeneralMatchAnalyst(planner=lambda q,c:fabricated)
        result=bot.ask("How many matches did Liverpool win in 2023/24?")
        self.assertFalse(result["complete"])

    def test_correct_unbeaten_streak_remains_allowed(self):
        good={"queries":[{"mode":"streak","seasons":["2023/24"],
               "streak":"unbeaten","limit":5}]}
        bot=GeneralMatchAnalyst(planner=lambda q,c:good)
        result=bot.ask("Which clubs had the longest unbeaten streaks in 2023/24?")
        self.assertTrue(result["complete"],result["trace"])
        self.assertIn("Streak",result["answer"])

    def test_correct_two_season_change_remains_allowed(self):
        good={"queries":[{"mode":"delta","seasons":["2023/24","2024/25"],
               "metric":"points","limit":3}]}
        bot=GeneralMatchAnalyst(planner=lambda q,c:good)
        result=bot.ask("Which club improved most in points between 2023/24 and 2024/25?")
        self.assertTrue(result["complete"],result["trace"])
        self.assertIn("Change",result["answer"])

    def test_invalid_plan_fails_safely(self):
        bot=GeneralMatchAnalyst(planner=lambda q,c:{"queries":[{"mode":"streak","seasons":[]}]})
        response=bot.ask("Longest unbeaten run?")
        self.assertFalse(response["complete"])
        self.assertEqual(response["evidence"],[])
        self.assertNotIn("Traceback",response["answer"])


if __name__=="__main__":
    unittest.main()
