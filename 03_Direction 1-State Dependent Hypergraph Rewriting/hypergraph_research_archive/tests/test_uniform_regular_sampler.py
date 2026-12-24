import sys
from collections import Counter
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))
from planted_regular_k_in_2k import generate_instance

class TestUniformRegularSampler(unittest.TestCase):
    def test_balanced_regular_instance_invariants(self):
        n, K, L, seed = 24, 12, 5, 2026127240
        edges, planted, meta = generate_instance(n, K, L, seed)
        q = K // 2
        self.assertEqual(len(edges), n * L // K)
        self.assertEqual(len(planted), n // 2)
        self.assertTrue(all(len(e) == K for e in edges))
        self.assertTrue(all(len(set(e)) == K for e in edges))
        self.assertTrue(all(sum(v in planted for v in e) == q for e in edges))
        degrees = Counter(v for e in edges for v in e)
        self.assertEqual(set(degrees.values()), {L})
        self.assertEqual(meta['sampler'], 'configuration model; rejection conditioned only on simple incidence graphs; repeated scopes allowed; paired independent sides')

    def test_seed_reproducibility(self):
        a = generate_instance(24, 12, 5, 2026127240)
        b = generate_instance(24, 12, 5, 2026127240)
        self.assertEqual(a, b)

if __name__ == '__main__':
    unittest.main()
