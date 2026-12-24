"""Tests for the planted balanced locked-CSP experiment code."""
from __future__ import annotations
import sys
import unittest
from pathlib import Path

CODE = Path(__file__).resolve().parents[1] / "code"
sys.path.insert(0, str(CODE))
from planted_balanced_k2k import generate_instance  # noqa: E402
from gf2_attack import gf2_affine_basis  # noqa: E402


class TestPlantedBalancedK2K(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.n = 48
        cls.edges, cls.planted, cls.successful, cls.rejected = generate_instance(
            cls.n, 12, 6, 120048, 24000
        )

    def test_hyperedge_cardinality_and_planted_balance(self):
        self.assertEqual(len(self.edges), 24)
        self.assertTrue(all(len(e) == 12 for e in self.edges))
        self.assertTrue(all(len(set(e)) == 12 for e in self.edges))
        self.assertTrue(all(sum(v in self.planted for v in e) == 6 for e in self.edges))

    def test_vertex_degree_regular(self):
        degrees = [0] * self.n
        for edge in self.edges:
            for v in edge:
                degrees[v] += 1
        self.assertEqual(degrees, [6] * self.n)

    def test_planted_and_complement_are_solutions(self):
        complement = set(range(self.n)) - self.planted
        for candidate in (self.planted, complement):
            self.assertTrue(all(sum(v in candidate for v in e) == 6 for e in self.edges))

    def test_gf2_rank_and_nullity(self):
        rank, offset, basis = gf2_affine_basis(self.n, self.edges, parity=0)
        self.assertEqual(offset, 0)
        self.assertEqual(rank, 23)
        self.assertEqual(len(basis), 25)
        self.assertEqual(rank + len(basis), self.n)


if __name__ == "__main__":
    unittest.main(verbosity=2)
