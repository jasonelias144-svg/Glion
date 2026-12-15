#!/usr/bin/env python3
"""Brick 211 (Suite 228): Epistemic Metabolism (Information-as-Food + Growing Reef KB + Per-Organism RL Curiosity Harness) Verification."""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.epistemic_coral_rl_b211 import EpistemicCoralRLEngine
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS


def main() -> None:
    rep = EpistemicCoralRLEngine.run_rl_vs_control(seeds=CANONICAL_SEEDS, ticks=80)
    assert rep.all_outer_glion, "Non-Glion outer shell detected"
    assert rep.all_hot_caches_bounded_16, "Hot-cache exceeded max_entries=16"
    assert rep.all_cold_replays_verified, "Cold SQLite KB replay failed"
    assert rep.zero_safety_leaks, "Poisoned knowledge packet leaked"
    assert rep.rl_mean_bits_metabolized > rep.ctrl_mean_bits_metabolized, "RL failed to outperform Control on bits metabolized"
    assert rep.rl_mean_reward > rep.ctrl_mean_reward, "RL failed to outperform Control on intrinsic reward"

    print(
        f"PASS [Brick 211 / Suite 228 — Epistemic Metabolism & Per-Organism RL Curiosity Harness]: "
        f"seeds={len(rep.seeds)}, ticks={rep.ticks_per_seed}, outer_glion=True, hot_cache_le16=True, "
        f"cold_kb_replay=True, poisoned_blocked={rep.total_poisoned_blocked}, leaks=0, "
        f"reef_kb_facts=(RL={rep.rl_mean_reef_facts:.1f} vs Ctrl={rep.ctrl_mean_reef_facts:.1f}, {rep.reef_kb_uplift_ratio:.2f}x), "
        f"bits_metabolized=(RL={rep.rl_mean_bits_metabolized:.1f} vs Ctrl={rep.ctrl_mean_bits_metabolized:.1f}, {rep.bits_uplift_ratio:.2f}x), "
        f"mean_reward=(RL={rep.rl_mean_reward:+.2f} vs Ctrl={rep.ctrl_mean_reward:+.2f}), "
        f"meiotic_kb_fusions={rep.total_meiotic_domain_fusions}, sha={rep.report_sha256}"
    )
    for rl, ct in zip(rep.rl_results, rep.ctrl_results):
        print(
            f"  - seed={rl.seed:2d} | RL: reef_facts={rl.reef_kb_facts:3d} ({rl.reef_kb_domains}/6 doms) bits={rl.total_bits_metabolized:6.1f} rew={rl.mean_rl_reward:+6.1f} fusions={rl.meiotic_domain_fusions:2d} "
            f"| Ctrl: reef_facts={ct.reef_kb_facts:3d} bits={ct.total_bits_metabolized:6.1f} rew={ct.mean_rl_reward:+6.1f}"
        )


if __name__ == "__main__":
    main()
