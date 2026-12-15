"""Unit tests for Brick 130: SymbioticMemoryRecallEngine."""

from __future__ import annotations

import unittest

from model_avatar import SymbioticMemoryRecallEngine


class TestSymbioticMemoryRecallEngine(unittest.TestCase):
    def test_portable_fallback_symbiotic_reverse_transfer(self) -> None:
        engine = SymbioticMemoryRecallEngine()
        try:
            rep = engine.run_symbiotic_recall_session(
                doc_path="/nonexistent/canonical_method.txt",
                session_id="test_brick130_fallback",
            )
        finally:
            engine.close()

        self.assertFalse(rep.used_real_file)
        self.assertEqual(rep.glion_to_operator_packets, 4)
        self.assertEqual(rep.operator_to_glion_packets, 2)
        self.assertTrue(rep.socket_hmac_verified)
        self.assertEqual(rep.evicted_epoch_recall_rate, 1.0)
        self.assertGreaterEqual(rep.reverse_transfer_uplift_delta, 0.55)
        self.assertGreaterEqual(rep.utility_u_symbiosis, 0.95)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.taxonomy_zoom_to_method_verified)
        self.assertEqual(rep.memory_ethics_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
