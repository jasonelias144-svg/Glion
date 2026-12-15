"""Unit tests for Glion GrowthTelemetryTracker and /growth ControlPlaneServer endpoint."""

from __future__ import annotations

import json
import tempfile
import unittest
import urllib.request
from pathlib import Path

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import (
    ControlPlaneServer,
    DevelopmentalOrganism,
    GrowthTelemetryTracker,
    OrganismConfig,
)
from sim_env.cli_runner import ArenaCliRunner


class TestGrowthTelemetryTracker(unittest.TestCase):
    def test_growth_regimes_ledger_and_endpoint(self) -> None:
        org = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
        org.register_specialist("s0", CallableModelAdapter(lambda _p: ("ACTION: 1", 0.9), ModelCapability("s0", "lightweight", 0.08)))

        s0 = GrowthTelemetryTracker.capture(org, "1.0.0", "base", 0.60, 0.12, 0.05, 0.0, 4)
        org.register_specialist("s1", CallableModelAdapter(lambda _p: ("ACTION: 2", 0.9), ModelCapability("s1", "midweight", 0.22)))
        s1 = GrowthTelemetryTracker.capture(org, "1.1.0", "expand", 1.00, 0.45, 0.02, 0.0, 3, 2, 1)
        org.plan_cache["k1"] = "v1"
        s2 = GrowthTelemetryTracker.capture(org, "1.1.0", "myelinate", 1.00, 0.22, 0.01, 0.0, 1, 2, 1)
        org.register_specialist("dup", CallableModelAdapter(lambda _p: ("ACTION: x", 0.5), ModelCapability("dup", "midweight", 0.30)))
        s3 = GrowthTelemetryTracker.capture(org, "1.1.0", "bloat", 1.00, 0.38, 0.03, 0.0, 2, 4, 1)

        self.assertEqual(GrowthTelemetryTracker.classify_regime(s0, s1), "EXPLORATION_EXPANSION")
        self.assertEqual(GrowthTelemetryTracker.classify_regime(s1, s2), "HEALTHY_MYELINATION")
        self.assertEqual(GrowthTelemetryTracker.classify_regime(s2, s3), "BLOAT_WARNING")

        with tempfile.TemporaryDirectory() as tmp:
            lp = Path(tmp) / "ledger.jsonl"
            GrowthTelemetryTracker.append_ledger(lp, s0)
            GrowthTelemetryTracker.append_ledger(lp, s2)
            self.assertEqual(GrowthTelemetryTracker.load_ledger(lp), [s0, s2])

        srv = ControlPlaneServer(ArenaCliRunner.build_default_bridge(), host="127.0.0.1", port=0, growth_snapshots=[s0, s2])
        url = srv.start()
        try:
            with urllib.request.urlopen(f"{url}/growth", timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(len(data["snapshots"]), 2)
        finally:
            srv.stop()


if __name__ == "__main__":
    unittest.main()
