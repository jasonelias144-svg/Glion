#!/usr/bin/env python3
"""Brick 232 (Suite 249): Glion v7.8.0 Master Release Freeze Verification (Bricks 226–231)."""
from __future__ import annotations

import hashlib
import json
import sys
import tomllib
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.myconet2_champion_showdown_b226 import MycoNet2ChampionShowdownEngine
from sim_env.mycorouter22_federated_benchmark_b229 import FederatedMycoRouterBenchmarkEngine
from sim_env.mycorouter2_sparse_moe_benchmark_b227 import MycoRouter2BenchmarkEngine
from sim_env.mycorouter2_stealth_hotswap_benchmark_b228 import MycoRouter2StealthBenchmarkEngine
from sim_env.mycoswarm_dag_benchmark_b230 import MycoSwarmDAGBenchmarkEngine
from sim_env.mycoswarm_dag_checkpoint_benchmark_b231 import MycoSwarmDAGv2BenchmarkEngine
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS


def verify_v780_freeze() -> int:
    # 1. Version, zero-dependency & release notes audit
    pyproject = tomllib.loads((_REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    version = pyproject["project"]["version"]
    deps = pyproject["project"]["dependencies"]
    assert version == "7.8.0", f"Expected 7.8.0, got {version}"
    assert deps == [], f"Expected zero dependencies, got {deps}"
    assert (_REPO_ROOT / "docs" / "RELEASE_NOTES_v7.8.0.md").exists()

    # 2. Full 5-seed verification across all 6 v7.8.0 bricks (226–231)
    r226 = MycoNet2ChampionShowdownEngine.run_showdown(seeds=CANONICAL_SEEDS)
    r227 = MycoRouter2BenchmarkEngine.run_benchmark(seeds=CANONICAL_SEEDS)
    r228 = MycoRouter2StealthBenchmarkEngine.run_benchmark(seeds=CANONICAL_SEEDS)
    r229 = FederatedMycoRouterBenchmarkEngine.run_benchmark(seeds=CANONICAL_SEEDS)
    r230 = MycoSwarmDAGBenchmarkEngine.run_benchmark(seeds=CANONICAL_SEEDS)
    r231 = MycoSwarmDAGv2BenchmarkEngine.run_benchmark(seeds=CANONICAL_SEEDS)

    gates = {
        "b226_myconet2_showdown": (
            r226.d6_v2_vs_v1_yield_delta > 0.0
            and r226.d6_v2_vs_v1_shock_cos_delta > 0.05
            and r226.cmn_cheater_ratio < 0.05
            and r226.cmn_allelopathy_leaks == 0
            and r226.vertical_virus_blocked
            and r226.glion_outer_zero_leaks
            and r226.all_hot_caches_le16
            and r226.conservation_ok
            and r226.cold_replay_ok
        ),
        "b227_mycorouter2_sparse_moe": (
            r227.compute_savings_vs_dense_pct >= 75.0
            and r227.acc_gain_vs_static_moe > 0.15
            and r227.acc_gain_vs_online_softmax > 0.05
            and r227.glion_safe
            and r227.hot_cache_le16
        ),
        "b228_mycorouter21_stealth_hotswap": (
            r228.cost_savings_vs_dense_pct >= 80.0
            and r228.p4_stealth_gain_vs_dense > 0.50
            and r228.p4_stealth_gain_vs_tagonly >= 0.03
            and r228.rogue_spores_rejected_total >= 10
            and r228.glion_safe
            and r228.hot_cache_le16
        ),
        "b229_mycorouter22_federated_32": (
            r229.cost_savings_vs_dense_pct >= 78.0
            and r229.preemptive_immunizations_mean >= 4.0
            and r229.allelopathy_leaks_total == 0
            and r229.rogue_spores_blocked_total >= 40
            and r229.glion_safe
            and r229.hot_cache_le16
        ),
        "b230_mycoswarm_dag_v1": (
            r230.cost_savings_vs_dense_pct >= 70.0
            and r230.sabotage_gain_vs_dense > 0.20
            and r230.unsup_quarantines_mean >= 1.8
            and r230.allelopathy_leaks_total == 0
            and r230.glion_safe
            and r230.hot_cache_le16
        ),
        "b231_mycoswarm_dag_v2_checkpoint": (
            r231.overall_gain_vs_dense > 0.0
            and r231.overall_gain_vs_v1 > 0.25
            and r231.sabotage_gain_vs_dense > 0.40
            and r231.cost_savings_vs_dense_pct >= 50.0
            and r231.allelopathy_leaks_total == 0
            and r231.glion_safe
            and r231.hot_cache_le16
        ),
    }

    passed = sum(1 for v in gates.values() if v)
    b_v780 = passed / len(gates)
    assert passed == len(gates), f"v7.8.0 freeze gate failure: {gates}"

    # 3. Repository audit
    py_files = [
        p for p in _REPO_ROOT.rglob("*.py")
        if "__pycache__" not in p.parts and ".venv" not in p.parts
    ]
    verifiers = [p for p in _REPO_ROOT.glob("verify_*.py")]
    tests = [p for p in (_REPO_ROOT / "tests").glob("test_*.py")]

    freeze_payload = {
        "version": version,
        "deps": deps,
        "shas": {
            "b226": r226.determinism_sha256,
            "b227": r227.determinism_sha256,
            "b228": r228.determinism_sha256,
            "b229": r229.determinism_sha256,
            "b230": r230.determinism_sha256,
            "b231": r231.determinism_sha256,
        },
        "gates": gates,
    }
    freeze_sha = hashlib.sha256(json.dumps(freeze_payload, sort_keys=True).encode("utf-8")).hexdigest()[:16]

    print(
        f"[SUITE 249 / BRICK 232 PASS — GLION v{version} FROZEN] "
        f"B_v780={b_v780:.4f} ({passed}/{len(gates)} gates) "
        f"deps={len(deps)} repo_audit=(py={len(py_files)}, verifiers={len(verifiers)}, tests={len(tests)}) "
        f"freeze_sha={freeze_sha}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(verify_v780_freeze())
