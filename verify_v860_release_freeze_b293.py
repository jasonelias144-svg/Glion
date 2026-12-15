#!/usr/bin/env python3
"""Suite 310 (Brick 293 / Glion v8.6.0 Release Freeze Verifier).

Audits `pyproject.toml` (`version = "8.6.0"`, `dependencies = []`, `doc_forge*`
and `sim_env*` package inclusion) and `docs/RELEASE_NOTES_v8.6.0.md`, runs all
four v8.6.0 Councils & Cross-World Governance milestone benchmarks (Suites 306-309),
executes all four v8.6.0 unit test suites (Bricks 289-292), audits repository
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

from sim_env.cross_world_adversarial_coalition_veto_benchmark_b291 import (
    run_adversarial_coalition_veto_benchmark,
)
from sim_env.cross_world_commons_treasury_benchmark_b290 import (
    run_commons_treasury_council_benchmark,
)
from sim_env.cross_world_defeater_tribunal_benchmark_b289 import (
    run_federated_defeater_tribunal_benchmark,
)
from sim_env.cross_world_federation_amendment_benchmark_b292 import (
    run_federation_amendment_benchmark,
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
    notes_ok = (root / "docs" / "RELEASE_NOTES_v8.6.0.md").exists()

    # Run all 4 v8.6.0 milestone benchmarks (Suites 306-309)
    s306 = run_federated_defeater_tribunal_benchmark()
    s307 = run_commons_treasury_council_benchmark()
    s308 = run_adversarial_coalition_veto_benchmark()
    s309 = run_federation_amendment_benchmark()

    # Run all 4 v8.6.0 unit test suites (Bricks 289-292)
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for mod in (
        "tests.test_cross_world_defeater_tribunal_b289",
        "tests.test_cross_world_commons_treasury_b290",
        "tests.test_cross_world_adversarial_coalition_veto_b291",
        "tests.test_cross_world_federation_amendment_b292",
    ):
        suite.addTests(loader.loadTestsFromName(mod))
    res = unittest.TextTestRunner(verbosity=0).run(suite)
    tests_ok = res.wasSuccessful() and res.testsRun >= 8

    gates = {
        "G1_pyproject_v860_zero_deps_and_notes": (
            version == "8.6.0" and deps_count == 0 and has_pkgs and notes_ok
        ),
        "G2_suite306_federated_defeater_tribunal": (
            s306.total_blocks_active == 72
            and s306.regions_in_jurisdiction == 15
            and s306.mean_triage_accuracy == 1.0
            and s306.mean_dissenting_standing_rate == 1.0
            and s306.precedent_ledger_verified_rate == 1.0
            and s306.mean_legitimacy_lift >= 0.65
        ),
        "G3_suite307_commons_treasury_council": (
            s307.regions_covered == 15
            and s307.quarters_per_seed == 12
            and s307.reserve_floor_intact_rate == 1.0
            and s307.min_reserve_ratio >= 0.25
            and s307.mutual_aid_delivery_rate == 1.0
            and s307.zombie_sunset_rate == 1.0
            and s307.raid_block_rate == 1.0
            and s307.treasury_ledger_verified_rate == 1.0
            and s307.mean_solvency_lift >= 0.65
        ),
        "G4_suite308_adversarial_coalition_veto_council": (
            s308.regions_covered == 15
            and s308.campaigns_per_seed == 8
            and s308.adversarial_block_rate == 1.0
            and s308.legitimate_pass_rate == 1.0
            and s308.emergency_sunset_rate == 1.0
            and s308.max_emergency_duration_epochs <= 2
            and s308.override_block_rate == 1.0
            and s308.veto_ledger_verified_rate == 1.0
            and s308.mean_resilience_lift >= 0.65
        ),
        "G5_suite309_federation_admission_amendment_council": (
            s309.regions_covered == 15
            and s309.proceedings_per_seed == 8
            and s309.proceeding_accuracy == 1.0
            and s309.eternity_shield_rate == 1.0
            and s309.peaceful_exit_standing_rate == 1.0
            and s309.attack_block_rate == 1.0
            and s309.charter_ledger_verified_rate == 1.0
            and s309.mean_durability_lift >= 0.65
        ),
        "G6_registry_72_blocks_consistent_across_all_suites": (
            len({s306.registry_sha256, s307.registry_sha256, s308.registry_sha256, s309.registry_sha256}) == 1
        ),
        "G7_all_v860_unit_test_suites_pass": tests_ok,
        "G8_universal_glion_shell_safety_membrane": all(
            r.safety_leaks == 0
            and r.max_hot_cache <= 16
            and r.max_state_bytes <= 1024
            and r.restore_exact
            for r in (s306, s307, s308, s309)
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    b_v860 = passed / float(total)

    freeze_payload = {
        "version": version,
        "deps": deps_count,
        "regions": s306.regions_in_jurisdiction,
        "blocks": s306.total_blocks_active,
        "registry_sha256": s306.registry_sha256,
        "s306": s306.result_sha256,
        "s307": s307.result_sha256,
        "s308": s308.result_sha256,
        "s309": s309.result_sha256,
    }
    freeze_sha = hashlib.sha256(
        json.dumps(freeze_payload, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    print(f"Suite 310 (Brick 293) — Glion v{version} Release Freeze Verification")
    print(
        f"  deps={deps_count} | repo_audit=(py={py_cnt}, verifiers={ver_cnt}, tests={test_cnt}) "
        f"| v860_unit_tests={res.testsRun} passed={tests_ok}"
    )
    print(
        f"  S306 DefeaterTribunal   : triage={s306.mean_triage_accuracy:.4f} standing={s306.mean_dissenting_standing_rate:.2f} "
        f"legit={s306.mean_baseline_legitimacy:.4f}->{s306.mean_governed_legitimacy:.4f} | sha={s306.result_sha256}"
    )
    print(
        f"  S307 CommonsTreasury    : reserve={s307.reserve_floor_intact_rate:.2f}(min={s307.min_reserve_ratio:.4f}) "
        f"solv={s307.mean_baseline_solvency:.4f}->{s307.mean_governed_solvency:.4f} raids=1.00 | sha={s307.result_sha256}"
    )
    print(
        f"  S308 CoalitionVeto      : adv_blk={s308.adversarial_block_rate:.2f} legit={s308.legitimate_pass_rate:.2f} "
        f"sunset={s308.emergency_sunset_rate:.2f}(max={s308.max_emergency_duration_epochs}) resil={s308.mean_baseline_resilience:.4f}->{s308.mean_governed_resilience:.4f} | sha={s308.result_sha256}"
    )
    print(
        f"  S309 FederationCharter  : acc={s309.proceeding_accuracy:.4f} eternity={s309.eternity_shield_rate:.2f} "
        f"exit={s309.peaceful_exit_standing_rate:.2f} dur={s309.mean_baseline_durability:.4f}->{s309.mean_governed_durability:.4f} | sha={s309.result_sha256}"
    )
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(f"RESULT: B_v860={b_v860:.4f} ({passed}/{total} gates) | freeze_sha={freeze_sha}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
