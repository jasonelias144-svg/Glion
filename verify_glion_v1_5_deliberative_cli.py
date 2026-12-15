"""Verification Suite 61: Glion v1.5.0 CLI --mode deliberative-world with HMAC Checkpoint & Sleep Compression."""

from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.cli_runner import ArenaCliRunner
from sim_env.deliberative_open_world_runner import DeliberativeOpenWorldRunner


def main() -> None:
    secret = "glion_v1_5_cli_secret"
    with tempfile.TemporaryDirectory() as tmp:
        ckpt = Path(tmp) / "delib_cli_ckpt.json"

        # Session 1: 8 cycles -> saved with HMAC signature
        rc1 = ArenaCliRunner.run_cli(
            [
                "--mode",
                "deliberative-world",
                "--cycles",
                "8",
                "--world-checkpoint",
                str(ckpt),
                "--signing-secret",
                secret,
            ]
        )
        assert rc1 == 0
        assert ckpt.exists()

        # Session 2: 4 more cycles -> reaches 12 engrams -> triggers automatic sleep compression (12 -> 4)!
        rc2 = ArenaCliRunner.run_cli(
            [
                "--mode",
                "deliberative-world",
                "--cycles",
                "4",
                "--world-checkpoint",
                str(ckpt),
                "--signing-secret",
                secret,
            ]
        )
        assert rc2 == 0

        reloaded = DeliberativeOpenWorldRunner.load_checkpoint(ckpt, signing_secret=secret)
        assert reloaded.world.current_level == 13
        assert reloaded.lake.engram_count == 4, (
            f"Expected 4 consolidated Archetype Engrams after automatic sleep, got {reloaded.lake.engram_count}"
        )

    print(
        f"[PASS] Glion v1.5.0 CLI Deliberative World: session1=L1..L8 -> session2=L9..L12 "
        f"(next=L{reloaded.world.current_level}, post_sleep_archetypes={reloaded.lake.engram_count})"
    )
    print("All Glion v1.5.0 CLI Deliberative World checks passed.")


if __name__ == "__main__":
    main()
