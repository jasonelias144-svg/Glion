#!/usr/bin/env python3
"""Suite 356 (Brick 339 / Glion v9.4.0 Century Release Freeze Verifier).

Audits `pyproject.toml` (`version = "9.4.0"`, `dependencies = []`, `doc_forge*`
and `sim_env*` package inclusion), `docs/RELEASE_NOTES_v9.4.0.md`, Cycle 7
charters & Codex integration protocol, runs all five Cycle 7 benchmarks
(Suites 351–355) and unit test suites (Bricks 334–338), verifies the 100-Block
registry hash chain (`BLOCK-001..BLOCK-100`, `j/k/l/m/n/o/p = 4/4`), emits a
deterministic `freeze_sha256`, and writes `docs/RELEASE_FREEZE_v940_b339.json`.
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

from sim_env.architects_block097_public_library_commons_benchmark_b335 import (
    run_architects_block097_benchmark,
)
from sim_env.architects_block098_kaggle48h_polyrhythm_benchmark_b336 import (
    run_architects_block098_benchmark,
)
from sim_env.architects_block099_ocean_telemetry_bridge_benchmark_b337 import (
    run_architects_block099_benchmark,
)
from sim_env.architects_block100_poly_intelligence_mesh_benchmark_b338 import (
    run_architects_block100_benchmark,
)
from sim_env.cycle7_kaggle48h_prep_and_ocean_siting_genesis_benchmark_b334 import (
    run_cycle7_genesis_benchmark,
)

PREV_FREEZE_SHA256 = "d9fe436818dc7d63"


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
    py_files = [
        p
        for p in root.rglob("*.py")
        if "__pycache__" not in p.parts and "public_library" not in p.parts
    ]
    verifiers = list(root.glob("verify_*.py"))
    tests = list((root / "tests").glob("test_*.py")) if (root / "tests").exists() else []
    return len(py_files), len(verifiers), len(tests)


def main() -> int:
    root = pathlib.Path(__file__).resolve().parent
    version, deps_count, has_pkgs = _audit_pyproject(root)
    py_cnt, ver_cnt, test_cnt = _audit_repo(root)

    required_docs = [
        root / "docs" / "RELEASE_NOTES_v9.4.0.md",
        root / "docs" / "PROJECT_HISTORY_LI2_DIGEST_b334.json",
        root / "docs" / "CONSENSUS_BLOCKS_P1_P4_b334.json",
        root / "docs" / "PUBLIC_LIBRARY_OPEN_WORLDS_ARCHIPELAGO_b334.json",
        root / "docs" / "OCEAN_BIOSPHERE_SITING_CHARTER_b334.json",
        root / "docs" / "Wayfarer-Commons-Integration-Protocol-v1.0.md",
    ]
    docs_ok = all(p.exists() and p.stat().st_size > 0 for p in required_docs)

    # Run all 5 Cycle 7 benchmarks (Suites 351-355)
    s351 = run_cycle7_genesis_benchmark()
    s352 = run_architects_block097_benchmark()
    s353 = run_architects_block098_benchmark()
    s354 = run_architects_block099_benchmark()
    s355 = run_architects_block100_benchmark()

    # Run all 5 Cycle 7 unit test suites (Bricks 334-338)
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for mod in (
        "tests.test_cycle7_kaggle48h_prep_and_ocean_siting_genesis_b334",
        "tests.test_architects_block097_public_library_commons_b335",
        "tests.test_architects_block098_kaggle48h_polyrhythm_b336",
        "tests.test_architects_block099_ocean_telemetry_bridge_b337",
        "tests.test_architects_block100_poly_intelligence_mesh_b338",
    ):
        suite.addTests(loader.loadTestsFromName(mod))
    res = unittest.TextTestRunner(verbosity=0).run(suite)
    tests_ok = res.wasSuccessful() and res.testsRun >= 11

    gates = {
        "G1_pyproject_v940_zero_deps_notes_and_cycle7_docs": (
            version == "9.4.0" and deps_count == 0 and has_pkgs and docs_ok
        ),
        "G2_suite351_cycle7_genesis_open_worlds_and_n3_siting": (
            s351.total_epochs == 7500
            and s351.public_library_open_worlds_files == 1792
            and s351.public_library_archipelago_files >= 75
            and s351.chosen_ocean_site_id == "OCEAN-N3"
            and s351.secondary_relay_face == "N4"
            and s351.total_safety_leaks == 0
        ),
        "G3_suite352_block097_public_library_commons_p1": (
            s352.charter_verified_all
            and s352.active_blocks_after_deploy == 97
            and s352.p_blocks_live == 1
            and s352.total_breaches == 0
            and s352.safety_leaks == 0
            and s352.mutations_blocked_all
        ),
        "G4_suite353_block098_kaggle48h_polyrhythm_p2": (
            s353.charter_verified_all
            and s353.wal_sqlite_resume_exact_all
            and s353.active_blocks_after_deploy == 98
            and s353.p_blocks_live == 2
            and s353.total_bins_simulated == 2880
            and s353.max_crash_resume_drift == 0.0
            and s353.total_breaches == 0
            and s353.safety_leaks == 0
        ),
        "G5_suite354_block099_ocean_telemetry_bridge_p3": (
            s354.charter_verified_all
            and s354.atlas_n3_n4_verified_all
            and s354.active_blocks_after_deploy == 99
            and s354.p_blocks_live == 3
            and s354.primary_node == "N3"
            and s354.relay_node == "N4"
            and s354.total_breaches == 0
            and s354.safety_leaks == 0
        ),
        "G6_suite355_block100_century_milestone_p4": (
            s355.charter_verified_all
            and s355.century_milestone_reached_all
            and s355.active_blocks_after_deploy == 100
            and s355.p_blocks_live == 4
            and s355.total_erosion_events == 0
            and s355.total_breaches == 0
            and s355.safety_leaks == 0
            and s355.unilateral_legislative_power is False
        ),
        "G7_all_cycle7_unit_tests_and_registry_chain": (
            tests_ok
            and s352.upgraded_registry_sha256 == "0da4b4b782cc9f8a"
            and s353.upgraded_registry_sha256 == "4f1071a03b4f8ec5"
            and s354.upgraded_registry_sha256 == "e35020d8cf2c0ed3"
            and s355.upgraded_registry_sha256 == "159395feaa956130"
        ),
    }

    freeze_payload = {
        "version": version,
        "brick": 339,
        "suite": 356,
        "prev_freeze_sha256": PREV_FREEZE_SHA256,
        "active_blocks": s355.active_blocks_after_deploy,
        "block_series_live": {"j": 4, "k": 4, "l": 4, "m": 4, "n": 4, "o": 4, "p": 4},
        "specialist_guilds_active": 8,
        "unilateral_legislative_power": False,
        "networkId": s354.network_id,
        "primary_ocean_node": s354.primary_node,
        "relay_ocean_node": s354.relay_node,
        "final_registry_sha256": s355.upgraded_registry_sha256,
        "suite_benchmarks": {
            "S351_B334": s351.benchmark_sha256,
            "S352_B335": s352.benchmark_sha256,
            "S353_B336": s353.benchmark_sha256,
            "S354_B337": s354.benchmark_sha256,
            "S355_B338": s355.benchmark_sha256,
        },
        "unit_tests_run": res.testsRun,
        "repo_counts": {"py_files": py_cnt, "verifiers": ver_cnt, "test_modules": test_cnt},
    }
    freeze_sha = hashlib.sha256(
        json.dumps(freeze_payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]
    freeze_payload["freeze_sha256"] = freeze_sha

    (root / "docs" / "RELEASE_FREEZE_v940_b339.json").write_text(
        json.dumps(freeze_payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    passed = sum(1 for v in gates.values() if v)
    total = len(gates)
    print(f"=== SUITE 356 (BRICK 339 / GLION v9.4.0 CENTURY RELEASE FREEZE): {passed}/{total} GATES ===")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(json.dumps(freeze_payload, indent=2))
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
