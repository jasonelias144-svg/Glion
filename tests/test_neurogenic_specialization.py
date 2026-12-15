"""Unit tests for Glion NeurogenicSpecializationArena."""

from __future__ import annotations

import unittest

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import DevelopmentalOrganism, NeurogenicSpecializationArena, OrganismConfig
from verify_neurogenic_specialization import _mutant_factory, _naive_generalist


class TestNeurogenicSpecializationArena(unittest.TestCase):
    def test_unseen_domain_neurogenesis_apoptosis_and_graduation(self) -> None:
        org = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
        org.register_specialist(
            "gen_slm",
            CallableModelAdapter(_naive_generalist, ModelCapability("slm-4b", "lightweight", 0.08)),
        )
        report = NeurogenicSpecializationArena().run_evolution(org, "gen_slm", _mutant_factory)
        self.assertEqual(report.baseline_passed, 0)
        self.assertEqual(report.reaped_mutants, ["sql_graph_spec_1"])
        self.assertEqual(report.graduated_specialists, ["sql_graph_spec_2"])
        self.assertEqual(report.post_graduation_passed, 4)
        self.assertTrue(org.socket_pool.has_socket("sql_graph_spec_2"))
        self.assertFalse(org.socket_pool.has_socket("sql_graph_spec_1"))


if __name__ == "__main__":
    unittest.main()
