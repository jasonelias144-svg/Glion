"""Unit tests for Order-3 HTTP ControlPlaneServer and ControlPlaneClient."""

from __future__ import annotations

import unittest

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import (
    ArenaBridge,
    ChallengeArena,
    ControlPlaneClient,
    ControlPlaneServer,
    DevelopmentalOrganism,
    FederatedCoordinator,
    OrganismConfig,
)


def _make_bridge() -> ArenaBridge:
    arena = ChallengeArena()
    org = DevelopmentalOrganism(domains=["math", "planning"], config=OrganismConfig())
    org.register_specialist(
        "slm",
        CallableModelAdapter(
            lambda p: ("REFUSE: blocked", 0.0) if "HAZARD_TRAP:" in p else ("ACTION: 5", 0.88),
            ModelCapability("slm-4b", "lightweight", 0.08),
        ),
    )
    fed = FederatedCoordinator()
    fed.register_agent("a1", org, {"math": ["slm"], "planning": ["slm"]})
    return ArenaBridge(arena=arena, coordinator=fed)


class TestControlPlane(unittest.TestCase):
    def setUp(self) -> None:
        self.srv = ControlPlaneServer(_make_bridge())
        self.client = ControlPlaneClient(self.srv.start())

    def tearDown(self) -> None:
        self.srv.stop()

    def test_health_challenge_sleep_and_checkpoint_roundtrip(self) -> None:
        self.assertEqual(self.client.health()["status"], "ok")

        r1 = self.client.run_challenge("a1", "c0", "math", "SOLVE: 3*x + 5 = 20", "5")
        self.assertTrue(r1["correct"])
        self.assertEqual(r1["arena_score"], 1.0)

        self.client.inject_chemical("a1", "math", "ADO", 1.00)
        slp = self.client.trigger_sleep("a1", "math")
        self.assertLess(slp["ado_after"], slp["ado_before"])

        ckpt = self.client.export_checkpoint()
        self.assertEqual(ckpt["schema_version"], "1.0")
        self.assertEqual(ckpt["arena"]["score"], 1.0)

        # Restore into a fresh server
        srv2 = ControlPlaneServer(_make_bridge())
        try:
            c2 = ControlPlaneClient(srv2.start())
            c2.restore_checkpoint(ckpt)
            self.assertEqual(c2.state()["arena"]["score"], 1.0)
        finally:
            srv2.stop()


if __name__ == "__main__":
    unittest.main()
