"""User-facing facts-first V2 product route, including conversational state."""
import unittest

from agent.product_conversation_v2 import ProductConversation


class ProductConversationTests(unittest.TestCase):
    def setUp(self):
        self.chat = ProductConversation()

    def test_verified_form_comparison_without_groq(self):
        output = self.chat.ask(
            "Compare Brighton and Brentford's last seven Premier League matches",
            thread_id="one")
        self.assertEqual(output["route"], "deterministic_investigation")
        self.assertTrue(output["complete"], output.get("trace"))
        self.assertEqual(output["planner_requests"], 0)
        self.assertIn("Brighton", output["answer"])
        self.assertIn("Brentford", output["answer"])

    def test_open_comparison_leads_with_points_attack_and_defence(self):
        question = "Compare Arsenal and Liverpool over their last 10 Premier League matches."
        out = self.chat.ask(question, thread_id="overall")
        self.assertTrue(out["complete"], out["trace"])
        rows = {e["arguments"]["team"]: e["result"]["data"][0]
                for e in out["evidence"] if e["tool"] == "form_summary"}
        lead = out["answer"].split("### Verified football evidence")[0]
        self.assertTrue(lead.startswith("### Answer\nOver their last 10 matches"))
        for team in ("Arsenal", "Liverpool"):
            self.assertIn(team, lead)
            self.assertIn(str(int(rows[team]["Points"])), lead)
            self.assertIn(str(int(rows[team]["GoalsFor"])), lead)
            self.assertIn(str(int(rows[team]["GoalsAgainst"])), lead)
        # A new completed gameweek can change the winner or create a tie.
        # Assert the verdict agrees with the actual deterministic evidence.
        attack = [int(rows[t]["GoalsFor"]) for t in ("Arsenal","Liverpool")]
        if attack[0]==attack[1]:
            self.assertIn("both scored", lead)
        else:
            self.assertIn("scored more goals", lead)
        defence = [int(rows[t]["GoalsAgainst"]) for t in ("Arsenal","Liverpool")]
        if defence[0]==defence[1]:
            self.assertIn("conceded", lead)
        else:
            self.assertIn("conceded fewer", lead)
        self.assertEqual(out["planner_requests"], 0)

    def assert_defensive_lead(self, out):
        lead = out["answer"].split("### Verified football evidence")[0]
        conceded = {
            item["arguments"]["team"]: int(item["result"]["data"][0]["GoalsAgainst"])
            for item in out["evidence"] if item["tool"] == "form_summary"
        }
        self.assertEqual(set(conceded), {"Arsenal", "Liverpool"})
        if conceded["Arsenal"] == conceded["Liverpool"]:
            self.assertIn(f"conceded the same number of goals ({conceded['Arsenal']} each)", lead)
        else:
            winner = min(conceded, key=conceded.get)
            self.assertIn(f"{winner} had the better goals-conceded record", lead)

    def test_specialised_defence_question_keeps_defensive_lead(self):
        out = self.chat.ask(
            "Compare Arsenal and Liverpool's defensive records over their last 10 matches.",
            thread_id="defence-focus")
        self.assertTrue(out["complete"], out["trace"])
        self.assert_defensive_lead(out)
        self.assertNotIn("Over their last 10 matches, ", out["answer"].split(
            "### Verified football evidence")[0])

    def test_specialised_attack_question_keeps_attacking_lead(self):
        out = self.chat.ask(
            "Compare Arsenal and Liverpool's goals scored over their last 10 matches.",
            thread_id="attack-focus")
        self.assertTrue(out["complete"], out["trace"])
        rows = {e["arguments"]["team"]: e["result"]["data"][0]
                for e in out["evidence"] if e["tool"]=="form_summary"}
        lead = out["answer"].split("### Verified football evidence")[0]
        goals = [int(rows[t]["GoalsFor"]) for t in ("Arsenal","Liverpool")]
        if goals[0]==goals[1]:
            self.assertIn(f"scored {goals[0]} goals each", lead)
        else:
            self.assertIn("scored more goals", lead)
        self.assertNotIn("This compares observed results", out["answer"])

    def test_followup_keeps_teams_and_changes_focus(self):
        self.chat.ask("Compare Brighton and Brentford's last seven matches",
                      thread_id="follow")
        out = self.chat.ask(
            "Who has scored more goals across those seven matches?",
            thread_id="follow")
        self.assertEqual(out["route"], "deterministic_investigation")
        self.assertTrue(out["complete"], out["trace"])
        self.assertIn("Attacking verdict", out["answer"])

    def test_defensively_followup_overrides_previous_attack_focus(self):
        self.chat.ask(
            "Compare Arsenal and Liverpool's goals scored over their last 10 matches",
            thread_id="switch-focus")
        out = self.chat.ask("Who has been better defensively over those 10 matches?",
                            thread_id="switch-focus")
        self.assertTrue(out["complete"], out["trace"])
        lead = out["answer"].split("### Verified football evidence")[0]
        self.assert_defensive_lead(out)
        self.assertNotIn("scored more goals", lead)
        self.assertEqual(out["planner_requests"], 0)

    def test_live_opponent_strength_followup_after_venue_attack(self):
        """Regression for the fourth real user acceptance question."""
        thread = "live-opponent-strength"
        self.chat.ask("Compare Arsenal and Liverpool over their last 10 Premier League matches.", thread_id=thread)
        self.chat.ask("Who has been better defensively over those 10 matches?", thread_id=thread)
        self.chat.ask("How does their home and away scoring compare over those 10 matches?", thread_id=thread)
        question = "Could the strength of their opponents explain the difference in their recent performances?"
        result = self.chat.ask(question, thread_id=thread)
        self.assertEqual(result["route"], "deterministic_investigation", result["trace"])
        self.assertTrue(result["complete"], result["trace"])
        self.assertEqual(result["planner_requests"], 0)
        self.assertIn("Pre-match opponent form", result["answer"])
        self.assertIn("not a validated defensive adjustment or causal finding", result["answer"])

    def test_two_window_defence_has_a_verified_conclusion(self):
        out = self.chat.ask(
            "Has Arsenal's defence improved in its most recent five matches "
            "compared with the previous five?", thread_id="trend")
        self.assertEqual(out["route"], "deterministic_investigation")
        self.assertTrue(out["complete"], out["trace"])
        self.assertIn("five-match trend", out["answer"])
        self.assertIn("the preceding five", out["answer"])

    def test_live_report_home_away_attack_headline(self):
        """Acceptance: exact follow-up must show the actual venue winners."""
        self.chat.ask("Compare Arsenal and Liverpool over their last 10 Premier League matches",
                      thread_id="live-review")
        self.chat.ask("Compare Arsenal and Liverpool's goals scored over their last 10 matches.",
                      thread_id="live-review")
        out = self.chat.ask(
            "How does Arsenal versus Liverpool home and away scoring compare over their last 10 matches?",
            thread_id="live-review")
        self.assertTrue(out["complete"], out["trace"])
        lead = out["answer"].split("### Verified football evidence")[0]
        self.assertIn("Home: Arsenal scored at a higher rate", lead)
        self.assertIn("Away: Liverpool scored at a higher rate", lead)
        # The PR merge checkout can contain a different committed fixture
        # snapshot. Rates must match whichever real rows were executed.
        rows = {e["arguments"]["team"]: e["result"]["data"][0]
                for e in out["evidence"] if e["tool"] == "form_summary"}
        for venue in ("Home", "Away"):
            for team in ("Arsenal", "Liverpool"):
                split = rows[team]["VenueSplit"][venue]
                expected = int(split["GoalsFor"]) / int(split["Played"])
                self.assertIn(f"{team} {expected:.2f}", lead)
        self.assertEqual(out["planner_requests"], 0)

    def test_why_uses_two_rounds_only_if_verified_gap(self):
        out = self.chat.ask(
            "Why did Brighton score more than Brentford over their last seven matches?",
            thread_id="why")
        self.assertEqual(out["route"], "deterministic_investigation")
        self.assertTrue(out["complete"], out["trace"])
        self.assertIn("Interpretation limit", out["answer"])
        self.assertEqual(out["planner_requests"], 0)

    def test_previous_teams_do_not_leak_across_threads(self):
        a = self.chat.ask("Compare Arsenal and Chelsea over their last five matches",
                          thread_id="a")
        b = self.chat.ask("Compare Everton and Bournemouth over their last five matches",
                          thread_id="b")
        self.assertTrue(a["complete"])
        self.assertTrue(b["complete"])
        self.assertNotIn("| Arsenal |", b["answer"])

    def test_product_surfaces_clickable_followups_without_groq(self):
        out = self.chat.ask(
            "Compare Brighton and Brentford's last seven matches",
            thread_id="suggestions")
        self.assertTrue(out["complete"], out["trace"])
        self.assertEqual(len(out["followups"]), 2)
        self.assertTrue(all("Brighton" in q and "Brentford" in q
                            for q in out["followups"]))
        next_out = self.chat.ask(out["followups"][0],
                                 thread_id="suggestions")
        self.assertEqual(next_out["route"], "deterministic_investigation")
        self.assertTrue(next_out["complete"], next_out["trace"])
        self.assertEqual(next_out["planner_requests"], 0)

    def test_followup_selection_reuses_conversation_scope(self):
        first = self.chat.ask(
            "Compare Brighton and Brentford's last seven matches",
            thread_id="followup-venue")
        query = first["followups"][1]
        out = self.chat.ask(query, thread_id="followup-venue")
        self.assertTrue(out["complete"], out["trace"])
        self.assertIn("Home", out["answer"])
        self.assertIn("Away", out["answer"])
        self.assertEqual(out["planner_requests"], 0)

    def test_one_team_trend_followup_uses_verified_evidence(self):
        first = self.chat.ask(
            "Has Arsenal's defence improved in its most recent five matches "
            "compared with the previous five?", thread_id="team-trend")
        self.assertTrue(first["complete"])
        self.assertEqual(len(first["followups"]), 1)
        later = self.chat.ask(first["followups"][0],
                              thread_id="team-trend")
        self.assertTrue(later["complete"], later["trace"])
        self.assertIn("goals scored", later["answer"])
        self.assertEqual(later["planner_requests"], 0)

    def test_supported_why_followup_has_conditional_context(self):
        first = self.chat.ask(
            "Compare Brighton and Brentford's last seven matches",
            thread_id="why-chain")
        self.assertTrue(first["complete"])
        why = self.chat.ask("Why is that?", thread_id="why-chain")
        self.assertEqual(why["route"], "deterministic_investigation")
        self.assertTrue(why["complete"], why["trace"])
        self.assertIn("Interpretation limit", why["answer"])
        self.assertEqual(why["planner_requests"], 0)

    def test_unsupported_legacy_without_groq_explains_limitation(self):
        out = self.chat.ask("Why was H07 rejected?", thread_id="legacy")
        self.assertEqual(out["route"], "unsupported")
        self.assertFalse(out["complete"])
        self.assertEqual(out["planner_requests"], 0)

    def test_unsupported_with_legacy_delegates_without_rewriting(self):
        class Legacy:
            def ask(self, question, thread_id):
                return {"answer": "Legacy verified response",
                        "trace": ["legacy"], "evidence": []}
        route = ProductConversation(legacy=Legacy())
        out = route.ask("Why was H07 rejected?", thread_id="legacy")
        self.assertEqual(out["route"], "legacy_v2")
        self.assertEqual(out["answer"], "Legacy verified response")


    def test_short_team_switch_retains_prior_window_not_prior_team(self):
        """Real multi-turn issue: 'What about Chelsea?' reuses seven games."""
        first=self.chat.ask("How has Arsenal scored over its last seven matches?",
                            thread_id="team-change")
        self.assertTrue(first["complete"],first["trace"])
        out=self.chat.ask("What about Chelsea?",thread_id="team-change")
        self.assertEqual(out["route"],"deterministic_investigation")
        self.assertTrue(out["complete"],out["trace"])
        self.assertEqual(out["planner_requests"],0)
        calls=[e["arguments"] for e in out["evidence"] if e["tool"]=="form_summary"]
        self.assertEqual(calls,[{"team":"Chelsea","games":7}])
        self.assertIn("Chelsea",out["answer"])
        self.assertNotIn("| Arsenal |",out["answer"])
        self.assertEqual(self.chat.investigator.context["team-change"].focus,"attack")

    def test_elliptical_and_team_switch_inherits_context(self):
        self.chat.ask("How has Arsenal scored in its last ten games?",
                      thread_id="and-team")
        out=self.chat.ask("And Liverpool?",thread_id="and-team")
        self.assertTrue(out["complete"],out["trace"])
        self.assertEqual(
            [e["arguments"] for e in out["evidence"] if e["tool"]=="form_summary"],
            [{"team":"Liverpool","games":10}])
        self.assertEqual(self.chat.investigator.context["and-team"].focus,"attack")

    def test_two_new_teams_replaces_previous_pair_without_silent_merge(self):
        self.chat.ask("Compare Arsenal and Chelsea's last seven matches",
                      thread_id="pair-replace")
        out=self.chat.ask("What about Brighton and Brentford?",
                          thread_id="pair-replace")
        self.assertTrue(out["complete"],out["trace"])
        self.assertEqual(
            [e["arguments"]["team"] for e in out["evidence"]
             if e["tool"]=="form_summary"],["Brighton","Brentford"])
        self.assertTrue(all(e["arguments"]["games"]==7 for e in out["evidence"]
                            if e["tool"]=="form_summary"))
        self.assertNotIn("| Arsenal |",out["answer"])

    def test_explicit_new_window_overrides_previous_and_focus(self):
        self.chat.ask("How has Arsenal scored over its last 10 matches?",
                      thread_id="explicit-change")
        out=self.chat.ask("What about Chelsea's defending over their last 5 matches?",
                          thread_id="explicit-change")
        self.assertTrue(out["complete"],out["trace"])
        self.assertEqual(
            [e["arguments"] for e in out["evidence"] if e["tool"]=="form_summary"],
            [{"team":"Chelsea","games":5}])
        self.assertEqual(self.chat.investigator.context["explicit-change"].focus,"defence")

    def test_unrelated_new_named_team_does_not_inherit_old_window(self):
        self.chat.ask("Compare Arsenal and Chelsea's last seven matches",
                      thread_id="fresh-question")
        out=self.chat.ask("Tell me about Liverpool",thread_id="fresh-question")
        self.assertEqual(out["route"],"unsupported")
        self.assertFalse(out["complete"])
        self.assertEqual(self.chat.investigator.context["fresh-question"].teams,
                         ("Arsenal","Chelsea"))

    def test_future_prediction_followup_not_hijacked_as_historic_form(self):
        self.chat.ask("How has Arsenal scored over their last ten matches?",
                      thread_id="future-followup")
        out=self.chat.ask("What about Chelsea's next match prediction?",
                          thread_id="future-followup")
        self.assertEqual(out["route"],"unsupported")
        self.assertFalse(out["complete"])
        self.assertFalse(out["evidence"])

    def test_explicit_historical_season_not_silently_answered_as_current(self):
        self.chat.ask("Compare Arsenal and Chelsea over their last ten matches",
                      thread_id="season-switch")
        out=self.chat.ask("What about Liverpool in 2023/24?",
                          thread_id="season-switch")
        self.assertEqual(out["route"],"deterministic_investigation")
        self.assertTrue(out["complete"],out["trace"])
        self.assertEqual(self.chat.investigator.context["season-switch"].season,"2023/24")
        self.assertEqual(self.chat.investigator.context["season-switch"].games,10)
        self.assertIn("season 2023/24",out["answer"])
        self.assertEqual(out["evidence"][0]["result"]["season"],"2023/24")
        self.assertEqual(out["evidence"][0]["arguments"],
                         {"team":"Liverpool","games":10})

    def test_historical_and_prediction_routes_still_delegate_to_legacy(self):
        class Legacy:
            def ask(self,question,thread_id):
                return {"answer":"Legacy evidence route","trace":["legacy"],
                        "evidence":[]}
        chat=ProductConversation(legacy=Legacy())
        chat.ask("How has Arsenal scored over its last ten matches?",
                 thread_id="legacy-switch")
        historical=chat.ask("What about Chelsea in 2023/24?",
                            thread_id="legacy-switch")
        self.assertEqual(historical["route"],"deterministic_investigation")
        self.assertTrue(historical["complete"],historical["trace"])
        self.assertEqual(historical["evidence"][0]["result"]["season"],"2023/24")
        predicted=chat.ask("What about Chelsea's next match?",
                           thread_id="legacy-switch")
        self.assertEqual(predicted["route"],"legacy_v2")
        self.assertEqual(predicted["answer"],"Legacy evidence route")


    def test_historical_two_team_last_n_comparison_exact_season_evidence(self):
        out=self.chat.ask(
            "Compare Arsenal and Liverpool's goals scored over their last 10 matches in 2023/24",
            thread_id="historical-compare")
        self.assertEqual(out["route"],"deterministic_investigation")
        self.assertTrue(out["complete"],out["trace"])
        self.assertIn("Historical season: 2023/24",out["answer"])
        self.assertIn("historical Premier League DuckDB",out["answer"])
        forms=[e for e in out["evidence"] if e["tool"]=="form_summary"]
        self.assertEqual(len(forms),2)
        self.assertEqual({e["arguments"]["team"] for e in forms},
                         {"Arsenal","Liverpool"})
        self.assertTrue(all(e["arguments"]["games"]==10 for e in forms))
        self.assertTrue(all(e["result"]["season"]=="2023/24" for e in forms))
        for e in forms:
            data=e["result"]["data"][0]
            self.assertEqual(int(data["Played"]),10)
            self.assertIn(str(int(data["GoalsFor"])),out["answer"])

    def test_historical_contextual_switch_persists_season_and_window(self):
        first=self.chat.ask("Compare Arsenal and Liverpool over their last seven matches in 2024/25",
                            thread_id="historical-chain")
        self.assertTrue(first["complete"],first["trace"])
        out=self.chat.ask("What about Chelsea?",thread_id="historical-chain")
        self.assertTrue(out["complete"],out["trace"])
        self.assertEqual(out["evidence"][0]["arguments"],
                         {"team":"Chelsea","games":7})
        self.assertEqual(out["evidence"][0]["result"]["season"],"2024/25")
        self.assertIn("season 2024/25",out["answer"])
        self.assertTrue(all("2024/25" in q for q in out["followups"]))

    def test_new_named_season_overrides_previous_inherited_season(self):
        self.chat.ask("How has Arsenal scored in its last seven matches in 2023/24?",
                      thread_id="history-override")
        out=self.chat.ask("What about Chelsea in 2024/25?",
                          thread_id="history-override")
        self.assertTrue(out["complete"],out["trace"])
        self.assertEqual(out["evidence"][0]["result"]["season"],"2024/25")
        self.assertEqual(out["evidence"][0]["arguments"]["games"],7)
        self.assertNotIn("season 2023/24",out["answer"])

    def test_explicit_current_season_resets_historical_source(self):
        self.chat.ask("Compare Arsenal and Liverpool's last five matches in 2023/24",
                      thread_id="history-to-current")
        out=self.chat.ask("What about Chelsea in the current season?",
                          thread_id="history-to-current")
        self.assertTrue(out["complete"],out["trace"])
        self.assertEqual(out["evidence"][0]["result"]["requested_games"],5)
        self.assertIn("2026/27",out["evidence"][0]["result"]["season"])
        self.assertNotIn("season 2023/24",out["answer"])

    def test_historical_venue_and_h2h_season_filters_verified(self):
        initial=self.chat.ask(
            "Compare Arsenal and Liverpool's last ten matches in 2023/24",
            thread_id="historical-detail")
        self.assertTrue(initial["complete"],initial["trace"])
        venue=self.chat.ask(
            "What about their home and away record in 2023/24?",
            thread_id="historical-detail")
        self.assertEqual(venue["route"],"verified_full_season",venue["trace"])
        self.assertTrue(venue["complete"],venue["trace"])
        self.assertIn("complete 38-match",venue["answer"])
        self.assertIn("Home and away",venue["answer"])
        h2h=self.chat.ask(
            "What about Arsenal and Liverpool head-to-head in 2023/24?",
            thread_id="historical-detail")
        self.assertEqual(h2h["route"],"verified_full_season",h2h["trace"])
        self.assertTrue(h2h["complete"],h2h["trace"])
        self.assertIn("exactly two league meetings",h2h["answer"])


if __name__ == "__main__":
    unittest.main()
