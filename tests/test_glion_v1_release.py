"""Unit tests for Glion 1.0.0 production polish and turnkey HF Space bundle."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import GlionReleasePackager
from verify_glion_release_packager import _full_glion_frontier
from verify_pareto_leaderboard import _slm_fn


class TestGlionV1Release(unittest.TestCase):
    def test_turnkey_glion_v1_hf_bundle(self) -> None:
        slm = CallableModelAdapter(_slm_fn, ModelCapability("slm-4b", "lightweight", 0.08))
        frontier = CallableModelAdapter(_full_glion_frontier, ModelCapability("frontier-70b", "frontier", 0.55))

        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "glion_v1"
            summary = GlionReleasePackager.build_release(
                out_dir,
                slm_model=slm,
                frontier_model=frontier,
                model_name="Glion",
                signing_secret="v1_hmac",
                include_endurance=True,
                bundle_source=True,
            )
            self.assertEqual(summary.endurance_ticks, 120)
            self.assertTrue(summary.endurance_all_passed)
            ok, detail = GlionReleasePackager.verify_release(out_dir, signing_secret="v1_hmac")
            self.assertTrue(ok)
            self.assertEqual(detail, "release_integrity_verified")
            for pkg in GlionReleasePackager.PACKAGE_DIRS:
                self.assertTrue((out_dir / pkg / "__init__.py").exists())


if __name__ == "__main__":
    unittest.main()
