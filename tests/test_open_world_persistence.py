"""Unit tests for OpenEndedChallengeWorld HMAC persistence and CLI --mode open-world (Brick 27)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from sim_env import OpenEndedChallengeWorld
from sim_env.cli_runner import ArenaCliRunner


class TestOpenWorldPersistence(unittest.TestCase):
    """Tests cross-session checkpoint resumption and HMAC tamper detection."""

    def test_save_resume_and_tamper_rejection(self) -> None:
        secret = "unit-test-secret"
        with tempfile.TemporaryDirectory() as tmp:
            ckpt = Path(tmp) / "world.json"
            w1 = OpenEndedChallengeWorld(seed=11)
            w1.run_cycles(4)
            w1.save_checkpoint(ckpt, signing_secret=secret)

            w2 = OpenEndedChallengeWorld.load_checkpoint(ckpt, signing_secret=secret)
            self.assertEqual(w2.current_level, 5)
            rep = w2.run_cycles(3)
            self.assertEqual(rep.start_level, 5)
            self.assertEqual(rep.end_level, 7)
            self.assertEqual(len(w2.history), 7)

            raw = json.loads(ckpt.read_text(encoding="utf-8"))
            raw["seed"] = 9999
            ckpt.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(PermissionError):
                OpenEndedChallengeWorld.load_checkpoint(ckpt, signing_secret=secret)

    def test_cli_open_world_mode_resumes_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ckpt = Path(tmp) / "cli_world.json"
            self.assertEqual(ArenaCliRunner.run_cli(["--mode", "open-world", "--cycles", "3", "--world-checkpoint", str(ckpt)]), 0)
            self.assertEqual(ArenaCliRunner.run_cli(["--mode", "open-world", "--cycles", "2", "--world-checkpoint", str(ckpt)]), 0)
            w = OpenEndedChallengeWorld.load_checkpoint(ckpt)
            self.assertEqual(w.current_level, 6)
            self.assertEqual(len(w.history), 5)


if __name__ == "__main__":
    unittest.main()
