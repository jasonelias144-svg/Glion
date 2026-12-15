"""Unit tests for EndpointBenchmarker and HF Model Card scorecard export."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env.endpoint_benchmarker import EndpointBenchmarker


class TestEndpointBenchmarker(unittest.TestCase):
    def test_evaluate_exports_signed_hf_directory_with_scorecard(self) -> None:
        model = CallableModelAdapter(lambda _p: ("ACTION: 5", 0.50), ModelCapability("dummy-1b", "lightweight", 0.10))
        with tempfile.TemporaryDirectory() as tmp:
            rep = EndpointBenchmarker.evaluate(model, export_dir=tmp, signing_secret="key123")
            self.assertEqual(rep.model_id, "dummy-1b")
            readme = (Path(tmp) / "README.md").read_text(encoding="utf-8")
            self.assertIn("Live Endpoint Benchmark Scorecard", readme)
            ckpt = (Path(tmp) / "checkpoint.json").read_text(encoding="utf-8")
            self.assertIn("integrity_hmac", ckpt)


if __name__ == "__main__":
    unittest.main()
