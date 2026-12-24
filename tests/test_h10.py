"""Offline integration cases. No secret, network or Git operations."""

import unittest
from datetime import timedelta
from unittest.mock import Mock, patch

from scripts import h10 as h


real_starters = h.starters


class TestH10(unittest.TestCase):
    def setUp(self):
        self.k = h.stamp("2026-12-26T15:00:00Z")
        self.clock = self.k - timedelta(minutes=15)
        self.state = {}
        self.fixtures = [
            dict(
                id=i,
                code=i,
                event=17,
                team_h=1,
                team_a=2,
                kickoff_time=self.k.isoformat(),
                finished=False,
                started=False,
            )
            for i in range(10)
        ]
        self.base = {
            str(i): dict(
                code=i,
                teams=[1, 2],
                eligible=i < 2,
                model=[0.48, 0.3, 0.22],
                market=[0.5, 0.25, 0.25],
                fixed=[0.49, 0.27, 0.24],
                event=str(i),
            )
            for i in range(10)
        }
        self.state["gw17/opening"] = {"fixtures": self.base}
        self.odds = Mock(
            return_value=[
                dict(
                    id=str(i),
                    commence_time=self.k.isoformat(),
                    home_team="a",
                    away_team="b",
                    bookmakers=[
                        dict(
                            markets=[
                                dict(
                                    key="h2h",
                                    outcomes=[
                                        dict(name=x, price=y)
                                        for x, y in zip(("a", "Draw", "b"), (2.2, 3, 3))
                                    ],
                                )
                            ]
                        )
                    ],
                )
                for i in range(2)
            ]
        )

        def save(name, data):
            self.assertNotIn(name, self.state)
            self.state[name] = dict(data, recorded=self.clock.isoformat())

        p = patch.multiple(
            h,
            now=lambda: self.clock,
            read=self.state.get,
            save=save,
            require_key=lambda: "test",
            get=lambda url: self.fixtures,
            odds=self.odds,
            starters=Mock(return_value=[list(range(11)), list(range(11, 22))]),
            features=Mock(return_value=[-2, 0, 0, 0]),
        )
        p.start()
        self.addCleanup(p.stop)

    def tick(self):
        openings, windows, _ = h.schedule(self.fixtures, self.clock)
        self.assertFalse(openings)
        for k, group in windows.items():
            h.window(k, group, self.fixtures, {"teams": []})

    def test_boundary(self):
        self.assertTrue(h.eligible([0.45, 0.25, 0.30]))
        self.assertFalse(h.eligible([0.55, 0.25, 0.20]))
        self.assertFalse(h.eligible([0.44, 0.26, 0.30]))

    def test_empty(self):
        for b in self.base.values():
            b["eligible"] = False
        self.tick()
        self.odds.assert_not_called()
        h.starters.assert_not_called()

    def test_two_matches_one_call(self):
        self.clock -= timedelta(minutes=60)
        self.tick()
        self.odds.assert_not_called()
        self.assertEqual(h.starters.call_count, 2)
        self.clock += timedelta(minutes=60)
        self.tick()
        self.tick()
        self.odds.assert_called_once_with(["0", "1"], "test")
        self.assertEqual(h.starters.call_count, 2)
        for f in self.fixtures:
            f.update(finished=True, team_h_score=2, team_a_score=1)
        _, b, c = h.schedule(self.fixtures, self.k)[2][0]
        s = h.evaluate(b, c)
        self.assertEqual(s["summary"]["H10B"]["covered"], 2)
        self.assertEqual(s["summary"]["H10A"]["fixed"]["correct"], 1)

    def test_at_kickoff(self):
        self.clock = self.k
        self.tick()
        self.odds.assert_not_called()

    def test_late_response(self):
        def delayed(*args):
            self.clock = self.k
            return []

        self.odds.side_effect = delayed
        self.tick()
        self.assertFalse(any(x.endswith("/late") for x in self.state))

    def test_failure_no_duplicate(self):
        self.odds.side_effect = RuntimeError
        with self.assertRaises(RuntimeError):
            self.tick()
        self.tick()
        self.odds.assert_called_once()

    def test_xi_failure(self):
        h.starters.side_effect = ValueError
        self.tick()
        out = self.state["windows/20261226T1500Z/late"]["forecasts"]["0"]
        self.assertIsNone(out["H10B"])
        self.assertAlmostEqual(sum(out["H10A"]), 1)

    def test_reschedule(self):
        self.fixtures[0]["kickoff_time"] = (self.k + timedelta(hours=2)).isoformat()
        self.tick()
        self.odds.assert_called_once_with(["1"], "test")

    def test_no_opening_after_claim(self):
        del self.state["gw17/opening"]
        self.assertEqual(len(h.schedule(self.fixtures, self.clock)[0]), 1)
        self.state["gw17/claim"] = {"phase": "opening"}
        self.tick()
        self.odds.assert_not_called()

    def test_ids(self):
        with (
            patch.object(
                h,
                "get",
                return_value=[
                    {"teamId": i, "lineup": [list(range(11))]} for i in (1, 2)
                ],
            ),
            self.assertRaises(ValueError),
        ):
            real_starters(self.fixtures[0], {1: 1, 2: 2})
