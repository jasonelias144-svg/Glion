"""Verification Suite 59: Brick 40 — HMAC-Signed Persistence for Subconscious Lake & Intuition Priors."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from sim_env.deliberative_open_world_runner import DeliberativeOpenWorldRunner


def main() -> None:
    secret = "glion_subconscious_hmac_secret"

    with tempfile.TemporaryDirectory() as tmp:
        ckpt_path = Path(tmp) / "glion_mind_session1.json"
        tampered_path = Path(tmp) / "glion_mind_tampered.json"

        # 1. Session 1: Solve L1..L4 and save HMAC-signed subconscious + world checkpoint
        s1 = DeliberativeOpenWorldRunner(seed=42)
        rep1 = s1.run_deliberative_climb(levels=4)
        assert rep1.levels_solved == 4
        assert rep1.engrams_consolidated == 4
        s1.save_checkpoint(ckpt_path, signing_secret=secret)

        # 2. Tamper test: poison a saved engram & verify HMAC rejects it
        raw = json.loads(ckpt_path.read_text(encoding="utf-8"))
        raw["mind"]["significance_priors"]["poisoned_engram"] = 0.99
        tampered_path.write_text(json.dumps(raw, indent=2), encoding="utf-8")

        tamper_blocked = False
        try:
            DeliberativeOpenWorldRunner.load_checkpoint(tampered_path, signing_secret=secret)
        except ValueError:
            tamper_blocked = True
        assert tamper_blocked, "Tampered subconscious checkpoint was NOT rejected!"

        # 3. Session 2: Reload valid signed checkpoint and resume L5..L8
        s2 = DeliberativeOpenWorldRunner.load_checkpoint(ckpt_path, signing_secret=secret)
        assert s2.lake.engram_count == 4
        assert s2.world.current_level == 5

        rep2 = s2.run_deliberative_climb(levels=4)
        assert rep2.levels_solved == 4
        assert [r.level for r in rep2.records] == [5, 6, 7, 8]
        assert rep2.engrams_consolidated == 8
        assert rep2.intuition_guided_levels == 4, (
            f"Expected 4/4 intuition-guided levels after restoring Session 1 engrams, got {rep2.intuition_guided_levels}"
        )
        assert rep2.early_mean_cost_ratio <= 0.725
        assert rep2.late_mean_cost_ratio <= 0.725
        assert rep2.external_monologue_leaks == 0
        assert rep2.conscious_queries_issued == 0

    print(
        f"[PASS] Glion Subconscious Persistence (Brick 40): "
        f"session1=L1..L4 (engrams=4) -> session2=L5..L8 (engrams=8, intuition_guided=4/4, cost_ratio={rep2.late_mean_cost_ratio:.2f}) | "
        f"hmac_tamper_blocked={tamper_blocked}"
    )
    print("All Glion Subconscious Persistence checks passed.")


if __name__ == "__main__":
    main()
