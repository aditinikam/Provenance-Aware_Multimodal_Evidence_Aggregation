import unittest

from provenance_pilot.core import Evidence, Registry
from scripts.deterministic_baseline import estimate


class DeterministicBaselineTests(unittest.TestCase):
    def setUp(self):
        self.registry = Registry()
        self.registry.add(Evidence("sensor-a", ("sensor-a",), (), "acquire", "image"))
        self.registry.derive("copy-a", ("sensor-a",), "copy", "image")
        self.registry.add(Evidence("sensor-b", ("sensor-b",), (), "acquire", "image"))
        self.workers = {
            "first": {"evidence_id": "sensor-a", "observation": 1, "status": "ok"},
            "copy": {"evidence_id": "copy-a", "observation": 1, "status": "ok"},
            "independent": {"evidence_id": "sensor-b", "observation": 1, "status": "ok"},
        }

    def test_copy_does_not_create_independent_support(self):
        probability, status = estimate(["sensor-a", "copy-a"], ["first", "copy"], self.workers, self.registry, .5, .75)
        self.assertEqual((probability, status), (.75, "ok"))
        probability, status = estimate(["sensor-a", "sensor-b"], ["first", "independent"], self.workers, self.registry, .5, .75)
        self.assertEqual((probability, status), (.9, "ok"))

    def test_conflict_and_unknown_ancestry_abstain(self):
        workers = dict(self.workers)
        workers["copy"] = {"evidence_id": "copy-a", "observation": 0, "status": "ok"}
        self.assertEqual(estimate(["sensor-a", "copy-a"], ["first", "copy"], workers, self.registry, .5, .75)[1],
                         "abstain: conflicting interpretations")
        self.assertTrue(estimate(["missing"], ["first"], workers, self.registry, .5, .75)[1].startswith("abstain:"))

    def test_missing_worker_does_not_use_oracle(self):
        probability, status = estimate(["sensor-a"], ["missing"], self.workers, self.registry, .5, .75)
        self.assertIsNone(probability)
        self.assertEqual(status, "failure: missing or mismatched worker report")


if __name__ == "__main__":
    unittest.main()
