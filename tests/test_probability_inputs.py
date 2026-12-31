"""Out-of-range rates must fail loudly instead of returning a "reliability"."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import agent_telephone as at  # noqa: E402

BAD = (5, -0.1, 1.01, float("nan"))


class ProbabilityInputTests(unittest.TestCase):
    def test_every_public_estimate_rejects_bad_rates(self):
        calls = {
            "chain": lambda v: at.chain_reliability(3, v, 10, 1),
            "ensemble": lambda v: at.ensemble_reliability(3, v, 3, 10, 1),
            "exact_chain": lambda v: at.exact_chain_reliability(3, v),
            "exact_verifier": lambda v: at.exact_verifier_reliability(3, 0.1, q=v),
            "exact_mixed": lambda v: at.exact_mixed_reliability([0.1, v]),
            "exact_ensemble": lambda v: at.exact_ensemble_reliability(v, 3),
            "general": lambda v: at.chain_reliability_general([0.1], 10, 1, q_detect=v),
        }
        for name, call in calls.items():
            for bad in BAD:
                with self.subTest(name=name, bad=bad), self.assertRaises(ValueError):
                    call(bad)

    def test_endpoints_are_still_allowed(self):
        self.assertEqual(at.exact_chain_reliability(3, 0), 1.0)
        self.assertEqual(at.chain_reliability(3, 1.0, 10, 1)["reliability"], 0.0)


if __name__ == "__main__":
    unittest.main()
