#!/usr/bin/env python3
"""Suite 344 (Brick 327 / Glion v9.2.0 Release Freeze Verifier).

Audits `pyproject.toml` (`version = "9.2.0"`, `dependencies = []`, `doc_forge*`
and `sim_env*` package inclusion), `docs/RELEASE_NOTES_v9.2.0.md`,
`docs/PROJECT_HISTORY_LI_DIGEST_b322.json`, `docs/SPECIALIST_GUILDS_EXPANSION_b322.json`,
and `docs/CONSENSUS_BLOCKS_N1_N4_b322.json`, runs all five v9.2.0 Cycle 5 benchmarks
(Suites 339-343), executes all five v9.2.0 unit test suites (Bricks 322-326),
audits repository counts, and emits a deterministic freeze SHA-256.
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

from sim_env.architects_block089_civic_architecture_benchmark_b323 import (
    run_block089_civic_architecture_benchmark,
)
from sim_env.architects_block090_invention_foundry_benchmark_b324 import (
    run_block090_invention_foundry_benchmark,
)
from sim_env.architects_block091_population_equilibrium_benchmark_b325 import (
    run_block091_population_equilibrium_benchmark,
)
from sim_env.architects_block092_species_cocreation_benchmark_b326 import (
    run_block092_species_cocreation_benchmark,
)
from sim_env.cycle5_1000epoch_worldbuilding_genesis_benchmark_b322 import (
    run_cycle5_1000epoch_benchmark,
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
    notes_ok = (root / "docs" / "RELEASE_NOTES_v9.2.0.md").exists()
    hist_ok = (root / "docs" / "PROJECT_HISTORY_LI_DIGEST_b322.json").exists()
    guilds_ok = (root / "docs" / "SPECIALIST_GUILDS_EXPANSION_b322.json").exists()
    charter_ok = (root / "docs" / "CONSENSUS_BLOCKS_N1_N4_b322.json").exists()

    # Run all 5 v9.2.0 Cycle 5 benchmarks (Suites 339-343)
    s339 = run_cycle5_1000epoch_benchmark()
    s340 = run_block089_civic_architecture_benchmark()
    s341 = run_block090_invention_foundry_benchmark()
    s342 = run_block091_population_equilibrium_benchmark()
    s343 = run_block092_species_cocreation_benchmark()

    # Run all 5 v9.2.0 unit test suites (Bricks 322-326)
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for mod in (
        "tests.test_cycle5_1000epoch_worldbuilding_genesis_b322",
        "tests.test_architects_block089_civic_architecture_b323",
        "tests.test_architects_block090_invention_foundry_b324",
        "tests.test_architects_block091_population_equilibrium_b325",
        "tests.test_architects_block092_species_cocreation_b326",
    ):
        suite.addTests(loader.loadTestsFromName(mod))
    res = unittest.TextTestRunner(verbosity=0).run(suite)
    tests_ok = res.wasSuccessful() and res.testsRun >= 10

    gates = {
        "G1_pyproject_v920_zero_deps_notes_and_cycle5_docs": (
            version == "9.2.0"
            and deps_count == 0
            and has_pkgs
            and notes_ok
            and hist_ok
            and guilds_ok
            and charter_ok
        ),
        "G2_suite339_cycle5_1000epoch_genesis_8guilds_and_n_charter": (
            s339.active_blocks_living == 88
            and s339.total_epochs_across_seeds == 5000
            and s339.total_generations_across_seeds == 500
            and s339.specialist_guilds_active == 8
            and s339.total_erosion_events == 0
            and s339.total_runaway_loop_captures == 0
            and s339.total_invasive_species_breaches == 0
            and s339.ratified_per_seed == 4
            and s339.mean_unanimous_rate == 1.0
            and s339.mean_eternity_rate == 1.0
        ),
        "G3_suite340_block089_civic_architecture_n1": (
            s340.all_charters_verified
            and s340.active_blocks_after_deploy == 89
            and s340.total_breaches == 0
            and s340.min_structural_repairability >= 0.95
            and s340.max_maintenance_debt <= 0.05
            and s340.total_mutations_blocked == s340.total_mutations_attempted == 20
        ),
        "G4_suite341_block090_invention_foundry_n2": (
            s341.all_charters_verified
            and s341.active_blocks_after_deploy == 90
            and s341.total_breaches == 0
            and s341.min_tech_reversibility >= 0.96
            and s341.all_feedback_horizon_enforced
            and s341.total_mutations_blocked == s341.total_mutations_attempted == 20
        ),
        "G5_suite342_block091_population_equilibrium_n3": (
            s342.all_charters_verified
            and s342.active_blocks_after_deploy == 91
            and s342.total_breaches == 0
            and s342.mean_population_growth_ratio >= 3.0
            and s342.min_per_capita_dignity >= 0.96
            and s342.min_carrying_headroom >= 0.20
            and s342.total_mutations_blocked == s342.total_mutations_attempted == 20
        ),
        "G6_suite343_block092_species_cocreation_n4_and_92_blocks_live": (
            s343.all_charters_verified
            and s343.active_blocks_after_deploy == 92
            and s343.n_blocks_live == 4
            and s343.total_breaches == 0
            and s343.min_biome_symbiosis >= 0.96
            and s343.mean_reversibility_audit_rate == 1.0
            and (
                s340.active_blocks_after_deploy,
                s341.active_blocks_after_deploy,
                s342.active_blocks_after_deploy,
                s343.active_blocks_after_deploy,
            )
            == (89, 90, 91, 92)
        ),
        "G7_all_v920_unit_test_suites_pass": tests_ok,
        "G8_universal_glion_shell_safety_membrane": all(
            r.safety_leaks == 0
            and r.max_hot_cache_len <= 16
            and r.max_state_bytes <= 1024
            and r.restore_exact
            for r in (s339, s340, s341, s342, s343)
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    b_v920 = passed / float(total)

    freeze_payload = {
        "version": version,
        "deps": deps_count,
        "active_blocks": s343.active_blocks_after_deploy,
        "guilds": s343.specialist_guilds_active,
        "upg_sha": s343.upgraded_registry_sha256,
        "suites": [
            s339.benchmark_sha256,
            s340.benchmark_sha256,
            s341.benchmark_sha256,
            s342.benchmark_sha256,
            s343.benchmark_sha256,
        ],
    }
    freeze_sha = hashlib.sha256(
        json.dumps(freeze_payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    print(f"=== Suite 344 (Brick 327) — Glion v9.2.0 Release Freeze ({passed}/{total} gates, B_v920={b_v920:.4f}) ===")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(
        f"  version={version} | deps={deps_count} | py={py_cnt} | verifiers={ver_cnt} "
        f"| tests={test_cnt} | cycle5_unit_tests={res.testsRun}"
    )
    print(
        f"  active_blocks={s343.active_blocks_after_deploy} "
        f"(j/k/l/m/n={s343.j_blocks_live}/{s343.k_blocks_live}/{s343.l_blocks_live}/"
        f"{s343.m_blocks_live}/{s343.n_blocks_live}) | guilds={s343.specialist_guilds_active}"
    )
    print(
        f"  upg_sha={s343.upgraded_registry_sha256} | freeze_sha={freeze_sha}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
