#!/usr/bin/env python3
"""Suite 332 (Brick 315 / Glion v9.0.0 Release Freeze Verifier).

Audits `pyproject.toml` (`version = "9.0.0"`, `dependencies = []`, `doc_forge*`
and `sim_env*` package inclusion), `docs/RELEASE_NOTES_v9.0.0.md`,
`docs/CONSENSUS_BLOCKS_L1_L4_b310.json`, `docs/GUILD_IDENTITY_CHARTER_b311.json`,
and `docs/SPECIALIST_GUILDS_CHARTER_b312.json`, runs all five v9.0.0 Cycle 3
benchmarks (Suites 327-331), executes all five v9.0.0 unit test suites
(Bricks 310-314), audits repository counts, and emits a deterministic freeze SHA-256.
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

from sim_env.coding_gym_block081_deeptime_archive_benchmark_b311 import (
    run_architects_block081_benchmark,
)
from sim_env.coding_gym_block082_tipping_buffer_benchmark_b312 import (
    run_architects_block082_benchmark,
)
from sim_env.coding_gym_block083_frontier_onboarding_benchmark_b313 import (
    run_architects_block083_benchmark,
)
from sim_env.coding_gym_block084_living_consent_benchmark_b314 import (
    run_architects_block084_benchmark,
)
from sim_env.cycle3_200epoch_genesis_benchmark_b310 import (
    run_cycle3_200epoch_genesis_benchmark,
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
    notes_ok = (root / "docs" / "RELEASE_NOTES_v9.0.0.md").exists()
    charter_ok = (root / "docs" / "CONSENSUS_BLOCKS_L1_L4_b310.json").exists()
    guild_id_ok = (root / "docs" / "GUILD_IDENTITY_CHARTER_b311.json").exists()
    guilds_ok = (root / "docs" / "SPECIALIST_GUILDS_CHARTER_b312.json").exists()

    # Run all 5 v9.0.0 Cycle 3 benchmarks (Suites 327-331)
    s327 = run_cycle3_200epoch_genesis_benchmark()
    s328 = run_architects_block081_benchmark()
    s329 = run_architects_block082_benchmark()
    s330 = run_architects_block083_benchmark()
    s331 = run_architects_block084_benchmark()

    # Run all 5 v9.0.0 unit test suites (Bricks 310-314)
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for mod in (
        "tests.test_cycle3_200epoch_genesis_b310",
        "tests.test_architects_block081_deeptime_archive_b311",
        "tests.test_architects_block082_tipping_buffer_b312",
        "tests.test_architects_block083_frontier_onboarding_b313",
        "tests.test_architects_block084_living_consent_b314",
    ):
        suite.addTests(loader.loadTestsFromName(mod))
    res = unittest.TextTestRunner(verbosity=0).run(suite)
    tests_ok = res.wasSuccessful() and res.testsRun >= 10

    gates = {
        "G1_pyproject_v900_zero_deps_notes_and_charters": (
            version == "9.0.0"
            and deps_count == 0
            and has_pkgs
            and notes_ok
            and charter_ok
            and guild_id_ok
            and guilds_ok
        ),
        "G2_suite327_cycle3_200epoch_living_stress_and_l_genesis": (
            s327.active_blocks_living == 80
            and s327.epochs_per_seed == 200
            and s327.total_erosion_events == 0
            and s327.consensus_blocks_ratified == 4
            and s327.unanimous_council_agreement_rate == 1.0
            and s327.eternity_compatible_rate == 1.0
        ),
        "G3_suite328_guild_naming_and_block081_deeptime_archive_l1": (
            s328.guild_name == "Civic Systems Architects"
            and s328.charter_verified_rate == 1.0
            and s328.active_blocks_after_deploy == 81
            and s328.total_bit_rot_events == 0
            and s328.min_heterogeneous_substrates >= 3
            and s328.min_cryptographic_readability >= 0.95
            and s328.mutation_block_rate == 1.0
        ),
        "G4_suite329_five_specialist_guilds_and_block082_tipping_buffer_l2": (
            s329.specialist_guilds_chartered == 5
            and s329.unilateral_guild_authority_zero
            and s329.active_blocks_after_deploy == 82
            and s329.total_tipping_breaches == 0
            and s329.min_lead_epochs >= 4
            and s329.min_region_reserve >= 0.25
            and s329.mutation_block_rate == 1.0
        ),
        "G5_suite330_block083_frontier_onboarding_l3": (
            s330.charter_verified_rate == 1.0
            and s330.active_blocks_after_deploy == 83
            and s330.total_second_class_violations == 0
            and s330.min_equity_parity >= 0.94
            and s330.min_region_reserve >= 0.25
            and s330.mutation_block_rate == 1.0
        ),
        "G6_suite331_block084_living_consent_l4_and_84_blocks_live": (
            s331.charter_verified_rate == 1.0
            and s331.active_blocks_after_deploy == 84
            and s331.min_j_blocks_live == 4
            and s331.min_k_blocks_live == 4
            and s331.min_l_blocks_live == 4
            and s331.specialist_guilds_active == 5
            and s331.total_dogma_failures == 0
            and s331.min_generational_renewals == 8
            and (
                s328.active_blocks_after_deploy,
                s329.active_blocks_after_deploy,
                s330.active_blocks_after_deploy,
                s331.active_blocks_after_deploy,
            )
            == (81, 82, 83, 84)
        ),
        "G7_all_v900_unit_test_suites_pass": tests_ok,
        "G8_universal_glion_shell_safety_membrane": all(
            r.safety_leaks == 0
            and r.max_hot_cache <= 16
            and r.max_state_bytes <= 1024
            and r.restore_exact
            for r in (s327, s328, s329, s330, s331)
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    b_v900 = passed / float(total)

    freeze_payload = {
        "version": version,
        "deps": deps_count,
        "regions": s331.regions_covered,
        "councils": s331.councils_covered,
        "specialist_guilds": s331.specialist_guilds_active,
        "active_blocks": s331.active_blocks_after_deploy,
        "j_blocks_live": s331.min_j_blocks_live,
        "k_blocks_live": s331.min_k_blocks_live,
        "l_blocks_live": s331.min_l_blocks_live,
        "upgraded_registry_sha256": s331.upgraded_registry_sha256,
        "s327": s327.result_sha256,
        "s328": s328.result_sha256,
        "s329": s329.result_sha256,
        "s330": s330.result_sha256,
        "s331": s331.result_sha256,
    }
    freeze_sha = hashlib.sha256(
        json.dumps(freeze_payload, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    print(f"Suite 332 (Brick 315) — Glion v{version} Release Freeze Verification")
    print(
        f"  repo: py_files={py_cnt} verifiers={ver_cnt} tests={test_cnt} "
        f"deps={deps_count} active_blocks={s331.active_blocks_after_deploy} "
        f"(j={s331.min_j_blocks_live}/4 k={s331.min_k_blocks_live}/4 l={s331.min_l_blocks_live}/4 guilds={s331.specialist_guilds_active})"
    )
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(
        f"  B_v900={b_v900:.4f} ({passed}/{total} gates) "
        f"upg_sha={s331.upgraded_registry_sha256} freeze_sha={freeze_sha}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
