import json
import tempfile
import unittest
from pathlib import Path

from scripts.analyze_provenance_stress import analyze
from scripts.run_provenance_stress import CONDITIONS, METHODS


class StressAnalysisTests(unittest.TestCase):
    def test_failures_remain_in_decision_denominators(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            (output / "cache").mkdir()
            rows = {}
            for base in ("b000", "b001"):
                for condition in CONDITIONS:
                    for method in METHODS:
                        fail = base == "b001" and condition == "same_root_6" and method == "lineage_llm"
                        key = f"{base}|{condition}|0|{method}"
                        rows[key] = {"base_id": base, "condition": condition, "replicate": 0,
                            "method": method, "worker_call_ids": [base+condition], "call_id": None,
                            "status": "failure: aggregator_schema" if fail else "ok",
                            "probability": None if fail else .75, "approved": False,
                            "oracle_posterior": .75, "oracle_approved": False, "y": 1,
                            "premature_approval": False,
                            "absolute_oracle_error": None if fail else 0.0,
                            "latency_seconds": None if fail else .5}
            (output / "results.json").write_text(json.dumps(rows))
            result = analyze(output, replicates=20)
            lineage = next(r for r in result["summary"] if r["condition"] == "same_root_6" and r["method"] == "lineage_llm")
            self.assertEqual(lineage["premature_approval_denominator"], 2)
            self.assertEqual(lineage["valid_probabilities"], 1)
            self.assertEqual(lineage["failures"], 1)
            self.assertEqual(len(result["failure_cases"]), 1)
            contrast = next(r for r in result["instruction_minus_lineage"]
                            if r["condition"] == "same_root_6" and r["metric"] == "failure")
            self.assertEqual(contrast["paired_base_instances"], 2)
            self.assertEqual(contrast["paired_replicate_rows"], 2)


if __name__ == "__main__":
    unittest.main()
