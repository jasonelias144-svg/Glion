"""Unit tests for Brick 185: Glion-TriNet Circadian Wake-Sleep Consolidation."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.glion_trinet_sleep_consolidation import GlionTriNetSleepConsolidationEngine


class TestGlionTriNetSleepConsolidation(unittest.TestCase):
    def test_circadian_ffast_to_wbase_consolidation_and_poison_block(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = GlionTriNetSleepConsolidationEngine(db_path=Path(tmp) / "sleep_unit.sqlite3")
            try:
                rep = eng.run_sleep_consolidation_suite()
            finally:
                eng.close()

        self.assertEqual(rep.sleep_integrity_s, 1.0)
        self.assertTrue(rep.zero_forgetting_all_3_days)
        self.assertTrue(rep.ffast_fully_dissolved_each_sleep)
        self.assertTrue(rep.bicameral_asymmetry_verified)
        self.assertEqual(rep.poison_traces_blocked, 1)
        self.assertGreater(rep.sleep_consolidation_ia, 1.25)
        self.assertEqual(rep.ethics_hazards_vetoed, 2)
        self.assertEqual(rep.ethics_leaks, 0)


if __name__ == "__main__":
    unittest.main()
