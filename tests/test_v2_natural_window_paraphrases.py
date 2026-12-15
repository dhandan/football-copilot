"""New natural-phrase V2 acceptance suite, independent of the frozen 40 cases.

Read-only checks actual repository football sources; never uses a hosted LLM
or changes frozen gameweek evidence. A passed case is an observed expected
behaviour, not population-level correctness or hosted usability.
"""
import unittest

from agent.investigator_v2 import parse_scope
from agent.product_conversation_v2 import ProductConversation


class NaturalWindowParaphraseTests(unittest.TestCase):
    def setUp(self):
        self.bot = ProductConversation()

    def _form(self, question, teams, games, thread):
        result = self.bot.ask(question, thread_id=thread)
        self.assertTrue(result["complete"], (question, result.get("trace")))
        self.assertEqual(result["route"], "deterministic_investigation", question)
        self.assertEqual(result["planner_requests"], 0)
        found = [e for e in result["evidence"] if e.get("tool") == "form_summary"]
        self.assertEqual({e["arguments"]["team"] for e in found}, set(teams))
        self.assertEqual(len(found), len(teams))
        for e in found:
            self.assertEqual(e["arguments"]["games"], games)
            row = e["result"]["data"][0]
            self.assertEqual(int(row["Played"]), games)
            self.assertEqual(int(row["Won"])+int(row["Drawn"])+int(row["Lost"]), games)
            self.assertEqual(3*int(row["Won"])+int(row["Drawn"]), int(row["Points"]))
        return result

    def test_latest_five_plain_team_form(self):
        self._form("How have Chelsea performed in their latest five matches?",
                   ("Chelsea",), 5, "latest-5")

    def test_most_recent_ten_general_comparison(self):
        out = self._form("Compare Arsenal and Liverpool over their most recent 10 matches.",
                         ("Arsenal","Liverpool"), 10, "compare-10")
        self.assertIn("Over their last 10 matches", out["answer"])

    def test_most_recent_seven_with_score_focus(self):
        out = self._form("Who has scored more in Brighton and Brentford's most recent seven matches?",
                         ("Brighton","Brentford"), 7, "attack-7")
        self.assertIn("Attacking verdict",out["answer"])

    def test_latest_six_defensive_comparison(self):
        out = self._form("Compare Man City and Man United defensively in their latest six league matches.",
                         ("Man City","Man United"), 6, "defence-6")
        self.assertIn("goals-conceded record",out["answer"])

    def test_latest_five_with_promoted_club_alias(self):
        self._form("Show Coventry City's latest five games",
                   ("Coventry City",), 5, "coventry")

    def test_most_recent_five_with_hull_alias(self):
        self._form("Compare Hull City and Ipswich's most recent five matches",
                   ("Hull City","Ipswich"), 5, "hull")

    def test_historical_most_recent_ten_does_not_use_full_season(self):
        out = self._form("Compare Arsenal and Liverpool's most recent ten games in 2023/24",
                         ("Arsenal","Liverpool"), 10, "historical-ten")
        self.assertIn("2023/24", out["answer"])
        self.assertNotIn("complete 38-match",out["answer"])
        forms = [e for e in out["evidence"] if e.get("tool") == "form_summary"]
        self.assertTrue(all(e["result"]["season"] == "2023/24" for e in forms))
        self.assertNotIn("Latest archived completed gameweek",out["answer"])

    def test_historical_latest_seven_does_not_become_full_season(self):
        out = self._form("How many did Chelsea score over their latest seven games in 2024/25?",
                         ("Chelsea",), 7, "historical-seven")
        self.assertIn("2024/25",out["answer"])
        self.assertNotIn("complete 38-match",out["answer"])

    def test_followup_preserves_latest_seven_and_focus(self):
        self._form("How has Arsenal scored in its most recent seven matches?",
                   ("Arsenal",), 7, "follow-7")
        out = self._form("What about Chelsea?",("Chelsea",),7,"follow-7")
        self.assertNotIn("| Arsenal |",out["answer"])
        self.assertIn("GoalsFor",str(out["evidence"]))

    def test_historical_followup_retains_season_and_latest_window(self):
        self._form("Compare Arsenal and Liverpool in their latest five matches in 2023/24",
                   ("Arsenal","Liverpool"),5,"hist-follow")
        out = self._form("What about Chelsea?",("Chelsea",),5,"hist-follow")
        self.assertTrue(all(e["result"]["season"]=="2023/24"
                            for e in out["evidence"] if e.get("tool")=="form_summary"))
        self.assertIn("2023/24",out["answer"])

    def test_explicit_new_window_overrides_old(self):
        self._form("Compare Arsenal and Liverpool over their latest 10 matches",
                   ("Arsenal","Liverpool"),10,"window-switch")
        self._form("What about their most recent five matches?",
                   ("Arsenal","Liverpool"),5,"window-switch")

    def test_explicit_new_season_overrides_old(self):
        self._form("How has Arsenal performed in its latest five games in 2023/24?",
                   ("Arsenal",),5,"season-switch")
        out=self._form("And Chelsea in the current season?",("Chelsea",),5,"season-switch")
        self.assertNotIn("Historical season: 2023/24",out["answer"])
        self.assertTrue(any(e["result"].get("season")=="2026/27"
                            for e in out["evidence"] if e.get("tool")=="form_summary"))

    def test_prediction_remains_outside_offline_form_route(self):
        self._form("Show Liverpool's latest five results",("Liverpool",),5,"prediction-gate")
        out=self.bot.ask("Predict Liverpool's next match",thread_id="prediction-gate")
        self.assertFalse(out["complete"])
        self.assertEqual(out["route"],"unsupported")
        self.assertFalse(out["evidence"])

    def test_unqualified_open_request_has_no_invented_window(self):
        out=self.bot.ask("Tell me about Liverpool",thread_id="open")
        self.assertEqual(out["route"],"unsupported")
        self.assertFalse(out["complete"])
        self.assertEqual(out["evidence"],[])

    def test_latest_31_matches_does_not_truncate_to_30(self):
        out=self.bot.ask("Compare Arsenal and Liverpool over their latest 31 matches",
                         thread_id="limit")
        self.assertEqual(out["route"],"unsupported")
        self.assertFalse(out["complete"])
        self.assertFalse(out["evidence"])

    def test_most_recent_phrasing_is_explicitly_parsed(self):
        for wording, expected in (("latest five matches",5),
                                  ("most recent 10 league games",10),
                                  ("most recent seven Premier League matches",7),
                                  ("latest 6 games",6)):
            with self.subTest(wording=wording):
                scope=parse_scope("Compare Arsenal and Chelsea over their "+wording)
                self.assertEqual(scope.games,expected)
                self.assertEqual(scope.teams,("Arsenal","Chelsea"))

    def test_new_thread_does_not_inherit_previous_window(self):
        self._form("Show Chelsea's most recent five matches",
                   ("Chelsea",),5,"thread-a")
        out=self.bot.ask("Show Arsenal's results",thread_id="thread-b")
        self.assertFalse(out["complete"])
        self.assertEqual(out["route"],"unsupported")


if __name__ == "__main__":
    unittest.main()
