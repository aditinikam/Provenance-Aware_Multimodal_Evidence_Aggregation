import json
import tempfile
import unittest
from pathlib import Path

from scripts.generate_heldout_glyphs import generate
from scripts.run_natural_vision import run, PROMPT

ROOT = Path(__file__).resolve().parents[1]


class NaturalVisionTests(unittest.TestCase):
    def test_pixels_only_request_and_cached_replay(self):
        config = json.loads((ROOT / "configs/jetstream-vision.json").read_text())
        config["minimum_request_interval_seconds"] = .001
        with tempfile.TemporaryDirectory() as tmp:
            source, output = Path(tmp) / "source", Path(tmp) / "output"
            generate(source, 2)
            calls = []
            def fake(body):
                calls.append(body)
                answer = {"observation": 1, "description": "test-only", "abstain": False}
                return {"http_status": 200, "body": json.dumps({"model": "FAKE_TEST_ONLY",
                    "usage": {"prompt_tokens": 30, "completion_tokens": 15},
                    "choices": [{"finish_reason": "stop", "message": {"content": json.dumps(answer)}}]})}
            first = run(source, config, output, 2, 2, transport=fake)
            self.assertEqual(len(first), 4)
            self.assertEqual(first, run(source, config, output, 2, 2, replay_only=True))
            self.assertEqual(len(calls), 4)
            for call in calls:
                request = json.dumps(call)
                self.assertIn(PROMPT, request)
                self.assertNotIn("expected_observation", request)
                self.assertNotIn("evaluator_labels", request)


if __name__ == "__main__":
    unittest.main()
