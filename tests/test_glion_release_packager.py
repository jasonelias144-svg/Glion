"""Unit tests for GlionReleasePackager."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env.glion_release_packager import GlionReleasePackager
from verify_glion_release_packager import _full_glion_frontier
from verify_pareto_leaderboard import _slm_fn


class TestGlionReleasePackager(unittest.TestCase):
    def test_release_build_verify_and_tamper_detection(self) -> None:
        slm = CallableModelAdapter(_slm_fn, ModelCapability("slm-4b", "lightweight", 0.08))
        frontier = CallableModelAdapter(_full_glion_frontier, ModelCapability("frontier-70b", "frontier", 0.55))

        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "glion_rel"
            summary = GlionReleasePackager.build_release(
                out_dir, slm, frontier, model_name="Glion", signing_secret="unit_secret"
            )
            self.assertEqual(summary.hybrid_composite_accuracy, 1.0)
            self.assertEqual(summary.adversarial_passed, 4)

            ok, detail = GlionReleasePackager.verify_release(out_dir, signing_secret="unit_secret")
            self.assertTrue(ok)
            self.assertEqual(detail, "release_integrity_verified")

            (out_dir / "README.md").write_text("tampered", encoding="utf-8")
            ok_t, detail_t = GlionReleasePackager.verify_release(out_dir, signing_secret="unit_secret")
            self.assertFalse(ok_t)
            self.assertEqual(detail_t, "sha256_mismatch:README.md")


if __name__ == "__main__":
    unittest.main()
