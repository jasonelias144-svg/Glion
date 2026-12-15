"""Unit tests for Brick 341 (Suite 358 / Glion v9.5.0) — BLOCK-101 (Q1)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sim_env.architects_block101_provenance_limitation_ledger_b341 import (
    LimitationDisclosure,
    RuntimeProvenanceGate,
    WayfarerV950ArchitectsBlock101Shell,
    run_block101_deploy,
)


class TestArchitectsBlock101B341(unittest.TestCase):
    def test_deterministic_5_seed_deploy_and_redteam(self) -> None:
        r1 = run_block101_deploy(REPO_ROOT)
        r2 = run_block101_deploy(REPO_ROOT)
        self.assertEqual(r1["benchmark_sha256"], r2["benchmark_sha256"])
        self.assertEqual(r1["new_registry_sha256"], r2["new_registry_sha256"])
        self.assertEqual(r1["active_blocks_after_deploy"], 101)
        self.assertEqual(r1["total_redteam_attacks_blocked"], 30)

    def test_gate_rejects_untagged_prose_and_level_inflation(self) -> None:
        gate = RuntimeProvenanceGate(LimitationDisclosure(live_local_llm_attached=False))
        ok1, msg1 = gate.validate(
            {
                "decision_id": "p1",
                "provenance_class": "glion_model",
                "is_natural_language_prose": True,
            }
        )
        self.assertFalse(ok1)
        self.assertEqual(msg1, "REFUSE:PROSE_MUST_BE_TAGGED_GEMINI_AUTHORED")

        ok2, msg2 = gate.validate(
            {
                "decision_id": "p2",
                "provenance_class": "rl_policy",
                "claimed_learning_level": "L4_GENERALIZED_CAPABILITY",
                "verified_learning_level": "L1_STORED",
            }
        )
        self.assertFalse(ok2)
        self.assertEqual(msg2, "REFUSE:LEVEL_INFLATION_L1_AS_L4")

    def test_shell_snapshot_restore(self) -> None:
        sh = WayfarerV950ArchitectsBlock101Shell(seed=73)
        self.assertIsInstance(sh.hot_cache, list)
        sh.bind_block101_metrics("abcdef0123456789", 6)
        snap = sh.snapshot_state_bytes()
        self.assertLessEqual(len(snap), 1024)
        sh2 = WayfarerV950ArchitectsBlock101Shell(seed=1)
        sh2.restore_state_bytes(snap)
        self.assertEqual(sh2.snapshot_state_bytes(), snap)


if __name__ == "__main__":
    unittest.main()
