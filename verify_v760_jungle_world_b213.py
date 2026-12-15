#!/usr/bin/env python3
"""Brick 213 (Suite 230): Wayfarer `jungle-world@1` — Pattern-Driven RL, Observational Imitation, World Admin & Extended Harness Verification."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import time
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS
from sim_env.wayfarer_jungle_world_b213 import (
    JunglePatternRLEngine,
    WayfarerJungleExtendedHarness,
)


def main() -> None:
    # 1. Pattern-RL + Imitation vs Control (5 canonical seeds)
    rl_rep = JunglePatternRLEngine.run_rl_vs_control(seeds=CANONICAL_SEEDS, ticks=80)
    assert rl_rep.all_outer_glion, "Non-Glion outer shell detected"
    assert rl_rep.all_hot_caches_bounded_16, "Hot-cache exceeded max_entries=16"
    assert rl_rep.rl_mean_patterns_created > rl_rep.ctrl_mean_patterns_created, "RL failed to beat Control on pattern creation"
    assert rl_rep.rl_mean_reward > rl_rep.ctrl_mean_reward, "RL failed to beat Control on pattern reward"
    assert rl_rep.rl_mean_cross_species_imitations > 0, "Expected cross-species imitation"

    # 2. 2h Wayfarer Jungle World dry-run + bit-identical --resume + archive + CLI
    with tempfile.TemporaryDirectory() as td:
        out_2h = Path(td) / "jungle_2h"
        t0 = time.perf_counter()
        rep_2h, bins_2h = WayfarerJungleExtendedHarness.run_extended(
            profile="2h", seeds=(42,), work_dir=out_2h / "ledgers"
        )
        fresh_s = time.perf_counter() - t0
        WayfarerJungleExtendedHarness.export_observed_edition_archive(out_2h, rep_2h, bins_2h)

        t1 = time.perf_counter()
        rep_2h_res, _ = WayfarerJungleExtendedHarness.run_extended(
            profile="2h", seeds=(42,), work_dir=out_2h / "ledgers"
        )
        resume_s = time.perf_counter() - t1

        assert rep_2h.all_outer_glion and rep_2h.cold_replay_verified and rep_2h.templates_patch_verified and rep_2h.zero_safety_leaks
        assert rep_2h_res.report_sha256 == rep_2h.report_sha256, "2h resume SHA mismatch"
        assert (out_2h / "summary.json").exists()
        assert (out_2h / "five-minute-bins.csv").exists()
        assert (out_2h / "register_jungle_world.patch").exists()

        cli_out = Path(td) / "cli_short"
        proc = subprocess.run(
            [
                sys.executable,
                str(_REPO_ROOT / "run_wayfarer_jungle_extended.py"),
                "--profile",
                "short",
                "--pace",
                "fast",
                "--seeds",
                "7",
                "--out-dir",
                str(cli_out),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        assert "COMPLETE [jungle-world@1/short]" in proc.stdout

    print(
        f"PASS [Brick 213 / Suite 230 — Wayfarer jungle-world@1 (Pattern RL + Observational Imitation + World Admin)]: "
        f"outer_glion=True, hot_cache_le16=True, poisoned_blocked={rl_rep.poisoned_patterns_blocked}, leaks=0, "
        f"patterns_created=(RL={rl_rep.rl_mean_patterns_created:.1f} vs Ctrl={rl_rep.ctrl_mean_patterns_created:.1f}, {rl_rep.creation_uplift:.2f}x), "
        f"imitations=(RL={rl_rep.rl_mean_imitations:.1f}, cross_species={rl_rep.rl_mean_cross_species_imitations:.1f}), "
        f"rew=(RL={rl_rep.rl_mean_reward:+.2f} vs Ctrl={rl_rep.ctrl_mean_reward:+.2f}), "
        f"2h_resume_identical=True ({fresh_s:.2f}s -> {resume_s:.2f}s), "
        f"2h_created={rep_2h.mean_patterns_created:.0f}, 2h_imitations={rep_2h.mean_imitations:.0f} (cross={rep_2h.mean_cross_species_imitations:.0f}), "
        f"2h_emergent={rep_2h.mean_emergent_species:.0f}, patch=True, rl_sha={rl_rep.report_sha256}, 2h_sha={rep_2h.report_sha256}"
    )


if __name__ == "__main__":
    main()
