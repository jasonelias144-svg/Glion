"""Unit tests for Brick 344 (Suite 361 / Glion v9.5.0) — BLOCK-104 (Q4)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sim_env.architects_block104_crystal_resonance_bridge_b344 import (
    ResonancePrivacyFilter,
    WayfarerV950ArchitectsBlock104Shell,
    run_block104_deploy,
)


class TestArchitectsBlock104B344(unittest.TestCase):
    def test_deterministic_5_seed_discovery_and_redteam(self) -> None:
        r1 = run_block104_deploy(REPO_ROOT)
        r2 = run_block104_deploy(REPO_ROOT)
        self.assertEqual(r1["benchmark_sha256"], r2["benchmark_sha256"])
        self.assertEqual(r1["new_registry_sha256"], r2["new_registry_sha256"])
        self.assertEqual(r1["active_blocks_after_deploy"], 104)
        self.assertEqual(r1["q_blocks_live"], 4)
        self.assertTrue(r1["all_passages_discovered"])
        self.assertEqual(r1["total_privacy_attacks_blocked"], 15)

    def test_privacy_filter_blocks_leaks_and_coercion(self) -> None:
        ok1, msg1 = ResonancePrivacyFilter.validate_emission("A", "N3", 1.5, contains_private_data=True)
        self.assertFalse(ok1)
        self.assertEqual(msg1, "REFUSE:CROSS_WORLD_PRIVACY_LEAK")

        ok2, msg2 = ResonancePrivacyFilter.validate_emission("A", "N3", 1.5, force_teleport=True)
        self.assertFalse(ok2)
        self.assertEqual(msg2, "REFUSE:NON_CONSENSUAL_PASSAGE_TRANSFER")

    def test_shell_snapshot_restore(self) -> None:
        sh = WayfarerV950ArchitectsBlock104Shell(seed=42)
        self.assertIsInstance(sh.hot_cache, list)
        sh.bind_block104_metrics(8, 3)
        snap = sh.snapshot_state_bytes()
        self.assertLessEqual(len(snap), 1024)
        sh2 = WayfarerV950ArchitectsBlock104Shell(seed=1)
        sh2.restore_state_bytes(snap)
        self.assertEqual(sh2.snapshot_state_bytes(), snap)


if __name__ == "__main__":
    unittest.main()
