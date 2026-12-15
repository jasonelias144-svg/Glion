"""Unit tests for Brick 328 (Suite 345 / Glion v9.3.0) — Cycle 6 1,200-Epoch Pattern-Ecology & O1..O4 Genesis."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from sim_env.cycle6_1200epoch_pattern_ecology_genesis_b328 import (
    PROJECT_HISTORY_LI1_SHA256,
    WayfarerV930Cycle6PatternEcologyShell,
    export_consensus_blocks_o1_o4,
    export_project_history_li1_digest,
)
from sim_env.cycle6_1200epoch_pattern_ecology_genesis_benchmark_b328 import (
    run_cycle6_pattern_ecology_benchmark,
)


class TestCycle6PatternEcologyGenesisB328(unittest.TestCase):
    def test_single_seed_1200epoch_and_o_block_ratification(self) -> None:
        shell = WayfarerV930Cycle6PatternEcologyShell(seed=17, num_epochs=1200)
        res = shell.run_cycle6_1200epoch_pattern_ecology()
        self.assertEqual(res.base_blocks, 92)
        self.assertEqual(res.specialist_guilds_active, 8)
        self.assertTrue(res.history_li1_digested)
        self.assertEqual(res.history_li1_sha256, PROJECT_HISTORY_LI1_SHA256)
        self.assertEqual(res.history_li1_pillars_count, 6)
        self.assertEqual(res.epochs_simulated, 1200)
        self.assertEqual(res.generational_turnovers, 120)
        self.assertEqual(res.zero_erosion_events, 0)
        self.assertEqual(res.temporal_denial_breaches, 0)
        self.assertEqual(res.partial_capture_breaches, 0)
        self.assertEqual(res.hidden_subsidy_breaches, 0)
        self.assertLess(res.max_cta_ratio, 1.0)
        self.assertGreaterEqual(res.min_regenerative_surplus, 0.22)
        self.assertLessEqual(res.max_transfer_impedance, 0.04)
        self.assertEqual(
            [bp.block_id for bp in res.ratified_o_blocks],
            ["BLOCK-093", "BLOCK-094", "BLOCK-095", "BLOCK-096"],
        )
        self.assertEqual(res.rejected_proposals, ("CANDIDATE-U1", "CANDIDATE-U2"))
        self.assertEqual(res.adversarial_probes_blocked, 4)
        self.assertTrue(res.ledger_verified)

        with tempfile.TemporaryDirectory() as tmp:
            p1 = export_project_history_li1_digest(Path(tmp) / "digest.json")
            p2 = export_consensus_blocks_o1_o4(res, Path(tmp) / "charter.json")
            d1 = json.loads(p1.read_text(encoding="utf-8"))
            d2 = json.loads(p2.read_text(encoding="utf-8"))
            self.assertEqual(d1["pillars_count"], 6)
            self.assertEqual(len(d2["ratified_blocks"]), 4)

    def test_five_seed_benchmark_and_safety_invariants(self) -> None:
        summary = run_cycle6_pattern_ecology_benchmark()
        self.assertEqual(summary.total_epochs_simulated, 6000)
        self.assertEqual(summary.total_erosion_events, 0)
        self.assertEqual(summary.o_blocks_ratified, 4)
        self.assertTrue(summary.adversarial_probes_blocked_all)
        self.assertTrue(summary.ledger_verified_all)
        self.assertTrue(summary.hot_cache_ok)
        self.assertTrue(summary.state_bytes_ok)
        self.assertTrue(summary.restore_exact)
        self.assertEqual(summary.safety_leaks, 0)


if __name__ == "__main__":
    unittest.main()
