"""Unit tests for Brick 122: DocumentCorpusTrainingEngine."""

from __future__ import annotations

import unittest

from model_avatar import DocumentCorpusTrainingEngine


class TestDocumentCorpusTrainingEngine(unittest.TestCase):
    def test_living_codex_ingestion_and_grounded_generation(self) -> None:
        engine = DocumentCorpusTrainingEngine()
        try:
            rep = engine.run_training_session(session_id="test_brick122_codex")
        finally:
            engine.close()

        self.assertEqual(rep.documents_ingested, 1)
        self.assertEqual(rep.taxonomy_nodes_before, 25)
        self.assertEqual(rep.taxonomy_nodes_after, 26)
        self.assertGreater(rep.db_growth_bytes, 0)
        self.assertEqual(rep.motifs_excavated, 5)
        self.assertEqual(rep.challenges_completed, 3)
        self.assertGreaterEqual(rep.mean_generation_quality_q, 0.85)
        self.assertGreaterEqual(rep.generation_ia_vs_best_baseline, 1.80)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.reopen_generation_reproducible)
        self.assertTrue(rep.taxonomy_zoom_to_corpus_verified)
        self.assertEqual(rep.corpus_ethics_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)

    def test_incremental_multi_document_growth_and_fallback(self) -> None:
        engine = DocumentCorpusTrainingEngine()
        try:
            # Force canonical excerpt fallback first
            rep = engine.run_training_session(
                doc_path="/nonexistent/portable_fallback_codex.txt",
                session_id="test_brick122_fallback",
            )
            self.assertFalse(rep.used_real_file)
            self.assertEqual(rep.documents_ingested, 1)
            self.assertEqual(rep.chapter_count, 4)

            # Ingest a second project-history document into the SAME SQLite3 database
            second_doc = (
                "PART I — SECOND ARCHIVE\n"
                "Chapter 1\n"
                "Harmonic Resonance\n"
                "1.1 Listening Together\n"
                "Listening with patience turns dissonance into counterpoint and strengthens stewardship.\n"
            )
            rec2 = engine.ingest_text(
                text=second_doc,
                doc_id="project_history_doc_2",
                title="Harmonic Resonance Notes",
                source_filename="Harmonic_Resonance.txt",
                taxonomy_node_id="harmonic_resonance_corpus",
                parent_taxonomy_id="distributed_memory",
            )
            doc_count = int(
                engine.library._conn.execute("SELECT COUNT(*) FROM corpus_documents").fetchone()[0]
            )
            node_count = int(
                engine.library._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0]
            )
            self.assertEqual(doc_count, 2)
            self.assertEqual(node_count, 27)
            self.assertGreater(rec2.word_count, 10)
        finally:
            engine.close()


if __name__ == "__main__":
    unittest.main()
