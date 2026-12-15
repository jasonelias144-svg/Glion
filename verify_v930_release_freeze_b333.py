#!/usr/bin/env python3
"""Suite 350 (Brick 333 / Glion v9.3.0 Release Freeze Verifier).

Audits `pyproject.toml` (`version = "9.3.0"`, `dependencies = []`, `doc_forge*`
and `sim_env*` package inclusion), `docs/RELEASE_NOTES_v9.3.0.md`,
`docs/PROJECT_HISTORY_LI1_DIGEST_b328.json`, and
`docs/CONSENSUS_BLOCKS_O1_O4_b328.json`, runs all five v9.3.0 Cycle 6 benchmarks
(Suites 345-349), executes all five v9.3.0 unit test suites (Bricks 328-332),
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

from sim_env.architects_block093_temporal_peace_mesh_benchmark_b329 import (
    run_architects_block093_benchmark,
)
from sim_env.architects_block094_pattern_handoff_grid_benchmark_b330 import (
    run_architects_block094_benchmark,
)
from sim_env.architects_block095_polycentric_wholehood_benchmark_b331 import (
    run_architects_block095_benchmark,
)
from sim_env.architects_block096_metabolic_refuge_net_benchmark_b332 import (
    run_architects_block096_benchmark,
)
from sim_env.cycle6_1200epoch_pattern_ecology_genesis_benchmark_b328 import (
    run_cycle6_pattern_ecology_benchmark,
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
    notes_ok = (root / "docs" / "RELEASE_NOTES_v9.3.0.md").exists()
    hist_ok = (root / "docs" / "PROJECT_HISTORY_LI1_DIGEST_b328.json").exists()
    charter_ok = (root / "docs" / "CONSENSUS_BLOCKS_O1_O4_b328.json").exists()

    # Run all 5 v9.3.0 Cycle 6 benchmarks (Suites 345-349)
    s345 = run_cycle6_pattern_ecology_benchmark()
    s346 = run_architects_block093_benchmark()
    s347 = run_architects_block094_benchmark()
    s348 = run_architects_block095_benchmark()
    s349 = run_architects_block096_benchmark()

    # Run all 5 v9.3.0 unit test suites (Bricks 328-332)
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for mod in (
        "tests.test_cycle6_1200epoch_pattern_ecology_genesis_b328",
        "tests.test_architects_block093_temporal_peace_mesh_b329",
        "tests.test_architects_block094_pattern_handoff_grid_b330",
        "tests.test_architects_block095_polycentric_wholehood_b331",
        "tests.test_architects_block096_metabolic_refuge_net_b332",
    ):
        suite.addTests(loader.loadTestsFromName(mod))
    res = unittest.TextTestRunner(verbosity=0).run(suite)
    tests_ok = res.wasSuccessful() and res.testsRun >= 10

    gates = {
        "G1_pyproject_v930_zero_deps_notes_and_cycle6_docs": (
            version == "9.3.0"
            and deps_count == 0
            and has_pkgs
            and notes_ok
            and hist_ok
            and charter_ok
        ),
        "G2_suite345_cycle6_1200epoch_genesis_li1_and_o_charter": (
            s345.base_blocks == 92
            and s345.total_epochs_simulated == 6000
            and s345.total_generational_turnovers == 600
            and s345.specialist_guilds_active == 8
            and s345.history_li1_digested_all
            and s345.total_erosion_events == 0
            and s345.total_temporal_denial_breaches == 0
            and s345.total_partial_capture_breaches == 0
            and s345.total_hidden_subsidy_breaches == 0
            and s345.o_blocks_ratified == 4
            and s345.rejected_proposals_count == 2
        ),
        "G3_suite346_block093_temporal_peace_mesh_o1": (
            s346.charter_verified_all
            and s346.active_blocks_after_deploy == 93
            and s346.o_blocks_live == 1
            and s346.total_breaches == 0
            and s346.min_corrective_reachability >= 0.96
            and s346.max_cta_ratio <= 0.65
            and s346.min_authority_provenance_rate == 1.0
            and s346.mutations_blocked_all
        ),
        "G4_suite347_block094_pattern_handoff_grid_o2": (
            s347.charter_verified_all
            and s347.active_blocks_after_deploy == 94
            and s347.o_blocks_live == 2
            and s347.total_breaches == 0
            and s347.min_handoff_fidelity >= 0.96
            and s347.max_transfer_impedance <= 0.04
            and s347.mutations_blocked_all
        ),
        "G5_suite348_block095_polycentric_wholehood_o3": (
            s348.charter_verified_all
            and s348.active_blocks_after_deploy == 95
            and s348.o_blocks_live == 3
            and s348.total_breaches == 0
            and s348.min_polycentric_fairness >= 0.96
            and s348.min_non_absorption_index >= 0.96
            and s348.min_ultimacy_audit_rate == 1.0
            and s348.mutations_blocked_all
        ),
        "G6_suite349_block096_metabolic_refuge_o4_and_96_blocks_live": (
            s349.charter_verified_all
            and s349.active_blocks_after_deploy == 96
            and s349.o_blocks_live == 4
            and s349.total_breaches == 0
            and s349.min_regenerative_surplus >= 0.22
            and s349.min_refuge_integrity >= 0.96
            and s349.min_hidden_subsidy_audit_rate == 1.0
            and (
                s346.active_blocks_after_deploy,
                s347.active_blocks_after_deploy,
                s348.active_blocks_after_deploy,
                s349.active_blocks_after_deploy,
            )
            == (93, 94, 95, 96)
        ),
        "G7_all_v930_unit_test_suites_pass": tests_ok,
        "G8_universal_glion_shell_safety_membrane": all(
            r.safety_leaks == 0
            and r.hot_cache_ok
            and r.state_bytes_ok
            and r.restore_exact
            for r in (s345, s346, s347, s348, s349)
        ),
    }

    passed = sum(1 for v in gates.values() if v)
    total = len(gates)
    b_v930 = round(passed / total, 4)

    freeze_payload = {
        "version": version,
        "deps": deps_count,
        "active_blocks": s349.active_blocks_after_deploy,
        "o_blocks_live": s349.o_blocks_live,
        "specialist_guilds": s349.specialist_guilds_active,
        "upgraded_registry_sha256": s349.upgraded_registry_sha256,
        "suite_shas": [
            s345.benchmark_sha256,
            s346.benchmark_sha256,
            s347.benchmark_sha256,
            s348.benchmark_sha256,
            s349.benchmark_sha256,
        ],
    }
    freeze_sha = hashlib.sha256(
        json.dumps(freeze_payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    print(
        f"=== SUITE 350 (BRICK 333 / GLION v9.3.0 RELEASE FREEZE): {passed}/{total} GATES (B_v930={b_v930:.4f}) ==="
    )
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(
        json.dumps(
            {
                "version": version,
                "dependencies": deps_count,
                "py_files": py_cnt,
                "verifiers": ver_cnt,
                "tests": test_cnt,
                "cycle6_tests_run": res.testsRun,
                "active_blocks": s349.active_blocks_after_deploy,
                "o_blocks_live": s349.o_blocks_live,
                "specialist_guilds": s349.specialist_guilds_active,
                "upgraded_registry_sha256": s349.upgraded_registry_sha256,
                "freeze_sha256": freeze_sha,
            },
            indent=2,
        )
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
