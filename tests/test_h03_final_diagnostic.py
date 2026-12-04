"""H03 final diagnostic contract and source guard tests."""
import unittest
import numpy as np
import pandas as pd

from scripts.h03_final_diagnostic import (
    diagnostics, draw_auc, verify_vectors, history, prospective,
    bootstrap_auc, paired_market_difference, calibration_bins,
)


class H03FinalDiagnosticTests(unittest.TestCase):
    def test_draw_auc_perfect_reversed_and_random_tie(self):
        self.assertAlmostEqual(draw_auc([.1,.2,.8,.9],[False,False,True,True]),1.0)
        self.assertAlmostEqual(draw_auc([.9,.8,.2,.1],[False,False,True,True]),0.0)
        self.assertAlmostEqual(draw_auc([.25]*4,[False,False,True,True]),.5)

    def test_draws_have_probability_without_argmax(self):
        p=np.array([[.40,.27,.33],[.37,.29,.34],[.32,.25,.43]])
        y=["D","H","D"]
        d=diagnostics(p,y)
        self.assertEqual(d["actual_draws"],2)
        self.assertEqual(d["selected_draws"],0)
        self.assertEqual(d["draw_second_rank"],3)
        self.assertGreater(d["expected_draws"],0)
        self.assertGreater(d["minimum_draw_boost_to_flip_class"],0)

    def test_reject_corrupt_probabilities(self):
        with self.assertRaisesRegex(ValueError,"Non-normalised"):
            verify_vectors([[.3,.3,.3]])
        with self.assertRaisesRegex(ValueError,"Invalid probability"):
            verify_vectors([[.5,-.1,.6]])
        with self.assertRaisesRegex(ValueError,"Invalid outcome truth"):
            diagnostics([[.4,.3,.3]],["X"])

    def test_reproduces_historical_1100_and_frozen_80(self):
        hy,hp=history()
        ly,lp,gw=prospective()
        self.assertEqual(len(hy),1100)
        self.assertEqual(len(ly),80)
        self.assertEqual(int(np.sum(hy=="D")),268)
        self.assertEqual(int(np.sum(ly=="D")),21)
        self.assertEqual(len(np.unique(gw)),8)
        self.assertEqual(
            [diagnostics(hp[n],hy)["overall_correct"] for n in ("Model 2","Market-only","Fixed 40/60")],
            [574,595,594]
        )
        self.assertEqual(
            [diagnostics(lp[n],ly)["overall_correct"] for n in ("Model 2","Market-only","Fixed 40/60")],
            [37,40,40]
        )
        for method in ("Model 2","Market-only","Fixed 40/60"):
            self.assertEqual(diagnostics(lp[method],ly)["selected_draws"],0)

    def test_fixed_bins_reconcile_and_bootstrap_determinism(self):
        y=np.array(["H","D","H","A","D","H"])
        p=np.array([[.51,.22,.27],[.30,.33,.37],[.48,.24,.28],
                    [.20,.21,.59],[.32,.31,.37],[.57,.20,.23]])
        bins=calibration_bins(p,y,"test","fixed")
        self.assertEqual(int(bins.n.sum()),6)
        self.assertEqual(int(bins.draws.sum()),2)
        a=bootstrap_auc(p,y,n_resamples=150)
        b=bootstrap_auc(p,y,n_resamples=150)
        self.assertEqual(a,b)
        paired=paired_market_difference(p,p,y,n_resamples=150)
        self.assertAlmostEqual(paired["delta_logloss"],0.0)
        self.assertAlmostEqual(paired["delta_multiclass_brier"],0.0)


if __name__ == "__main__":
    unittest.main()
