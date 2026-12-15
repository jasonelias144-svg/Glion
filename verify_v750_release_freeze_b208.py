#!/usr/bin/env python3
"""Brick 208 (Suite 225): Glion v7.5.0 Master Release Freeze Verification (Bricks 201–207)."""
from __future__ import annotations

import hashlib
import json
import sys
import tomllib
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.colony16_interleaved_depth6_b207 import Colony16InterleavedEngine
from sim_env.depth3_composite_algebra_b206 import Depth3CompositeAlgebraEngine
from sim_env.depth_vs_colony_scaling_b202 import DepthVsColonyScalingEngine
from sim_env.heterogeneous_colony16_b203 import HeterogeneousColony16Engine
from sim_env.recursive_organism_composition import RecursiveCompositionBenchmarkEngine
from sim_env.russian_doll_depth_b205 import RussianDollDepthEngine
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS
from sim_env.wayfarer_composed_extended_b204 import WayfarerComposedExtendedEngine


def main() -> None:
    # 1. Version & zero-dependency audit
    pyproject = tomllib.loads((_REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    version = pyproject["project"]["version"]
    deps = pyproject["project"]["dependencies"]
    assert version == "7.5.0", f"Expected 7.5.0, got {version}"
    assert deps == [], f"Expected zero dependencies, got {deps}"
    assert (_REPO_ROOT / "docs" / "RELEASE_NOTES_v7.5.0.md").exists()

    # 2. Verify Bricks 201–207 deterministically (fast canonical checks)
    r201 = RecursiveCompositionBenchmarkEngine.run_8stack_benchmark(seeds=(7, 19), bins=8)
    r202 = DepthVsColonyScalingEngine.run_scaling_benchmark(seeds=(7, 19), bins=8)
    r203 = HeterogeneousColony16Engine.run_hetero_benchmark(seeds=(7, 19), bins=8)
    r204, _ = WayfarerComposedExtendedEngine.run_composed_extended(profile="short", seeds=(7,))
    r205 = RussianDollDepthEngine.run_depth_benchmark(seeds=CANONICAL_SEEDS, bins=16)
    r206 = Depth3CompositeAlgebraEngine.run_algebra_benchmark(seeds=CANONICAL_SEEDS, bins=24)
    r207 = Colony16InterleavedEngine.run_colony_benchmark(seeds=CANONICAL_SEEDS, bins=24)

    gates = {
        "b201_recursive_8stack": r201.conservation_verified and r201.cold_replay_verified and r201.zero_safety_leaks,
        "b202_depth_vs_colony": r202.conservation_verified and r202.cold_replay_verified and r202.zero_safety_leaks,
        "b203_hetero_colony16": r203.conservation_verified and r203.cold_replay_verified and r203.all_vcg_intruders_blocked and r203.zero_safety_leaks,
        "b204_wayfarer_composed": r204.conservation_verified and r204.cold_replay_verified and r204.zero_safety_leaks,
        "b205_russian_doll_k3": r205.conservation_verified and r205.cold_replay_verified and r205.best_glion_depth == "3-Glion[MycoNet]" and r205.best_neuromod_depth == "3-NeuroMod[MycoNet]",
        "b206_depth3_interleaved": r206.conservation_verified and r206.cold_replay_verified and r206.winner_composite == "(Glion∘NeuroMod)^3[MycoNet]",
        "b207_colony16_interleaved": r207.conservation_verified and r207.cold_replay_verified and r207.total_hot_caches_verified == 147 and r207.zero_safety_leaks,
    }
    assert all(gates.values()), f"Freeze gate failure: {gates}"

    b_v750 = sum(1.0 for v in gates.values() if v) / len(gates)
    py_count = len(list(_REPO_ROOT.rglob("*.py")))
    verifiers = len(list(_REPO_ROOT.glob("verify_*.py")))
    tests = len(list((_REPO_ROOT / "tests").glob("test_*.py")))

    digest = {
        "version": version,
        "deps": deps,
        "gates": gates,
        "shas": {
            "b201": r201.report_sha256,
            "b202": r202.report_sha256,
            "b203": r203.report_sha256,
            "b204": r204.report_sha256,
            "b205": r205.report_sha256,
            "b206": r206.report_sha256,
            "b207": r207.report_sha256,
        },
    }
    freeze_sha = hashlib.sha256(json.dumps(digest, sort_keys=True).encode("utf-8")).hexdigest()[:16]

    print(
        f"PASS [Brick 208 / Suite 225 — Glion v{version} Release Freeze]: "
        f"B_v750={b_v750:.4f} ({len(gates)}/7 gates), deps=0, "
        f"repo_audit=(py={py_count}, verifiers={verifiers}, tests={tests}), "
        f"b205_peak=(3-Glion, 3-NeuroMod), b206_win={r206.winner_composite}, "
        f"b207_win={r207.winner_composite}, freeze_sha={freeze_sha}"
    )


if __name__ == "__main__":
    main()
