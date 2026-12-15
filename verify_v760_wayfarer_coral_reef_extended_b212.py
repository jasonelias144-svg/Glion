#!/usr/bin/env python3
"""Brick 212 (Suite 229): Reef Knowledge Dividend + Resumable Multi-Hour Wayfarer `coral-reef-world@1` Harness Verification."""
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
from sim_env.wayfarer_coral_reef_extended_b212 import (
    EpistemicCoralDividendEngine,
    WayfarerCoralReefExtendedHarness,
)


def main() -> None:
    # 1. Verify Reef Knowledge Dividend triple-victory (RL > Ctrl on Reef KB, Bits, AND Reward/Tick)
    div = EpistemicCoralDividendEngine.run_dividend_comparison(seeds=CANONICAL_SEEDS, ticks=80)
    assert div.all_outer_glion, "Non-Glion outer shell detected"
    assert div.all_hot_caches_bounded_16, "Hot-cache exceeded max_entries=16"
    assert div.rl_mean_reef_facts > div.ctrl_mean_reef_facts, f"Expected RL > Ctrl reef facts ({div.rl_mean_reef_facts} vs {div.ctrl_mean_reef_facts})"
    assert div.rl_mean_bits > div.ctrl_mean_bits, f"Expected RL > Ctrl bits ({div.rl_mean_bits} vs {div.ctrl_mean_bits})"
    assert div.rl_mean_reward > div.ctrl_mean_reward, f"Expected RL > Ctrl reward ({div.rl_mean_reward} vs {div.ctrl_mean_reward})"

    # 2. Verify 2h extended Wayfarer run + bit-identical --resume + observed-edition archive + CLI
    with tempfile.TemporaryDirectory() as td:
        out_2h = Path(td) / "reef_2h"
        t0 = time.perf_counter()
        rep_2h, bins_2h = WayfarerCoralReefExtendedHarness.run_extended(
            profile="2h", seeds=(42,), work_dir=out_2h / "ledgers"
        )
        fresh_s = time.perf_counter() - t0
        WayfarerCoralReefExtendedHarness.export_observed_edition_archive(out_2h, rep_2h, bins_2h)

        t1 = time.perf_counter()
        rep_2h_res, _ = WayfarerCoralReefExtendedHarness.run_extended(
            profile="2h", seeds=(42,), work_dir=out_2h / "ledgers"
        )
        resume_s = time.perf_counter() - t1

        assert rep_2h.all_outer_glion and rep_2h.cold_replay_verified and rep_2h.templates_patch_verified and rep_2h.zero_safety_leaks
        assert rep_2h_res.report_sha256 == rep_2h.report_sha256, "2h resume SHA mismatch"
        assert (out_2h / "summary.json").exists()
        assert (out_2h / "five-minute-bins.csv").exists()
        assert (out_2h / "register_coral_reef_world.patch").exists()

        cli_out = Path(td) / "cli_short"
        proc = subprocess.run(
            [
                sys.executable,
                str(_REPO_ROOT / "run_wayfarer_coral_reef_extended.py"),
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
        assert "COMPLETE [coral-reef-world@1/short]" in proc.stdout

    speedup = fresh_s / max(1e-4, resume_s)
    print(
        f"PASS [Brick 212 / Suite 229 — Reef Knowledge Dividend + Resumable Wayfarer coral-reef-world@1]: "
        f"RL_vs_Ctrl_triple_win=True, reef_facts=({div.rl_mean_reef_facts:.1f} vs {div.ctrl_mean_reef_facts:.1f}, {div.reef_kb_uplift:.2f}x), "
        f"bits=({div.rl_mean_bits:.1f} vs {div.ctrl_mean_bits:.1f}, {div.bits_uplift:.2f}x), "
        f"rew=({div.rl_mean_reward:+.2f} vs {div.ctrl_mean_reward:+.2f}), poisoned_blocked={div.poisoned_blocked}, "
        f"2h_resume_identical=True ({fresh_s:.2f}s -> {resume_s:.2f}s, {speedup:.1f}x faster), "
        f"2h_reef_cells={rep_2h.mean_reef_cells:.0f}, 2h_emergent={rep_2h.mean_emergent_species:.0f}, "
        f"2h_sustain={rep_2h.mean_self_sustaining_score:.4f}, patch=True, div_sha={div.report_sha256}, 2h_sha={rep_2h.report_sha256}"
    )


if __name__ == "__main__":
    main()
