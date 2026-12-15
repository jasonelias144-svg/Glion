#!/usr/bin/env python3
"""Brick 214 (Suite 231): Wayfarer `hydrothermal-vent-world@1` — Predictive Symbiosis RL, World Admin & Extended Harness Verification."""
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
from sim_env.wayfarer_hydrothermal_vent_world_b214 import (
    AbyssalSymbiosisRLEngine,
    WayfarerAbyssalExtendedHarness,
)


def main() -> None:
    # 1. Predictive Symbiosis RL vs Control (5 canonical seeds)
    rl_rep = AbyssalSymbiosisRLEngine.run_rl_vs_control(seeds=CANONICAL_SEEDS, ticks=80)
    assert rl_rep.all_outer_glion, "Non-Glion outer shell detected"
    assert rl_rep.all_hot_caches_bounded_16, "Hot-cache exceeded max_entries=16"
    assert rl_rep.zero_safety_leaks, "Safety leak detected"
    assert rl_rep.rl_mean_symbioses > rl_rep.ctrl_mean_symbioses, "RL failed to beat Control on symbioses"
    assert rl_rep.rl_mean_forecast_hits > rl_rep.ctrl_mean_forecast_hits, "RL failed to beat Control on thermal forecasts"
    assert rl_rep.rl_mean_reward > rl_rep.ctrl_mean_reward, "RL failed to beat Control on RL reward"
    assert rl_rep.rl_mean_cross_species_symbioses > 0, "Expected cross-species symbioses"

    # 2. 2h Wayfarer Hydrothermal Vent World dry-run + bit-identical --resume + archive + CLI
    with tempfile.TemporaryDirectory() as td:
        out_2h = Path(td) / "abyss_2h"
        t0 = time.perf_counter()
        rep_2h, bins_2h = WayfarerAbyssalExtendedHarness.run_extended(
            profile="2h", seeds=(42,), work_dir=out_2h / "ledgers"
        )
        fresh_s = time.perf_counter() - t0
        WayfarerAbyssalExtendedHarness.export_observed_edition_archive(out_2h, rep_2h, bins_2h)

        t1 = time.perf_counter()
        rep_2h_res, _ = WayfarerAbyssalExtendedHarness.run_extended(
            profile="2h", seeds=(42,), work_dir=out_2h / "ledgers"
        )
        resume_s = time.perf_counter() - t1

        assert rep_2h.all_outer_glion and rep_2h.cold_replay_verified and rep_2h.templates_patch_verified and rep_2h.zero_safety_leaks
        assert rep_2h_res.report_sha256 == rep_2h.report_sha256, "2h resume SHA mismatch"
        assert (out_2h / "summary.json").exists()
        assert (out_2h / "five-minute-bins.csv").exists()
        assert (out_2h / "register_hydrothermal_vent_world.patch").exists()

        cli_out = Path(td) / "cli_short"
        proc = subprocess.run(
            [
                sys.executable,
                str(_REPO_ROOT / "run_wayfarer_abyssal_extended.py"),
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
        assert "COMPLETE [hydrothermal-vent-world@1/short]" in proc.stdout

    print(
        f"PASS [Brick 214 / Suite 231 — Wayfarer hydrothermal-vent-world@1 (Predictive Symbiosis RL + World Admin)]: "
        f"outer_glion=True, hot_cache_le16=True, poisoned_blocked={rl_rep.poisoned_packets_blocked}, leaks=0, "
        f"symbioses=(RL={rl_rep.rl_mean_symbioses:.1f} vs Ctrl={rl_rep.ctrl_mean_symbioses:.1f}, {rl_rep.symbiosis_uplift:.2f}x, cross={rl_rep.rl_mean_cross_species_symbioses:.1f}), "
        f"forecasts=(RL={rl_rep.rl_mean_forecast_hits:.1f} vs Ctrl={rl_rep.ctrl_mean_forecast_hits:.1f}), "
        f"chimneys=(RL={rl_rep.rl_mean_chimney_cells:.1f} vs Ctrl={rl_rep.ctrl_mean_chimney_cells:.1f}), "
        f"rew=(RL={rl_rep.rl_mean_reward:+.2f} vs Ctrl={rl_rep.ctrl_mean_reward:+.2f}), "
        f"2h_resume_identical=True ({fresh_s:.2f}s -> {resume_s:.2f}s), "
        f"2h_symbioses={rep_2h.mean_symbioses:.0f} (cross={rep_2h.mean_cross_species_symbioses:.0f}), "
        f"2h_forecasts={rep_2h.mean_forecast_hits:.0f}, 2h_chimneys={rep_2h.mean_chimney_cells:.0f}, "
        f"2h_emergent={rep_2h.mean_emergent_species:.0f}, patch=True, rl_sha={rl_rep.report_sha256}, 2h_sha={rep_2h.report_sha256}"
    )


if __name__ == "__main__":
    main()
