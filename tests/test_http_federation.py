"""Unit tests for HttpProviderPresets, ResilientHttpAdapter, and live HTTP FederatedCoordinator failover."""

from __future__ import annotations

import unittest

from fractal_chem import EpistemicStatus, HttpProviderPresets
from sim_env import DevelopmentalOrganism, FederatedCoordinator, MockHttpModelServer, OrganismConfig


class TestHttpFederation(unittest.TestCase):
    def setUp(self) -> None:
        self.srv_a = MockHttpModelServer("srv_a")
        self.srv_b = MockHttpModelServer("srv_b")
        self.url_a = self.srv_a.start()
        self.url_b = self.srv_b.start()

    def tearDown(self) -> None:
        self.srv_a.stop()
        self.srv_b.stop()

    def test_ollama_and_openai_presets_transmit_chemical_context(self) -> None:
        ollama = HttpProviderPresets.ollama("qwen3:4b", base_url=self.url_a)
        out_o = ollama.infer("hello", context={"domain": "math", "NE": 0.40, "ACh": 0.30, "ADO": 0.10})
        self.assertGreater(out_o.confidence, 0.80)
        self.assertIn("NE=0.40", self.srv_a.requests_log[-1]["body"]["prompt"])

        vllm = HttpProviderPresets.openai_compatible("xl-70b", base_url=f"{self.url_b}/v1")
        out_v = vllm.infer("prove", context={"domain": "math", "NE": 1.20, "ACh": 1.10, "ADO": 0.05})
        self.assertGreater(out_v.confidence, 0.80)
        self.assertIn("NE=1.20", self.srv_b.requests_log[-1]["body"]["messages"][0]["content"])

    def test_resilient_http_adapter_catches_503_and_triggers_federated_failover(self) -> None:
        a1 = DevelopmentalOrganism(domains=["math"], config=OrganismConfig())
        a2 = DevelopmentalOrganism(domains=["math"], config=OrganismConfig())
        a1.register_specialist("primary_slm", HttpProviderPresets.ollama("qwen3:4b", base_url=self.url_a))
        a2.register_specialist("backup_vllm", HttpProviderPresets.openai_compatible("backup", base_url=f"{self.url_b}/v1"))

        fed = FederatedCoordinator()
        fed.register_agent("a1", a1, {"math": ["primary_slm"]})
        fed.register_agent("a2", a2, {"math": ["backup_vllm"]})
        fed.connect_agents("a1", "a2", conductance=0.70)

        self.srv_a.fail_503 = True
        res = fed.dispatch("a1", tick=0, domain="math", query="failover_test")
        self.assertTrue(res.delegated)
        self.assertEqual(res.executing_agent_id, "a2")
        self.assertEqual(res.status, EpistemicStatus.OK)


if __name__ == "__main__":
    unittest.main()
