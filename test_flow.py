import unittest
from math import dist

from flow import CENTERS, fit, fit_axis, generate, summarize


class FlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.field = fit(steps=16, count=512)

    def test_known_affine_velocity(self):
        v = fit_axis([(x, 3 * x + 1) for x in (-1, 0, 1)], 0)
        self.assertAlmostEqual(v(2), 5)

    def test_seed_reproducibility(self):
        a = generate(self.field, "left", seed=4)
        self.assertEqual(a, generate(self.field, "left", seed=4))
        self.assertNotEqual(a, generate(self.field, "left", seed=5))

    def test_endpoint_and_coverage(self):
        for label, center in CENTERS.items():
            out = summarize(generate(self.field, label, count=512), center)
            self.assertLess(dist(out["mean"], center), 0.2)
            self.assertEqual(out["quadrants"], 4)
            self.assertGreater(out["spread"], 0.1)

    def test_spread_and_coverage_have_separate_centers(self):
        # All points fall into one target quadrant despite their nonzero spread.
        stats = summarize([(1, 1), (3, 1)], (0, 0))
        self.assertEqual(stats["mean"], (2, 1))
        self.assertEqual(stats["spread"], 1)
        self.assertEqual(stats["quadrants"], 1)

    def test_constant_positions(self):
        self.assertEqual(fit_axis([(1, 2), (1, 4)], 0)(10), 2)

    def test_invalid_settings(self):
        with self.assertRaises(ValueError):
            fit(0)
        with self.assertRaises(ValueError):
            generate(self.field, "unknown")
