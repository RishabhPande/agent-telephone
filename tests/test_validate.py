"""validate.py must not pass results it has not really checked."""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import validate


def run(cells):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "results.json")
        with open(path, "w") as fh:
            json.dump({"experiment_1": {"cells": cells}}, fh)
        with mock.patch.object(validate, "RESULTS", path), contextlib.redirect_stdout(io.StringIO()):
            return validate.main()


def cell(estimate, exact):
    return {"c": {"reliability": estimate, "analytic": exact, "n": 20000}}


class ValidateResults(unittest.TestCase):
    def test_wrong_estimate_of_a_certain_outcome_fails(self):
        self.assertEqual(run(cell(0.5, 1.0)), 1)
        self.assertEqual(run(cell(0.2, 0.0)), 1)
        self.assertEqual(run(cell(1.0, 1.0)), 0)

    def test_nan_and_empty_results_fail(self):
        self.assertEqual(run(cell(float("nan"), 0.5)), 1)
        self.assertEqual(run({}), 1)


if __name__ == "__main__":
    unittest.main()
