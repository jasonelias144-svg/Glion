"""Unit tests for Brick 40: SubconsciousCheckpointStore & DeliberativeOpenWorldRunner persistence."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from inner_theater import (
    FractalCanvas,
    InteriorMonologue,
    IntuitionEngine,
    MemoryEngram,
    SubconsciousCheckpointStore,
    SubconsciousMemoryLake,
)
from sim_env.deliberative_open_world_runner import DeliberativeOpenWorldRunner


class TestSubconsciousPersistence(unittest.TestCase):
    def test_mind_snapshot_roundtrip_and_hmac_tamper_rejection(self) -> None:
        lake = SubconsciousMemoryLake()
        lake.store_engram(MemoryEngram("e1", "alpha pattern", ("math", "proof"), salience=0.85))
        lake.store_engram(MemoryEngram("e2", "beta pattern", ("code", "loop"), salience=0.82))
        lake.link_engrams("e1", "e2", 0.7)

        canvas = FractalCanvas(height=6, width=16)
        mono = InteriorMonologue()
        intuition = IntuitionEngine(lake=lake, canvas=canvas, monologue=mono)
        intuition._significance_prior["e1"] = 0.88

        snap = SubconsciousCheckpointStore.export_mind_snapshot(lake, intuition)

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "mind.json"
            SubconsciousCheckpointStore.save_checkpoint(p, snap, signing_secret="sec")
            loaded = SubconsciousCheckpointStore.load_checkpoint(p, signing_secret="sec")

            lake2 = SubconsciousMemoryLake()
            intuition2 = IntuitionEngine(lake=lake2, canvas=canvas, monologue=mono)
            SubconsciousCheckpointStore.restore_mind_snapshot(loaded, lake2, intuition2)
            self.assertEqual(lake2.engram_count, 2)
            self.assertAlmostEqual(intuition2.significance_prior("e1"), 0.88, places=4)

            # Tamper and verify rejection
            raw = json.loads(p.read_text(encoding="utf-8"))
            raw["significance_priors"]["e1"] = 0.01
            p.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(ValueError):
                SubconsciousCheckpointStore.load_checkpoint(p, signing_secret="sec")

    def test_deliberative_runner_session_resume(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "world_mind.json"
            r1 = DeliberativeOpenWorldRunner(seed=11)
            r1.run_deliberative_climb(levels=4)
            r1.save_checkpoint(p, signing_secret="k")

            r2 = DeliberativeOpenWorldRunner.load_checkpoint(p, signing_secret="k")
            rep2 = r2.run_deliberative_climb(levels=4)
            self.assertEqual(rep2.levels_solved, 4)
            self.assertEqual([x.level for x in rep2.records], [5, 6, 7, 8])
            self.assertEqual(rep2.engrams_consolidated, 8)


if __name__ == "__main__":
    unittest.main()
