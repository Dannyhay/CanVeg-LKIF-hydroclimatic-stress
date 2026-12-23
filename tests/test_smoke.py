"""Smoke tests (<1 min). Run: python -m unittest discover -s tests -v"""
import os, sys, json, hashlib, unittest, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'reproducibility')); sys.path.insert(0, os.path.join(ROOT, 'information_flow'))
import audit_lib as L
import lkif as orig


class TestLKIF(unittest.TestCase):
    def test_known_linear_system(self):
        """x1 -> x2 only: flow 1->2 clearly non-zero, 2->1 and 3->2 near zero."""
        rng = np.random.default_rng(1); n = 20000; x = np.zeros((n, 3))
        for t in range(n - 1):
            x[t + 1, 0] = 0.6 * x[t, 0] + rng.normal()
            x[t + 1, 1] = 0.5 * x[t, 1] + 0.4 * x[t, 0] + rng.normal()
            x[t + 1, 2] = 0.7 * x[t, 2] + rng.normal()
        T, tau, *_ = L.lkif([x])
        self.assertGreater(abs(T[1, 0]), 20 * abs(T[0, 1]))
        self.assertLess(abs(T[1, 2]), 0.01)

    def test_independent_matches_original(self):
        rng = np.random.default_rng(3); X = rng.normal(size=(500, 5)).cumsum(0) * 0.1 + rng.normal(size=(500, 5))
        blocks = [X[:250], X[250:]]
        To, tauo = orig.lkif_pooled(blocks)      # original: To[j, i] = flow j -> i
        Ti, taui, *_ = L.lkif(blocks)            # audit:    Ti[i, j] = flow j -> i
        np.testing.assert_allclose(tauo.T, taui, atol=1e-12)


class TestDerivedTables(unittest.TestCase):
    def test_independent_extraction_equals_original_tables(self):
        import pandas as pd
        for s in L.SITES:
            a = pd.read_csv(os.path.join(ROOT, 'data/derived', f'audit_midday_{s}.csv'), index_col=0, parse_dates=True)
            b = pd.read_csv(os.path.join(ROOT, 'data/derived', f'midday_{s}.csv'), index_col=0, parse_dates=True)
            cols = [c for c in b.columns if c in a.columns]
            self.assertEqual(len(a), len(b))
            self.assertLess(float(np.nanmax(np.abs(a[cols].values - b[cols].values))), 1e-8, s)


class TestHeadlineClaims(unittest.TestCase):
    def test_daily_claims_quick(self):
        out = os.path.join(ROOT, 'reproducibility', 'audit_outputs', 'smoke')
        subprocess.run([sys.executable, os.path.join(ROOT, 'reproducibility', 'audit_daily_claims.py'),
                        os.path.join(ROOT, 'data/derived'), out, '--quick'], check=True, capture_output=True)
        c = json.load(open(os.path.join(out, 'daily_claims.json')))
        self.assertAlmostEqual(c['rho_signed_tauSM_vs_SSM_raw'], 0.846, places=3)
        self.assertAlmostEqual(c['rho_signed_tauSM_vs_SSM_anom'], 0.950, places=3)
        self.assertEqual(c['dominance_correct_of_15'], 13)
        self.assertEqual(c['significant_reverse_flows_raw_of_15'], 7)
        self.assertAlmostEqual(c['US-MMS_R_hiVPD_gain_umol'], 1.987, places=2)


if __name__ == '__main__':
    unittest.main()
