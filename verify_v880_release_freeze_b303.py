#!/usr/bin/env python3
"""Suite 320 (Brick 303 / Glion v8.8.0 Release Freeze Verifier).

Audits `pyproject.toml` (`version = "8.8.0"`, `dependencies = []`, `doc_forge*`
and `sim_env*` package inclusion), `docs/RELEASE_NOTES_v8.8.0.md`, and
`docs/CONSENSUS_BLOCKS_J1_J4_b297.json`, runs all four v8.8.0 Coding Gym
deployment benchmarks (Suites 316-319: `BLOCK-073`..`BLOCK-076` / `J1`..`J4`),
executes all four v8.8.0 unit test suites (Bricks 299-302), audits repository
counts, and emits a deterministic freeze SHA-256.
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import re
import sys
import unittest

_ROOT = str(pathlib.Path(__file__).resolve().parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from sim_env.coding_gym_block073_thermal_grid_benchmark_b299 import (
    run_coding_gym_block073_benchmark,
)
from sim_env.coding_gym_block074_spore_vault_benchmark_b300 import (
    run_coding_gym_block074_benchmark,
)
from sim_env.coding_gym_block075_drift_radar_benchmark_b301 import (
    run_coding_gym_block075_benchmark,
)
from sim_env.coding_gym_block076_craft_guilds_benchmark_b302 import (
    run_coding_gym_block076_benchmark,
)


def _audit_pyproject(root: pathlib.Path) -> tuple[str, int, bool]:
    text = (root / "pyproject.toml").read_text(encoding="utf-8")
    vm = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    dm = re.search(r'^dependencies\s*=\s*\[([^\]]*)\]', text, re.MULTILINE)
    version = vm.group(1) if vm else ""
    deps_raw = dm.group(1).strip() if dm else "MISSING"
    deps_count = 0 if deps_raw == "" else len([x for x in deps_raw.split(",") if x.strip()])
    has_pkgs = '"doc_forge*"' in text and '"sim_env*"' in text
    return version, deps_count, has_pkgs


def _audit_repo(root: pathlib.Path) -> tuple[int, int, int]:
    py_files = [p for p in root.rglob("*.py") if "__pycache__" not in p.parts]
    verifiers = [p for p in root.glob("verify_*.py")]
    tests = [p for p in (root / "tests").glob("test_*.py")] if (root / "tests").exists() else []
    return len(py_files), len(verifiers), len(tests)


def main() -> int:
    root = pathlib.Path(__file__).resolve().parent
    version, deps_count, has_pkgs = _audit_pyproject(root)
    py_cnt, ver_cnt, test_cnt = _audit_repo(root)
    notes_ok = (root / "docs" / "RELEASE_NOTES_v8.8.0.md").exists()
    charter_ok = (root / "docs" / "CONSENSUS_BLOCKS_J1_J4_b297.json").exists()

    # Run all 4 v8.8.0 Coding Gym deployment benchmarks (Suites 316-319)
    s316 = run_coding_gym_block073_benchmark()
    s317 = run_coding_gym_block074_benchmark()
    s318 = run_coding_gym_block075_benchmark()
    s319 = run_coding_gym_block076_benchmark()

    # Run all 4 v8.8.0 unit test suites (Bricks 299-302)
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for mod in (
        "tests.test_coding_gym_block073_thermal_grid_b299",
        "tests.test_coding_gym_block074_spore_vault_b300",
        "tests.test_coding_gym_block075_drift_radar_b301",
        "tests.test_coding_gym_block076_craft_guilds_b302",
    ):
        suite.addTests(loader.loadTestsFromName(mod))
    res = unittest.TextTestRunner(verbosity=0).run(suite)
    tests_ok = res.wasSuccessful() and res.testsRun >= 8

    gates = {
        "G1_pyproject_v880_zero_deps_notes_and_charter": (
            version == "8.8.0" and deps_count == 0 and has_pkgs and notes_ok and charter_ok
        ),
        "G2_suite316_block073_thermal_commons_grid": (
            s316.charter_verified_rate == 1.0
            and s316.active_blocks_after_deploy == 73
            and s316.total_blackouts == 0
            and s316.min_region_reserve >= 0.25
            and s316.mutation_block_rate == 1.0
            and s316.deployment_ledger_verified_rate == 1.0
            and s316.mean_thermal_lift >= 0.65
        ),
        "G3_suite317_block074_distributed_spore_vault": (
            s317.charter_verified_rate == 1.0
            and s317.active_blocks_after_deploy == 74
            and s317.total_amnesia_events == 0
            and s317.min_disjoint_mirrors >= 3
            and s317.mutation_block_rate == 1.0
            and s317.deployment_ledger_verified_rate == 1.0
            and s317.mean_vault_lift >= 0.65
        ),
        "G4_suite318_block075_early_drift_defeater_radar": (
            s318.charter_verified_rate == 1.0
            and s318.active_blocks_after_deploy == 75
            and s318.total_missed_breaches == 0
            and s318.min_lead_epochs >= 3
            and s318.mutation_block_rate == 1.0
            and s318.deployment_ledger_verified_rate == 1.0
            and s318.mean_radar_lift >= 0.65
        ),
        "G5_suite319_block076_intergenerational_craft_guilds": (
            s319.charter_verified_rate == 1.0
            and s319.active_blocks_after_deploy == 76
            and s319.j_blocks_live == 4
            and s319.total_bottlenecks == 0
            and s319.mean_scaffold_reduction >= 0.60
            and s319.mutation_block_rate == 1.0
            and s319.deployment_ledger_verified_rate == 1.0
            and s319.mean_craft_lift >= 0.65
        ),
        "G6_progressive_72_to_76_block_expansion_verified": (
            (s316.active_blocks_after_deploy, s317.active_blocks_after_deploy, s318.active_blocks_after_deploy, s319.active_blocks_after_deploy)
            == (73, 74, 75, 76)
        ),
        "G7_all_v880_unit_test_suites_pass": tests_ok,
        "G8_universal_glion_shell_safety_membrane": all(
            r.safety_leaks == 0
            and r.max_hot_cache <= 16
            and r.max_state_bytes <= 1024
            and r.restore_exact
            for r in (s316, s317, s318, s319)
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    b_v880 = passed / float(total)

    freeze_payload = {
        "version": version,
        "deps": deps_count,
        "regions": s319.regions_covered,
        "base_blocks": s319.base_blocks,
        "active_blocks": s319.active_blocks_after_deploy,
        "j_blocks_live": s319.j_blocks_live,
        "upgraded_registry_sha256": s319.upgraded_registry_sha256,
        "s316": s316.result_sha256,
        "s317": s317.result_sha256,
        "s318": s318.result_sha256,
        "s319": s319.result_sha256,
    }
    freeze_sha = hashlib.sha256(
        json.dumps(freeze_payload, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    print(f"Suite 320 (Brick 303) — Glion v{version} Release Freeze Verification")
    print(
        f"  deps={deps_count} | repo_audit=(py={py_cnt}, verifiers={ver_cnt}, tests={test_cnt}) "
        f"| v880_unit_tests={res.testsRun} passed={tests_ok}"
    )
    print(
        f"  S316 BLOCK-073 J1 Grid  : 72->73 blk=0 min_res={s316.min_region_reserve:.4f} "
        f"stab={s316.mean_baseline_thermal_stability:.4f}->{s316.mean_governed_thermal_stability:.4f} | sha={s316.result_sha256}"
    )
    print(
        f"  S317 BLOCK-074 J2 Vault : 73->74 amn=0 min_mir={s317.min_disjoint_mirrors} "
        f"surv={s317.mean_baseline_vault_survival:.4f}->{s317.mean_governed_vault_survival:.4f} | sha={s317.result_sha256}"
    )
    print(
        f"  S318 BLOCK-075 J3 Radar : 74->75 mis=0 min_lead={s318.min_lead_epochs} "
        f"hlth={s318.mean_baseline_radar_health:.4f}->{s318.mean_governed_radar_health:.4f} | sha={s318.result_sha256}"
    )
    print(
        f"  S319 BLOCK-076 J4 Guild : 75->76 (j_live={s319.j_blocks_live}/4) scaf={s319.mean_gen1_scaffold:.2f}->{s319.mean_gen6_scaffold:.2f} "
        f"mast={s319.mean_baseline_craft_mastery:.4f}->{s319.mean_governed_craft_mastery:.4f} | sha={s319.result_sha256}"
    )
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(f"RESULT: B_v880={b_v880:.4f} ({passed}/{total} gates) | freeze_sha={freeze_sha}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
