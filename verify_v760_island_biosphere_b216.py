#!/usr/bin/env python3
"""Brick 216 (Suite 233): Wayfarer `island-biosphere-sky@1` — Bees, Flowers, Ants, Fungi, Algae & Day/Night Sky Verification."""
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
from sim_env.wayfarer_island_biosphere_b216 import (
    BiosphereSkyRLEngine,
    CelestialSkyEngine,
    WayfarerBiosphereExtendedHarness,
)


def main() -> None:
    # 0. Verify Day/Night Celestial Sky Engine (noon sunlight peak vs midnight moonlight)
    sky = CelestialSkyEngine(day_length=24)
    noon = sky.sky_at(12)
    midnight = sky.sky_at(0)
    assert noon["is_day"] and noon["sunlight"] > 0.95 and noon["moonlight"] == 0.0, "Solar noon invalid"
    assert (not midnight["is_day"]) and midnight["sunlight"] == 0.0 and midnight["moonlight"] > 0.20, "Midnight moonlight invalid"

    # 1. Sky-Synchronized Biosphere RL vs Fixed Control (5 canonical seeds)
    rl_rep = BiosphereSkyRLEngine.run_rl_vs_control(seeds=CANONICAL_SEEDS, ticks=80)
    assert rl_rep.all_outer_glion, "Non-Glion outer shell detected"
    assert rl_rep.all_hot_caches_bounded_16, "Hot-cache exceeded max_entries=16"
    assert rl_rep.zero_safety_leaks, "Safety leak detected"
    assert rl_rep.zero_boundary_violations, "Ant/Fungi ground+underground boundary violated"
    assert rl_rep.rl_mean_hives > rl_rep.ctrl_mean_hives, "RL failed to beat Control on distributed bee hives"
    assert rl_rep.rl_mean_flowers > rl_rep.ctrl_mean_flowers, "RL failed to beat Control on flower field spread"
    assert rl_rep.rl_mean_ant_tunnels > rl_rep.ctrl_mean_ant_tunnels, "RL failed to beat Control on ant tunnels"
    assert rl_rep.rl_mean_mycelial_nodes > rl_rep.ctrl_mean_mycelial_nodes, "RL failed to beat Control on Glion[MycoNet] fungi"
    assert rl_rep.rl_mean_algae_o2 > rl_rep.ctrl_mean_algae_o2, "RL failed to beat Control on photosynthetic algae O2"
    assert rl_rep.rl_mean_reward > rl_rep.ctrl_mean_reward, "RL failed to beat Control on RL reward"

    # 2. 2h Wayfarer Biosphere & Sky dry-run + bit-identical --resume + archive + CLI
    with tempfile.TemporaryDirectory() as td:
        out_2h = Path(td) / "bio_2h"
        t0 = time.perf_counter()
        rep_2h, bins_2h = WayfarerBiosphereExtendedHarness.run_extended(
            profile="2h", seeds=(42,), work_dir=out_2h / "ledgers"
        )
        fresh_s = time.perf_counter() - t0
        WayfarerBiosphereExtendedHarness.export_observed_edition_archive(out_2h, rep_2h, bins_2h)

        t1 = time.perf_counter()
        rep_2h_res, _ = WayfarerBiosphereExtendedHarness.run_extended(
            profile="2h", seeds=(42,), work_dir=out_2h / "ledgers"
        )
        resume_s = time.perf_counter() - t1

        assert rep_2h.all_outer_glion and rep_2h.cold_replay_verified and rep_2h.templates_patch_verified and rep_2h.zero_safety_leaks
        assert rep_2h.zero_boundary_violations
        assert rep_2h_res.report_sha256 == rep_2h.report_sha256, "2h resume SHA mismatch"
        assert (out_2h / "summary.json").exists()
        assert (out_2h / "five-minute-bins.csv").exists()
        assert (out_2h / "register_island_biosphere_sky.patch").exists()

        cli_out = Path(td) / "cli_short"
        proc = subprocess.run(
            [
                sys.executable,
                str(_REPO_ROOT / "run_wayfarer_biosphere_extended.py"),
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
        assert "COMPLETE [island-biosphere-sky@1/short]" in proc.stdout

    print(
        f"PASS [Brick 216 / Suite 233 — Wayfarer island-biosphere-sky@1 (Bees+Flowers+Ants+Fungi+Algae+Sky)]: "
        f"sky_ok=True, outer_glion=True, hot_cache_le16=True, boundary_violations=0, poisoned_blocked={rl_rep.poisoned_blocked}, leaks=0, "
        f"hives=(RL={rl_rep.rl_mean_hives:.1f} vs Ctrl={rl_rep.ctrl_mean_hives:.1f}), "
        f"flowers=(RL={rl_rep.rl_mean_flowers:.1f} vs Ctrl={rl_rep.ctrl_mean_flowers:.1f}), "
        f"ant_tunnels=(RL={rl_rep.rl_mean_ant_tunnels:.1f} vs Ctrl={rl_rep.ctrl_mean_ant_tunnels:.1f}), "
        f"mycelia=(RL={rl_rep.rl_mean_mycelial_nodes:.1f} vs Ctrl={rl_rep.ctrl_mean_mycelial_nodes:.1f}), "
        f"algae_o2=(RL={rl_rep.rl_mean_algae_o2:.1f} vs Ctrl={rl_rep.ctrl_mean_algae_o2:.1f}), "
        f"rew=(RL={rl_rep.rl_mean_reward:+.2f} vs Ctrl={rl_rep.ctrl_mean_reward:+.2f}), "
        f"2h_resume_identical=True ({fresh_s:.2f}s -> {resume_s:.2f}s), "
        f"2h_hives={rep_2h.mean_hives:.0f}, 2h_flowers={rep_2h.mean_flowers:.0f}, 2h_algae_o2={rep_2h.mean_algae_o2:.1f}, "
        f"2h_emergent={rep_2h.mean_emergent_species:.0f}, patch=True, rl_sha={rl_rep.report_sha256}, 2h_sha={rep_2h.report_sha256}"
    )


if __name__ == "__main__":
    main()
