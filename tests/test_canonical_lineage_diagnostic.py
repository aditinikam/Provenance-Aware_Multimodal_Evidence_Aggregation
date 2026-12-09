import unittest
import json
import tempfile
from pathlib import Path

from scripts.run_canonical_lineage_diagnostic import prepare, run
from scripts.analyze_canonical_lineage import analyze
from scripts.run_provenance_stress import load, selected

ROOT = Path(__file__).resolve().parents[1]


class CanonicalLineageTests(unittest.TestCase):
    def test_one_visible_citation_per_root_with_all_descriptions(self):
        registry, by_call, by_evidence, baseline = load(ROOT / "artifacts/evaluation-100-real")
        reports, _ = selected("b000", "same_root_6", by_call, by_evidence, baseline)
        payload, ids, status = prepare("b000", registry, reports)
        self.assertEqual(status, "ok")
        self.assertEqual(len(payload["reports"]), 1)
        self.assertEqual(len(ids), 1)
        self.assertEqual(payload["reports"][0]["interpretations"], [r["description"] for r in reports])
        self.assertNotIn("evidence_ids", payload["reports"][0])
        reports, _ = selected("b000", "independent_3", by_call, by_evidence, baseline)
        payload, ids, status = prepare("b000", registry, reports)
        self.assertEqual((len(payload["reports"]), len(ids), status), (3, 3, "ok"))
        broken = [{**reports[0], "evidence_id": "missing-evidence"}]
        self.assertEqual(prepare("b000", registry, broken)[2], "abstain: unknown or invalid ancestry")

    def test_fake_run_replays_without_truth_in_requests(self):
        config = json.loads((ROOT / "configs/jetstream-vision.json").read_text())
        config["minimum_request_interval_seconds"] = .001
        calls = []
        def fake(body):
            calls.append(body)
            reports = json.loads(body["messages"][1]["content"])["reports"]
            answer = {"probability": .75, "citations": [r["evidence_id"] for r in reports], "abstain": False}
            return {"http_status": 200, "body": json.dumps({"model": "FAKE_TEST_ONLY",
                "usage": {"prompt_tokens": 50, "completion_tokens": 20},
                "choices": [{"finish_reason": "stop", "message": {"content": json.dumps(answer)}}]})}
        with tempfile.TemporaryDirectory() as tmp:
            first = run(ROOT / "artifacts/evaluation-100-real", config, tmp, 2, 1, transport=fake)
            self.assertEqual(len(first), 6)
            self.assertEqual(first, run(ROOT / "artifacts/evaluation-100-real", config, tmp, 2, 1, replay_only=True))
            analysis = analyze(tmp, ROOT / "artifacts/provenance-stress-20261205-v3-repeat-complete",
                               ROOT / "artifacts/provenance-stress-20261205-v3-main-complete", expected_bases=2)
            self.assertTrue(all(row["base_instances"] == 2 for row in analysis["summary"]))
            with self.assertRaisesRegex(ValueError, "wrong number"):
                analyze(tmp, ROOT / "artifacts/provenance-stress-20261205-v3-repeat-complete",
                        ROOT / "artifacts/provenance-stress-20261205-v3-main-complete", expected_bases=100)
        self.assertEqual(len(calls), 6)
        self.assertTrue(all("oracle_posterior" not in json.dumps(call) and "fixture_reading" not in json.dumps(call)
                            for call in calls))


if __name__ == "__main__":
    unittest.main()
