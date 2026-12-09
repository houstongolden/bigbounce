"""Regression checks for the independent baseline closure and consumer layout."""
import unittest

from make_baseline import check_baseline
from verify_banks import GRID


class BaselineTests(unittest.TestCase):
    def setUp(self):
        self.manual = [1.0 + index for index in range(9)]
        self.modes = [11] * 9
        self.alpha = [0.5, 0.7]
        self.native = {
            "mode_counts": self.modes.copy(), "k": GRID.copy(),
            "raw_real": [self.manual.copy()], "normalization": 2.0,
        }

    def test_stores_manual_cells_with_native_comparison(self):
        self.native["raw_real"][0][-1] += 1e-11
        result = check_baseline(self.native, self.manual, self.modes, GRID, self.alpha)
        self.assertEqual(result["baseline_raw"], self.manual)
        self.assertEqual(result["baseline_peak"], max(self.manual))
        self.assertEqual(result["alpha"], self.alpha)
        self.assertEqual(result["native_normalization"], 2)
        self.assertGreater(result["native_baseline_peak_normalized_error"], 0)
        self.assertLess(result["native_baseline_peak_normalized_error"], 1e-9)

    def test_native_gates_fail_closed(self):
        for key, invalid in (
            ("mode_counts", [12] * 9), ("k", GRID[::-1]),
            ("normalization", 0), ("raw_real", [[0.0] * 9]),
            ("raw_real", [[float("nan")] * 9]), ("raw_real", [[1.01] * 9]),
        ):
            with self.subTest(key=key, invalid=invalid), self.assertRaises(ValueError):
                check_baseline({**self.native, key: invalid}, self.manual, self.modes, GRID, self.alpha)
        with self.assertRaises(ValueError):
            check_baseline(self.native, self.manual, self.modes, GRID, [0, 1])


if __name__ == "__main__":
    unittest.main()
