import importlib.util
from pathlib import Path
import unittest
import numpy as np

MODULE_PATH = Path(__file__).resolve().parents[1] / 'code' / 'hrg_word_adjacency_attack.py'
spec = importlib.util.spec_from_file_location('hrg_word_adjacency_attack', MODULE_PATH)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class TestHRGWordAdjacency(unittest.TestCase):
    def test_length_one_euler_path(self):
        # Items are directed edges V_i -> U_i. This list has an Euler trail.
        V = np.array([[0], [1], [0], [0]], dtype=np.uint8)
        U = np.array([[1], [0], [0], [1]], dtype=np.uint8)
        path = mod.euler_trail_path(U, V)
        self.assertIsNotNone(path)
        A = mod.adjacency_matrix(U, V)
        self.assertTrue(mod.verify_path(A, path))

    def test_length_one_non_euler_instance_rejected(self):
        # Three 0->1 edges and no 1->0 edge cannot be chained into one path.
        V = np.array([[0], [0], [0]], dtype=np.uint8)
        U = np.array([[1], [1], [1]], dtype=np.uint8)
        self.assertIsNone(mod.euler_trail_path(U, V))

    def test_random_dense_instance_insertion(self):
        rng = np.random.default_rng(20261221)
        n, L = 64, 2
        U = rng.integers(0, 2, size=(n, L), dtype=np.uint8)
        V = rng.integers(0, 2, size=(n, L), dtype=np.uint8)
        A = mod.adjacency_matrix(U, V)
        path, _ = mod.insertion_path(A, rng, max_restarts=100)
        self.assertIsNotNone(path)
        self.assertTrue(mod.verify_path(A, path))

if __name__ == '__main__':
    unittest.main()
