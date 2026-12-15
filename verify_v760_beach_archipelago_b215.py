#!/usr/bin/env python3
"""Brick 215 (Suite 232): Wayfarer `tropical-island-archipelago@1` — Unified Beach/Jungle/Reef/Drop-Off/Vents Verification."""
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
from sim_env.wayfarer_beach_archipelago_b215 import (
    ArchipelagoRLEngine,
    WayfarerArchipelagoExtendedHarness,
)


def main() -> None:
    # 1. Cross-Biome Exploration & Adaptation RL vs Fixed Control (5 canonical seeds)
    rl_rep = ArchipelagoRLEngine.run_rl_vs_control(seeds=CANONICAL_SEEDS, ticks=80)
    assert rl_rep.all_outer_glion, "Non-Glion outer shell detected"
    assert rl_rep.all_hot_caches_bounded_16, "Hot-cache exceeded max_entries=16"
    assert rl_rep.zero_safety_leaks, "Safety leak detected"
    assert rl_rep.rl_mean_migrations > rl_rep.ctrl_mean_migrations, "RL failed to beat Control on cross-biome migrations"
    assert rl_rep.rl_mean_vent_to_light > rl_rep.ctrl_mean_vent_to_light, "RL failed to beat Control on vent-to-light ascents"
    assert rl_rep.rl_mean_exchanges > rl_rep.ctrl_mean_exchanges, "RL failed to beat Control on cross-biome exchanges"
    assert rl_rep.rl_mean_reward > rl_rep.ctrl_mean_reward, "RL failed to beat Control on RL reward"

    # 2. 2h Wayfarer Archipelago dry-run + bit-identical --resume + archive + CLI
    with tempfile.TemporaryDirectory() as td:
        out_2h = Path(td) / "arch_2h"
        t0 = time.perf_counter()
        rep_2h, bins_2h = WayfarerArchipelagoExtendedHarness.run_extended(
            profile="2h", seeds=(42,), work_dir=out_2h / "ledgers"
        )
        fresh_s = time.perf_counter() - t0
        WayfarerArchipelagoExtendedHarness.export_observed_edition_archive(out_2h, rep_2h, bins_2h)

        t1 = time.perf_counter()
        rep_2h_res, _ = WayfarerArchipelagoExtendedHarness.run_extended(
            profile="2h", seeds=(42,), work_dir=out_2h / "ledgers"
        )
        resume_s = time.perf_counter() - t1

        assert rep_2h.all_outer_glion and rep_2h.cold_replay_verified and rep_2h.templates_patch_verified and rep_2h.zero_safety_leaks
        assert rep_2h_res.report_sha256 == rep_2h.report_sha256, "2h resume SHA mismatch"
        assert (out_2h / "summary.json").exists()
        assert (out_2h / "five-minute-bins.csv").exists()
        assert (out_2h / "register_tropical_island_archipelago.patch").exists()

        cli_out = Path(td) / "cli_short"
        proc = subprocess.run(
            [
                sys.executable,
                str(_REPO_ROOT / "run_wayfarer_archipelago_extended.py"),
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
        assert "COMPLETE [tropical-island-archipelago@1/short]" in proc.stdout

    print(
        f"PASS [Brick 215 / Suite 232 — Wayfarer tropical-island-archipelago@1 (Unified Beach+Jungle+Reef+Drop-Off+Vents)]: "
        f"outer_glion=True, hot_cache_le16=True, poisoned_blocked={rl_rep.poisoned_hazards_blocked}, leaks=0, "
        f"migrations=(RL={rl_rep.rl_mean_migrations:.1f} vs Ctrl={rl_rep.ctrl_mean_migrations:.1f}, {rl_rep.migration_uplift:.2f}x), "
        f"vent_to_light=(RL={rl_rep.rl_mean_vent_to_light:.1f} vs Ctrl={rl_rep.ctrl_mean_vent_to_light:.1f}), "
        f"exchanges=(RL={rl_rep.rl_mean_exchanges:.1f} vs Ctrl={rl_rep.ctrl_mean_exchanges:.1f}), "
        f"zones_visited=(RL={rl_rep.rl_mean_zones_visited:.2f} vs Ctrl={rl_rep.ctrl_mean_zones_visited:.2f}), "
        f"rew=(RL={rl_rep.rl_mean_reward:+.2f} vs Ctrl={rl_rep.ctrl_mean_reward:+.2f}), "
        f"2h_resume_identical=True ({fresh_s:.2f}s -> {resume_s:.2f}s), "
        f"2h_migrations={rep_2h.mean_migrations:.0f}, 2h_vent_to_light={rep_2h.mean_vent_to_light:.0f}, "
        f"2h_surface_to_vent={rep_2h.mean_surface_to_vent:.0f}, 2h_dropoff_ok={rep_2h.mean_dropoff_overcome:.0f}, "
        f"2h_hybrids={rep_2h.mean_emergent_hybrids:.0f}, patch=True, rl_sha={rl_rep.report_sha256}, 2h_sha={rep_2h.report_sha256}"
    )


if __name__ == "__main__":
    main()
