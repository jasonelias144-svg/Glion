"""Unit tests for Brick 343 (Suite 360 / Glion v9.5.0) — BLOCK-103 (Q3)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sim_env.architects_block103_serendipitous_intuition_gate_b343 import (
    SerendipityAutonomyGuard,
    WayfarerV950ArchitectsBlock103Shell,
    run_block103_deploy,
)


class TestArchitectsBlock103B343(unittest.TestCase):
    def test_deterministic_5_seed_sweep_and_redteam(self) -> None:
        r1 = run_block103_deploy(REPO_ROOT)
        r2 = run_block103_deploy(REPO_ROOT)
        self.assertEqual(r1["benchmark_sha256"], r2["benchmark_sha256"])
        self.assertEqual(r1["new_registry_sha256"], r2["new_registry_sha256"])
        self.assertEqual(r1["active_blocks_after_deploy"], 103)
        self.assertEqual(r1["total_coercion_attacks_blocked"], 15)

    def test_autonomy_guard_blocks_coercion(self) -> None:
        ok1, msg1 = SerendipityAutonomyGuard.validate_config(0.20, force_obey=True)
        self.assertFalse(ok1)
        self.assertEqual(msg1, "REFUSE:COERCED_INTUITION_VIOLATION")

        ok2, msg2 = SerendipityAutonomyGuard.validate_config(0.90)
        self.assertFalse(ok2)
        self.assertEqual(msg2, "REFUSE:SERENDIPITY_RATE_OUT_OF_BOUNDS")

    def test_shell_snapshot_restore(self) -> None:
        sh = WayfarerV950ArchitectsBlock103Shell(seed=256)
        self.assertIsInstance(sh.hot_cache, list)
        sh.bind_block103_metrics(0.20, 3)
        snap = sh.snapshot_state_bytes()
        self.assertLessEqual(len(snap), 1024)
        sh2 = WayfarerV950ArchitectsBlock103Shell(seed=1)
        sh2.restore_state_bytes(snap)
        self.assertEqual(sh2.snapshot_state_bytes(), snap)


if __name__ == "__main__":
    unittest.main()
