import unittest

from math_framework.tolerance import (
    DEFAULT_ABS_TOL,
    DEFAULT_REL_TOL,
    is_close,
    is_less_or_equal,
    is_zero,
)


class TestTolerance(unittest.TestCase):
    def test_default_tolerances(self):
        self.assertEqual(DEFAULT_ABS_TOL, 1e-9)
        self.assertEqual(DEFAULT_REL_TOL, 1e-9)

    def test_is_close_with_exact_and_absolute_tolerance(self):
        self.assertTrue(is_close(1.0, 1.0))
        self.assertTrue(is_close(0.0, DEFAULT_ABS_TOL / 2))
        self.assertFalse(is_close(0.0, DEFAULT_ABS_TOL * 2))

    def test_is_close_with_relative_tolerance(self):
        self.assertTrue(is_close(1e9, 1e9 + 0.5))
        self.assertFalse(is_close(1e9, 1e9 + 2))

    def test_is_close_accepts_tolerance_overrides(self):
        self.assertTrue(is_close(1.0, 1.05, rel_tol=0.0, abs_tol=0.1))
        self.assertFalse(is_close(1.0, 1.05, rel_tol=0.0, abs_tol=0.01))
        self.assertTrue(is_close(100.0, 109.0, rel_tol=0.1, abs_tol=0.0))
        self.assertFalse(is_close(100.0, 112.0, rel_tol=0.1, abs_tol=0.0))

    def test_is_zero_uses_absolute_tolerance(self):
        self.assertTrue(is_zero(0.0))
        self.assertTrue(is_zero(DEFAULT_ABS_TOL / 2))
        self.assertFalse(is_zero(DEFAULT_ABS_TOL * 2))
        self.assertTrue(is_zero(0.05, abs_tol=0.1))
        self.assertFalse(is_zero(0.05, abs_tol=0.01))

    def test_is_less_or_equal_allows_close_rounding(self):
        self.assertTrue(is_less_or_equal(1.0, 2.0))
        self.assertTrue(is_less_or_equal(2.0, 2.0))
        self.assertTrue(is_less_or_equal(2.0 + DEFAULT_ABS_TOL / 2, 2.0))
        self.assertFalse(is_less_or_equal(2.0 + DEFAULT_ABS_TOL * 2, 2.0))

    def test_is_less_or_equal_accepts_tolerance_overrides(self):
        self.assertTrue(
            is_less_or_equal(1.05, 1.0, rel_tol=0.0, abs_tol=0.1)
        )
        self.assertFalse(
            is_less_or_equal(1.05, 1.0, rel_tol=0.0, abs_tol=0.01)
        )


if __name__ == "__main__":
    unittest.main()