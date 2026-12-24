"""Unit tests for the exact toy model and its vectorized implementation."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

CODE = Path(__file__).resolve().parents[1] / "code"
sys.path.insert(0, str(CODE))
from model import (  # noqa: E402
    bit_mask,
    dynamic_step_scalar,
    dynamic_step_vector,
    exhaustive_abc,
    full_transition_injectivity,
    rotate_left_bits,
    rotate_right_bits,
)


class TestToyModel(unittest.TestCase):
    def test_bit_mask(self):
        self.assertEqual(bit_mask(1), 1)
        self.assertEqual(bit_mask(5), 31)
        with self.assertRaises(ValueError):
            bit_mask(0)

    def test_rotations_match_scalar_definition(self):
        for n in range(1, 7):
            vals = np.arange(1 << n, dtype=np.uint64)
            left = rotate_left_bits(vals, n)
            right = rotate_right_bits(vals, n)
            for x in range(1 << n):
                expected_left = sum(((x >> ((i - 1) % n)) & 1) << i for i in range(n))
                expected_right = sum(((x >> ((i + 1) % n)) & 1) << i for i in range(n))
                self.assertEqual(int(left[x]), expected_left)
                self.assertEqual(int(right[x]), expected_right)

    def test_vector_step_matches_scalar_step_exhaustively(self):
        for n in range(1, 6):
            states = 1 << (2 * n)
            packed = np.arange(states, dtype=np.uint64)
            mask = np.uint64(bit_mask(n))
            xs = packed & mask
            gs = (packed >> np.uint64(n)) & mask
            x_vec, g_vec = dynamic_step_vector(xs, gs, n)
            for packed_state in range(states):
                x = packed_state & bit_mask(n)
                g = (packed_state >> n) & bit_mask(n)
                expected_x, expected_g = dynamic_step_scalar(x, g, n)
                self.assertEqual(int(x_vec[packed_state]), expected_x)
                self.assertEqual(int(g_vec[packed_state]), expected_g)

    def test_small_exhaustive_result_is_stable(self):
        result = exhaustive_abc(5, rounds=5)
        self.assertEqual(result["A"].distinct_outputs, 21)
        self.assertEqual(result["B"].distinct_outputs, 11)
        self.assertEqual(result["C"].distinct_outputs, 6)
        self.assertEqual(result["C"].max_preimage_multiplicity, 7)

    def test_full_dynamic_transition_is_noninjective_at_n_4(self):
        total, distinct, max_fibre = full_transition_injectivity(4)
        self.assertEqual(total, 256)
        self.assertEqual(distinct, 116)
        self.assertEqual(max_fibre, 8)
        self.assertLess(distinct, total)


if __name__ == "__main__":
    unittest.main(verbosity=2)
