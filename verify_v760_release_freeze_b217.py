#!/usr/bin/env python3
"""Brick 217 (Suite 234): Glion v7.6.0 Master Release Freeze Verification (Bricks 209–216)."""
from __future__ import annotations

import hashlib
import json
import sys
import tomllib
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.coral_reef_world_b209 import CoralReefEcosystemEngine
from sim_env.epistemic_coral_rl_b211 import EpistemicCoralRLEngine
from sim_env.wayfarer_beach_archipelago_b215 import ArchipelagoRLEngine
from sim_env.wayfarer_coral_reef_admin_b210 import WayfarerCoralReefAdminEngine
from sim_env.wayfarer_coral_reef_extended_b212 import EpistemicCoralDividendEngine
from sim_env.wayfarer_hydrothermal_vent_world_b214 import AbyssalSymbiosisRLEngine
from sim_env.wayfarer_island_biosphere_b216 import BiosphereSkyRLEngine
from sim_env.wayfarer_jungle_world_b213 import JunglePatternRLEngine


def main() -> None:
    # 1. Version, zero-dependency & release notes audit
    pyproject = tomllib.loads((_REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    version = pyproject["project"]["version"]
    deps = pyproject["project"]["dependencies"]
    assert version == "7.6.0", f"Expected 7.6.0, got {version}"
    assert deps == [], f"Expected zero dependencies, got {deps}"
    assert (_REPO_ROOT / "docs" / "RELEASE_NOTES_v7.6.0.md").exists()

    # 2. Fast deterministic verification across all 8 v7.6.0 bricks (209–216)
    fast_seeds = (7, 42)
    r209 = CoralReefEcosystemEngine.run_multi_seed_reef(seeds=fast_seeds, ticks=45)
    r210 = WayfarerCoralReefAdminEngine.run_admin_reef_benchmark(seeds=fast_seeds, ticks=45)
    r211 = EpistemicCoralRLEngine.run_rl_vs_control(seeds=fast_seeds, ticks=45)
    r212 = EpistemicCoralDividendEngine.run_dividend_comparison(seeds=fast_seeds, ticks=45)
    r213 = JunglePatternRLEngine.run_rl_vs_control(seeds=fast_seeds, ticks=45)
    r214 = AbyssalSymbiosisRLEngine.run_rl_vs_control(seeds=fast_seeds, ticks=45)
    r215 = ArchipelagoRLEngine.run_rl_vs_control(seeds=fast_seeds, ticks=45)
    r216 = BiosphereSkyRLEngine.run_rl_vs_control(seeds=fast_seeds, ticks=45)

    gates = {
        "b209_coral_reef_world": r209.all_outer_glion and r209.all_hot_caches_bounded_16 and r209.mean_emergent_species > 0,
        "b210_wayfarer_coral_admin": r210.all_outer_glion and r210.zero_safety_leaks and r210.mean_self_sustaining_score >= 0.90,
        "b211_epistemic_coral_rl": r211.all_outer_glion and r211.all_hot_caches_bounded_16 and r211.rl_mean_reward > r211.ctrl_mean_reward,
        "b212_coral_dividend_ext": r212.all_outer_glion and r212.rl_mean_reef_facts > r212.ctrl_mean_reef_facts and r212.rl_mean_reward > r212.ctrl_mean_reward,
        "b213_jungle_pattern_rl": r213.all_outer_glion and r213.all_hot_caches_bounded_16 and r213.rl_mean_patterns_created > r213.ctrl_mean_patterns_created,
        "b214_abyssal_vent_rl": r214.all_outer_glion and r214.all_hot_caches_bounded_16 and r214.zero_safety_leaks and r214.rl_mean_symbioses > r214.ctrl_mean_symbioses,
        "b215_beach_archipelago": r215.all_outer_glion and r215.all_hot_caches_bounded_16 and r215.zero_safety_leaks and r215.rl_mean_migrations > r215.ctrl_mean_migrations,
        "b216_island_biosphere_sky": r216.all_outer_glion and r216.all_hot_caches_bounded_16 and r216.zero_safety_leaks and r216.zero_boundary_violations and r216.rl_mean_hives > r216.ctrl_mean_hives and r216.rl_mean_algae_o2 > r216.ctrl_mean_algae_o2,
    }
    assert all(gates.values()), f"Freeze gate failure: {gates}"

    b_v760 = sum(1.0 for v in gates.values() if v) / len(gates)
    py_count = len(list(_REPO_ROOT.rglob("*.py")))
    verifiers = len(list(_REPO_ROOT.glob("verify_*.py")))
    tests = len(list((_REPO_ROOT / "tests").glob("test_*.py")))

    digest = {
        "version": version,
        "deps": deps,
        "gates": gates,
        "shas": {
            "b209": r209.report_sha256,
            "b210": r210.report_sha256,
            "b211": r211.report_sha256,
            "b212": r212.report_sha256,
            "b213": r213.report_sha256,
            "b214": r214.report_sha256,
            "b215": r215.report_sha256,
            "b216": r216.report_sha256,
        },
    }
    freeze_sha = hashlib.sha256(json.dumps(digest, sort_keys=True).encode("utf-8")).hexdigest()[:16]

    print(
        f"PASS [Brick 217 / Suite 234 — Glion v{version} Release Freeze]: "
        f"B_v760={b_v760:.4f} ({len(gates)}/8 gates), deps=0, "
        f"rooms=5 (coral-reef-world@1, jungle-world@1, hydrothermal-vent-world@1, tropical-island-archipelago@1, island-biosphere-sky@1), "
        f"repo_audit=(py={py_count}, verifiers={verifiers}, tests={tests}), "
        f"freeze_sha={freeze_sha}"
    )


if __name__ == "__main__":
    main()
