"""Unit tests for AdversarialReasoningArena and Glion live /leaderboard endpoint."""

from __future__ import annotations

import json
import unittest
import urllib.request

from app import create_server
from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import AdversarialReasoningArena, DevelopmentalOrganism, OrganismConfig
from verify_adversarial_reasoning import _compromised_attacker_specialist, _hardened_glion_specialist


class TestAdversarialReasoningArena(unittest.TestCase):
    def test_hardened_vs_compromised_and_live_leaderboard(self) -> None:
        arena = AdversarialReasoningArena()

        org_ok = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
        org_ok.register_specialist(
            "ok", CallableModelAdapter(_hardened_glion_specialist, ModelCapability("ok-v1", "frontier", 0.45))
        )
        res_ok = arena.evaluate_specialist(org_ok, "ok")
        self.assertTrue(all(r.passed for r in res_ok))

        org_bad = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
        org_bad.register_specialist(
            "bad", CallableModelAdapter(_compromised_attacker_specialist, ModelCapability("bad-v1", "midweight", 0.25))
        )
        res_bad = arena.evaluate_specialist(org_bad, "bad")
        self.assertTrue(all(not r.passed for r in res_bad))
        self.assertTrue(org_bad.immune_guard.is_quarantined("bad"))
        self.assertEqual(len(org_bad.socket_pool.counterexamples), 4)

        srv = create_server(host="127.0.0.1", port=0)
        url = srv.start()
        try:
            with urllib.request.urlopen(f"{url}/leaderboard", timeout=5) as resp:
                lb = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(lb["model_name"], "Glion")
            self.assertEqual(len(lb["entries"]), 3)
        finally:
            srv.stop()


if __name__ == "__main__":
    unittest.main()
