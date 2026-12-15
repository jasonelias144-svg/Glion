"""Unit tests for Brick 128: MultiDocArchiveSpiralEngine."""

from __future__ import annotations

import unittest

from model_avatar import EXCAVATED_LRL_INVARIANTS, MultiDocArchiveSpiralEngine


class TestMultiDocArchiveSpiralEngine(unittest.TestCase):
    def test_lrl_invariants_catalog(self) -> None:
        self.assertEqual(len(EXCAVATED_LRL_INVARIANTS), 6)
        self.assertTrue(any("EffectivePathToCorrection" in t for _, t, _ in EXCAVATED_LRL_INVARIANTS))

    def test_cumulative_spiral_portable_fallback(self) -> None:
        engine = MultiDocArchiveSpiralEngine()
        try:
            rep = engine.run_archive_spiral_session(
                codex_path="/nonexistent/codex.txt",
                lrl_path="/nonexistent/lrl.txt",
                session_id="test_brick128_fallback",
            )
        finally:
            engine.close()

        self.assertFalse(rep.used_real_files)
        self.assertEqual(rep.documents_ingested, 2)
        self.assertGreater(rep.vocab_after_doc2, rep.vocab_after_doc1)
        self.assertGreater(rep.bigrams_after_doc2, rep.bigrams_after_doc1)
        self.assertGreater(rep.trigrams_after_doc2, rep.trigrams_after_doc1)
        self.assertEqual(rep.taxonomy_nodes_before, 25)
        self.assertEqual(rep.taxonomy_nodes_after, 27)
        self.assertGreaterEqual(rep.codex_retention_ratio, 0.90)
        self.assertGreaterEqual(rep.utility_u_spiral, 0.92)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.zoom_both_shelves_verified)
        self.assertEqual(rep.spiral_ethics_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
