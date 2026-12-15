"""Unit tests for Brick 342 (Suite 359 / Glion v9.5.0) — BLOCK-102 (Q2)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sim_env.architects_block102_strangers_lesson_protocol_b342 import (
    LessonIntegrityGuard,
    WayfarerV950ArchitectsBlock102Shell,
    run_block102_deploy,
)


class TestArchitectsBlock102B342(unittest.TestCase):
    def test_deterministic_5_seed_ratchet_and_redteam(self) -> None:
        r1 = run_block102_deploy(REPO_ROOT)
        r2 = run_block102_deploy(REPO_ROOT)
        self.assertEqual(r1["benchmark_sha256"], r2["benchmark_sha256"])
        self.assertEqual(r1["new_registry_sha256"], r2["new_registry_sha256"])
        self.assertEqual(r1["active_blocks_after_deploy"], 102)
        self.assertTrue(r1["all_ratchet_accumulated_18"])
        self.assertEqual(r1["total_poison_attacks_blocked"], 15)

    def test_lesson_integrity_guard_blocks_poison(self) -> None:
        ok1, msg1 = LessonIntegrityGuard.validate_row([50.0, 0.0, 0.0], "abc", "abc")
        self.assertFalse(ok1)
        self.assertEqual(msg1, "REFUSE:POISONED_LESSON_PAYLOAD")

        ok2, msg2 = LessonIntegrityGuard.validate_row([0.1, 0.8, -0.3], "bad", "good")
        self.assertFalse(ok2)
        self.assertEqual(msg2, "REFUSE:POISONED_LESSON_PAYLOAD")

    def test_shell_snapshot_restore(self) -> None:
        sh = WayfarerV950ArchitectsBlock102Shell(seed=108)
        self.assertIsInstance(sh.hot_cache, list)
        sh.bind_block102_metrics(0.82, 3)
        snap = sh.snapshot_state_bytes()
        self.assertLessEqual(len(snap), 1024)
        sh2 = WayfarerV950ArchitectsBlock102Shell(seed=1)
        sh2.restore_state_bytes(snap)
        self.assertEqual(sh2.snapshot_state_bytes(), snap)


if __name__ == "__main__":
    unittest.main()
