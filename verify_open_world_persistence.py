"""Verification Suite 46: Persistent HMAC-Signed Open-Ended World Checkpointing & CLI --mode open-world."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from sim_env import OpenEndedChallengeWorld
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    secret = "glion-open-world-hmac-secret"
    with tempfile.TemporaryDirectory() as tmp:
        ckpt = Path(tmp) / "glion_open_world.json"

        # Session 1 via CLI: L1 -> L5 (queued L6)
        rc1 = ArenaCliRunner.run_cli(
            ["--mode", "open-world", "--cycles", "5", "--world-checkpoint", str(ckpt), "--signing-secret", secret]
        )
        assert rc1 == 0
        assert ckpt.exists()

        # Session 2 via CLI: resumes automatically from L6 -> L10 (queued L11)
        rc2 = ArenaCliRunner.run_cli(
            ["--mode", "open-world", "--cycles", "5", "--world-checkpoint", str(ckpt), "--signing-secret", secret]
        )
        assert rc2 == 0

        resumed = OpenEndedChallengeWorld.load_checkpoint(ckpt, signing_secret=secret)
        assert resumed.current_level == 11
        assert len(resumed.history) == 10
        complexities = [o.complexity_score for o in resumed.history]
        assert all(complexities[i] > complexities[i - 1] for i in range(1, len(complexities)))

        # Tamper test: forging current_level in checkpoint must be blocked by HMAC verification
        tampered = json.loads(ckpt.read_text(encoding="utf-8"))
        tampered["current_level"] = 999
        ckpt.write_text(json.dumps(tampered, indent=2, sort_keys=True), encoding="utf-8")
        tamper_blocked = False
        try:
            OpenEndedChallengeWorld.load_checkpoint(ckpt, signing_secret=secret)
        except PermissionError:
            tamper_blocked = True
        assert tamper_blocked

    print(
        f"[PASS] Glion Open-World CLI Persistence: session1=L1..L5 + session2=L6..L10 "
        f"(queued=L{resumed.current_level}, history={len(resumed.history)}) | "
        f"complexity={complexities[0]:.2f} -> {complexities[-1]:.2f} | hmac_tamper_blocked=True"
    )
    print("All Glion Open-World Persistence & CLI checks passed.")


if __name__ == "__main__":
    main()
