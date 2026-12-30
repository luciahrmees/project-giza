# SPDX-License-Identifier: Apache-2.0
"""Offline checks. Run: python3 -m unittest discover -s experiments/two-corner-levels -p 'test_*.py'"""
import json
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import corners as c


class Levels(unittest.TestCase):
    def setUp(self):
        self.t = c.load()

    def test_shape_and_order(self):
        self.assertEqual(len(self.t["course"]), 203)
        self.assertTrue(np.all(np.diff(self.t["ne_in"]) > 0))
        self.assertTrue(np.all(np.diff(self.t["sw_in"][:201]) > 0))
        self.assertTrue(np.isnan(self.t["sw_in"][201:]).all())

    def test_goyon_matches_his_printed_total(self):
        self.assertAlmostEqual(np.nansum(self.t["goyon_course_cm"]), 13874.5)

    def test_top_course_matches_petries_text(self):
        # Petrie quotes 5407.9 (northeast) and 5409.2 (southwest) for course 201.
        self.assertEqual((self.t["ne_in"][200], self.t["sw_in"][200]), (5407.9, 5409.2))


class Method(unittest.TestCase):
    def test_step_covariance_matches_direct_product(self):
        m, phi = 7, 0.6
        level = np.array([[phi ** abs(i - j) / (1 - phi ** 2) for j in range(m + 1)] for i in range(m + 1)])
        a = np.diff(np.eye(m + 1), axis=0)
        np.testing.assert_allclose(a @ level @ a.T + 0.3 * a @ a.T, c.step_cov(m, phi, 0.3))

    def test_shuffle_keeps_steps_and_pairs(self):
        e = np.arange(11)
        for row in c.shuffled(e, 2, 50, np.random.default_rng(0)):
            self.assertEqual(sorted(row), list(e))
            self.assertGreaterEqual(int(np.sum(np.diff(row) == 1)), 5)

    def test_fit_recovers_a_known_walk(self):
        rng = np.random.default_rng(1)
        e = np.array([np.diff(c.simulate(144, 0.5, 0.3, None, rng)) for _ in range(60)]).T
        step, noise, limit = c.walk_fit(e)
        self.assertAlmostEqual(float(np.median(step)), 0.5, delta=0.06)
        self.assertGreater(float(np.mean(limit >= 0.5)), 0.8)      # nominal 0.95, 60 series

    def test_published_headline(self):
        saved = json.loads((Path(c.__file__).parent / "results.json").read_text())
        t = c.load()
        d = (t["ne_in"] - t["sw_in"])[c.FIRST - 1:c.TOP]
        step, _, limit = c.walk_fit(np.diff(d)[:, None])
        self.assertAlmostEqual(float(step[0]), saved["fit"]["walk_step_in"], places=3)
        self.assertAlmostEqual(float(limit[0]), saved["fit"]["walk_step_upper95_in"], places=3)


if __name__ == "__main__":
    unittest.main()
