"""Unit tests for Brick 136: VerifiableQuantumCircuitEngine."""

from __future__ import annotations

import unittest

from model_avatar import LATERAL_QUANTUM_BRIDGES, VerifiableQuantumCircuitEngine


class TestVerifiableQuantumCircuitEngine(unittest.TestCase):
    def test_lateral_quantum_bridges_constant(self) -> None:
        self.assertEqual(len(LATERAL_QUANTUM_BRIDGES), 3)

    def test_portable_fallback_quantum_compilation(self) -> None:
        engine = VerifiableQuantumCircuitEngine()
        try:
            rep = engine.run_quantum_compilation_session(
                use_real_files_if_present=False,
                session_id="test_brick136_fallback",
            )
        finally:
            engine.close()

        self.assertFalse(rep.used_real_files)
        self.assertEqual(rep.stage_013_files_cataloged, 1)
        self.assertEqual(rep.unitary_checks_passed, 4)
        self.assertLess(rep.max_unitary_proj_distance, 1e-12)
        self.assertTrue(rep.walsh_hadamard_passed)
        self.assertGreaterEqual(rep.utility_u_quantum, 0.99)
        self.assertEqual(rep.lateral_bridges_wired, 3)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.taxonomy_zoom_to_quantum_verified)
        self.assertEqual(rep.quantum_ethics_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
