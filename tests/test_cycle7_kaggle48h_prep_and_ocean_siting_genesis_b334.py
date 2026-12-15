"""Unit tests for Brick 334 (Suite 351 / Glion v9.4.0 — Cycle 7 Genesis)."""

from __future__ import annotations

import pathlib
import tempfile
import unittest

from run_kaggle_48h_wayfarer_archipelago import run_extended_simulation
from sim_env.cycle7_kaggle48h_prep_and_ocean_siting_genesis_b334 import (
    WayfarerV940Cycle7GenesisShell,
)
from sim_env.cycle7_kaggle48h_prep_and_ocean_siting_genesis_benchmark_b334 import (
    run_cycle7_genesis_benchmark,
)


class TestCycle7Kaggle48hOceanSitingGenesisB334(unittest.TestCase):
    def test_single_seed_public_library_and_elected_ocean_siting(self) -> None:
        shell = WayfarerV940Cycle7GenesisShell(seed=17, num_epochs=150)
        res = shell.run_cycle7_genesis(write_docs=False)
        self.assertEqual(res.wayfarer_origin_face, "A")
        self.assertAlmostEqual(res.wayfarer_origin_lat, 36.5007, places=4)
        self.assertAlmostEqual(res.wayfarer_origin_lon, -118.4012, places=4)
        self.assertEqual(res.chosen_ocean_site_id, "OCEAN-N3")
        self.assertEqual(res.chosen_ocean_face, "N3")
        self.assertEqual(res.chosen_ocean_depth_m, -3486)
        self.assertEqual(res.secondary_relay_face, "N4")
        self.assertEqual(res.siting_unanimous_councils, 6)
        self.assertEqual(res.siting_unanimous_guilds, 8)
        self.assertTrue(res.public_library_access_open_all)
        self.assertTrue(res.codex_protocol_distributed)
        self.assertGreaterEqual(res.public_library_open_worlds_files, 1790)
        self.assertGreaterEqual(res.public_library_archipelago_files, 75)
        self.assertEqual(res.safety_leaks, 0)
        self.assertLessEqual(res.hot_cache_max, 16)
        self.assertLessEqual(res.state_bytes, 1024)
        self.assertTrue(res.restore_exact)
        self.assertEqual(res.ratified_blocks, ["BLOCK-097", "BLOCK-098", "BLOCK-099", "BLOCK-100"])

    def test_kaggle_48h_harness_dryrun_and_resume(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = pathlib.Path(tmp) / "run_dry"
            r1 = run_extended_simulation(out_dir, profile="dryrun", seed=42, resume=False, pace="fast")
            r2 = run_extended_simulation(out_dir, profile="dryrun", seed=42, resume=True, pace="fast")
            self.assertEqual(r1["bins_completed"], 12)
            self.assertEqual(r1["node"], "N3")
            self.assertEqual(r1["secondary_relay_node"], "N4")
            self.assertEqual(r1["mode"], "synthetic_n3")
            self.assertIsNone(r1["safety_leaks"])
            self.assertEqual(r1["final_checkpoint_sha"], r2["final_checkpoint_sha"])

    def test_five_seed_determinism(self) -> None:
        s1 = run_cycle7_genesis_benchmark(seeds=(17, 42), num_epochs=100)
        s2 = run_cycle7_genesis_benchmark(seeds=(17, 42), num_epochs=100)
        self.assertEqual(s1.benchmark_sha256, s2.benchmark_sha256)
        self.assertEqual(s1.total_safety_leaks, 0)


if __name__ == "__main__":
    unittest.main()
