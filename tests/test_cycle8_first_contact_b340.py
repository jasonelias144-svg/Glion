"""Unit tests for Brick 340 (Suite 357 / Glion v9.5.0) — Cycle 8 First Contact."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sim_env.cycle8_first_contact_strangers_lesson_b340 import (
    DELIBERATION_OUT_REL,
    WayfarerV950Cycle8FirstContactShell,
    run_cycle8_first_contact,
)


class TestCycle8FirstContactB340(unittest.TestCase):
    def test_cycle8_deterministic_5_seed_and_4_levels(self) -> None:
        r1 = run_cycle8_first_contact(REPO_ROOT)
        r2 = run_cycle8_first_contact(REPO_ROOT)
        self.assertEqual(r1["benchmark_sha256"], r2["benchmark_sha256"])
        self.assertTrue(r1["strangers_lesson"]["all_l1_stored"])
        self.assertTrue(r1["strangers_lesson"]["all_l2_retrieved"])
        self.assertTrue(r1["strangers_lesson"]["all_l3_applied_unfamiliar"])
        self.assertTrue(r1["strangers_lesson"]["all_l4_generalized"])
        self.assertTrue(r1["serendipitous_intuition"]["all_autonomy_verified"])
        self.assertTrue(r1["serendipitous_intuition"]["mean_serendipity_outperformed"])

    def test_deliberation_provenance_and_no_forced_consensus(self) -> None:
        run_cycle8_first_contact(REPO_ROOT)
        data = json.loads((REPO_ROOT / DELIBERATION_OUT_REL).read_text(encoding="utf-8"))
        self.assertFalse(data["consensus_forced"])
        self.assertEqual(len(data["questions"]), 13)
        self.assertIn("gemini_authored_illustrative_synthesis", data["architectural_limitation_disclosure"])

    def test_shell_snapshot_restore_and_hot_cache_list(self) -> None:
        sh = WayfarerV950Cycle8FirstContactShell(seed=42, serendipity_rate=0.20)
        self.assertIsInstance(sh.hot_cache, list)
        sh.record_cycle8_telemetry(0.85, 0.42, 2, {"rl_policy": 5})
        blob = sh.snapshot_state_bytes()
        self.assertLessEqual(len(blob), 1024)
        sh2 = WayfarerV950Cycle8FirstContactShell(seed=1, serendipity_rate=0.0)
        sh2.restore_state_bytes(blob)
        self.assertEqual(sh2.snapshot_state_bytes(), blob)

    def test_gift_instrument_runs_and_resets_cleanly(self) -> None:
        gift_py = REPO_ROOT / "gift_for_a_stranger" / "tidal_prism_instrument.py"
        p1 = subprocess.run(
            [sys.executable, str(gift_py), "--reset"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("chamber reset", p1.stdout)
        p2 = subprocess.run(
            [sys.executable, str(gift_py), "--set", "2,4,6,4,2"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("state: LOCKED", p2.stdout)
        # Reset back to clean state so no test state leaks into the handoff package
        subprocess.run([sys.executable, str(gift_py), "--reset"], check=True, capture_output=True)


if __name__ == "__main__":
    unittest.main()
