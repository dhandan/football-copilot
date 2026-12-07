"""Full historical Premier League season: real read-only, cross-reconciled evidence.

These are actual DuckDB acceptance tests plus artificial corruption guards.
"""
import unittest
from dataclasses import replace
from unittest.mock import patch

from agent.investigator_v2 import parse_scope
from agent.product_conversation_v2 import ProductConversation
from agent import historical_verified_v2 as h


class FullSeasonVerificationTests(unittest.TestCase):
    def setUp(self):
        self.chat=ProductConversation()

    def test_full_season_two_clubs_cross_reconciles_league_standings(self):
        out=self.chat.ask("Compare Arsenal and Liverpool over the full season in 2023/24",
                          thread_id="full")
        self.assertEqual(out["route"],"verified_full_season",out)
        self.assertTrue(out["complete"],out)
        self.assertEqual([e["tool"] for e in out["evidence"]],
                         ["league_table","team_record","team_record"])
        self.assertIn("38-match Premier League season",out["answer"])
        self.assertIn("Verified historical season: 2023/24",out["answer"])
        for team in ("Arsenal","Liverpool"):
            e=next(x for x in out["evidence"] if x["tool"]=="team_record"
                   and x["arguments"]["team"]==team)
            r=e["result"]["data"][0]
            self.assertEqual(r["Played"],38)
            self.assertIn(f"| {team} | 38 |",out["answer"])
            self.assertEqual(3*r["Won"]+r["Drawn"],r["Points"])

    def test_single_team_venue_totals_match_complete_season(self):
        out=self.chat.ask("Show Arsenal's home and away record in 2023/24",
                          thread_id="venue")
        self.assertEqual(out["route"],"verified_full_season",out)
        self.assertTrue(out["complete"],out)
        self.assertIn("### Home and away",out["answer"])
        r=next(x["result"]["data"][0] for x in out["evidence"]
               if x["tool"]=="team_record")
        v=next(x["result"]["data"] for x in out["evidence"]
               if x["tool"]=="home_away_record")
        self.assertEqual({x["Venue"] for x in v},{"Home","Away"})
        self.assertEqual({x["Played"] for x in v},{19})
        for key in h._FIELDS:
            self.assertEqual(sum(x[key] for x in v),r[key])

    def test_historical_h2h_reciprocal_source_and_explicit_season(self):
        out=self.chat.ask("Arsenal vs Liverpool head to head in 2023/24",
                          thread_id="h2h")
        self.assertEqual(out["route"],"verified_full_season",out)
        self.assertTrue(out["complete"],out)
        rows=next(e["result"]["data"] for e in out["evidence"]
                  if e["tool"]=="head_to_head")
        self.assertEqual(len(rows),2)
        self.assertEqual({r["Venue"] for r in rows},{"Home","Away"})
        self.assertIn("exactly two league meetings",out["answer"])

    def test_full_season_followups_keep_teams_season_and_full_window(self):
        start=self.chat.ask("Compare Arsenal and Liverpool for the full season in 2023/24",
                            thread_id="context")
        self.assertTrue(start["complete"],start)
        step=self.chat.ask("How about their home and away performance?",
                           thread_id="context")
        self.assertTrue(step["complete"],step)
        self.assertIn("Home and away",step["answer"])
        step2=self.chat.ask("What was their head to head?",
                            thread_id="context")
        self.assertTrue(step2["complete"],step2)
        self.assertIn("Head-to-head",step2["answer"])
        self.assertEqual(self.chat.investigator.context["context"].season,"2023/24")
        self.assertIsNone(self.chat.investigator.context["context"].games)

    def test_full_season_switch_team_retains_year_never_old_team(self):
        first=self.chat.ask("Show Arsenal's whole season record in 2023/24",
                            thread_id="new-team")
        self.assertTrue(first["complete"],first)
        second=self.chat.ask("What about Chelsea?",thread_id="new-team")
        self.assertTrue(second["complete"],second)
        self.assertEqual(second["route"],"verified_full_season")
        self.assertIn("| Chelsea | 38 |",second["answer"])
        self.assertNotIn("| Arsenal | 38 |",second["answer"])
        self.assertIn("2023/24",second["answer"])

    def test_last_n_retains_last_n_not_full_season(self):
        out=self.chat.ask("Compare Arsenal and Liverpool's last 10 matches in 2023/24",
                          thread_id="last-n")
        self.assertEqual(out["route"],"deterministic_investigation",out)
        self.assertTrue(out["complete"],out)
        self.assertNotIn("complete 38-match",out["answer"])

    def test_out_of_scope_team_or_incomplete_season_fails_closed(self):
        unavailable=self.chat.ask("Compare Arsenal and Hull City for the whole season in 2023/24",
                                  thread_id="unavailable")
        self.assertEqual(unavailable["route"],"verified_historical_unavailable")
        self.assertFalse(unavailable["complete"])
        self.assertFalse(unavailable["evidence"])
        # A named recent/incomplete season must not be represented as a
        # completed 38-game historical season.
        with patch.object(h,"league_table",return_value={"data":[
                {"Team":"Arsenal","Played":9,"Won":5,"Drawn":2,"Lost":2,
                 "GoalsFor":16,"GoalsAgainst":7,"Points":17}]}):
            incomplete=self.chat.ask(
                "Compare Arsenal and Liverpool for the complete season in 2023/24",
                thread_id="corruption")
            self.assertEqual(incomplete["route"],"verified_historical_unavailable")
            self.assertFalse(incomplete["complete"])

    def test_venue_reconciliation_corruption_is_rejected(self):
        old=h.home_away_record
        def changed(team,season):
            result=old(team,season)
            changed_rows=[dict(x) for x in result["data"]]
            changed_rows[0]["GoalsAgainst"]=int(changed_rows[0]["GoalsAgainst"])+1
            return {"data":changed_rows}
        with patch.object(h,"home_away_record",side_effect=changed):
            out=self.chat.ask("Show Arsenal home and away in 2023/24",
                              thread_id="venue-corruption")
        self.assertEqual(out["route"],"verified_historical_unavailable")
        self.assertFalse(out["complete"])

    def test_failed_complete_season_cannot_poison_conversation(self):
        self.chat.ask("Compare Arsenal and Liverpool over their last five matches",
                      thread_id="guard")
        before=self.chat.investigator.context["guard"]
        out=self.chat.ask("What about Hull City for the whole season in 2023/24?",
                          thread_id="guard")
        self.assertFalse(out["complete"])
        self.assertEqual(self.chat.investigator.context["guard"],before)

    def test_separate_threads_do_not_inherit_full_season_scope(self):
        self.chat.ask("Compare Arsenal and Liverpool over the full season in 2023/24",
                      thread_id="a")
        out=self.chat.ask("What about Chelsea?",thread_id="b")
        self.assertFalse(out["complete"])
        self.assertEqual(out["route"],"unsupported")

if __name__=="__main__":
    unittest.main()
