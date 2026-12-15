"""Unit tests for Brick 194 (Suite 211): Wayfarer Commons Base-Network Crucible."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env import wayfarer_basenet_crucible as crucible
from sim_env.wayfarer_basenet_benchmark_engine import (
    WayfarerBaseNetBenchmarkEngine,
)


class TestWayfarerBaseNetCrucible(unittest.TestCase):
    def test_room_contract_and_energy_conservation(self) -> None:
        st = crucible.fresh(42)
        opts = crucible.options(st)
        self.assertGreaterEqual(len(opts), 1)
        self.assertLessEqual(len(opts), 12)
        st2 = crucible.apply(st, opts[0], "unit test step", "MycoNet")
        self.assertEqual(
            st2["pool"] + st2["harvested_total"] + st2["reserve_vault"],
            st2["initial_budget"],
        )
        ex = crucible.exhibit(st2)
        self.assertIn("Base-Network Crucible", ex["caption"])
        with self.assertRaises(ValueError):
            crucible.apply(st2, "INVALID_CHOICE", "", "MycoNet")

    def test_templates_patch_and_head_to_head_short(self) -> None:
        patch = WayfarerBaseNetBenchmarkEngine.generate_templates_patch()
        self.assertIn("a/wayfarer/runtime/admin_cabin/templates.py", patch)
        self.assertIn("CATALOG[wayfarer_basenet_crucible.TEMPLATE]", patch)
        self.assertTrue(WayfarerBaseNetBenchmarkEngine.validate_templates_patch_live())

        report, bin_rows = WayfarerBaseNetBenchmarkEngine.run_head_to_head(
            profile="short", seeds=(7, 19)
        )
        self.assertTrue(report.conservation_verified)
        self.assertTrue(report.cold_replay_verified)
        self.assertTrue(report.zero_safety_leaks)
        self.assertEqual(len(report.contenders), 4)
        self.assertEqual(len(bin_rows), 6)

        with tempfile.TemporaryDirectory() as td:
            files = WayfarerBaseNetBenchmarkEngine.export_observed_edition_archive(
                Path(td), report, bin_rows
            )
            self.assertTrue(Path(files["summary_json"]).is_file())
            self.assertTrue(Path(files["five_minute_bins_csv"]).is_file())


if __name__ == "__main__":
    unittest.main()
