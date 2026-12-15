"""Unit tests for Glion v1.5.0 CLI --mode deliberative-world."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.cli_runner import ArenaCliRunner
from sim_env.deliberative_open_world_runner import DeliberativeOpenWorldRunner


class TestDeliberativeCli(unittest.TestCase):
    def test_deliberative_world_cli_checkpoint_and_auto_sleep(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ckpt = Path(tmp) / "cli_mind.json"
            rc1 = ArenaCliRunner.run_cli(
                ["--mode", "deliberative-world", "--cycles", "12", "--world-checkpoint", str(ckpt), "--signing-secret", "s"]
            )
            self.assertEqual(rc1, 0)
            reloaded = DeliberativeOpenWorldRunner.load_checkpoint(ckpt, signing_secret="s")
            self.assertEqual(reloaded.world.current_level, 13)
            self.assertEqual(reloaded.lake.engram_count, 4)


if __name__ == "__main__":
    unittest.main()
