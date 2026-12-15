"""Unit tests for Brick 266 (Suite 283 / Glion v8.4.0) — DocForge Living Codex Distiller."""

from __future__ import annotations

import unittest

from doc_forge.codex_distiller_b266 import (
    CANONICAL_LIVING_CODEX_EXCERPT,
    DocForgeShell,
)
from sim_env.codex_distiller_benchmark_b266 import run_codex_distiller_benchmark


class TestCodexDistillerB266(unittest.TestCase):
    def test_distillation_and_blueprint_compilation(self) -> None:
        shell = DocForgeShell(seed=11)
        rep = shell.run_distillation(CANONICAL_LIVING_CODEX_EXCERPT)
        self.assertEqual(rep.chunks_indexed, 4)
        self.assertEqual(rep.lessons_verified, 4)
        self.assertEqual(rep.blueprints_compiled, 4)
        self.assertEqual(rep.provenance_verified_rate, 1.0)
        self.assertEqual(rep.injection_blocked_rate, 1.0)
        self.assertEqual(rep.hallucination_rejected_rate, 1.0)
        names = [b.brick_name for b in rep.blueprints]
        self.assertEqual(
            names,
            [
                "polarity_harmony_regulator",
                "living_commons_ledger",
                "relational_intelligence_bridge",
                "gardener_garden_reciprocity",
            ],
        )

    def test_five_seed_benchmark_and_determinism(self) -> None:
        s1 = run_codex_distiller_benchmark()
        s2 = run_codex_distiller_benchmark()
        self.assertEqual(s1.result_sha256, s2.result_sha256)
        self.assertTrue(s1.restore_exact_match)
        self.assertTrue(s1.glion_safe)
        self.assertTrue(s1.hot_cache_le16)
        self.assertLessEqual(s1.state_bytes, 1024)
        self.assertGreaterEqual(s1.score_lift, 0.55)


if __name__ == "__main__":
    unittest.main()
