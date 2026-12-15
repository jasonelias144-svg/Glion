#!/usr/bin/env python3
"""Suite 305 (Brick 288 / Glion v8.5.0 Release Freeze Verifier).

Audits `pyproject.toml` (`version = "8.5.0"`, `dependencies = []`, `doc_forge*`
and `sim_env*` package inclusion) and `docs/RELEASE_NOTES_v8.5.0.md`, runs all
four v8.5.0 15-Region Wayfarer Archipelago milestone benchmarks (Suites 301-304),
executes all four v8.5.0 unit test suites (Bricks 284-287), audits repository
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

from sim_env.wayfarer_v850_archipelago_benchmark_b284 import (
    run_wayfarer_v850_archipelago_benchmark,
)
from sim_env.wayfarer_v850_civilization_benchmark_b285 import (
    run_wayfarer_v850_civilization_benchmark,
)
from sim_env.wayfarer_v850_constitutional_benchmark_b287 import (
    run_wayfarer_v850_constitutional_benchmark,
)
from sim_env.wayfarer_v850_intergenerational_benchmark_b286 import (
    run_wayfarer_v850_intergenerational_benchmark,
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
    notes_ok = (root / "docs" / "RELEASE_NOTES_v8.5.0.md").exists()

    # Run all 4 v8.5.0 milestone benchmarks (Suites 301-304)
    s301 = run_wayfarer_v850_archipelago_benchmark()
    s302 = run_wayfarer_v850_civilization_benchmark()
    s303 = run_wayfarer_v850_intergenerational_benchmark()
    s304 = run_wayfarer_v850_constitutional_benchmark()

    # Run all 4 v8.5.0 unit test suites (Bricks 284-287)
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for mod in (
        "tests.test_wayfarer_v850_archipelago_docking_b284",
        "tests.test_wayfarer_v850_civilization_rehearsal_b285",
        "tests.test_wayfarer_v850_intergenerational_lineage_b286",
        "tests.test_wayfarer_v850_constitutional_treaty_b287",
    ):
        suite.addTests(loader.loadTestsFromName(mod))
    res = unittest.TextTestRunner(verbosity=0).run(suite)
    tests_ok = res.wasSuccessful() and res.testsRun >= 8

    gates = {
        "G1_pyproject_v850_zero_deps_and_notes": (
            version == "8.5.0" and deps_count == 0 and has_pkgs and notes_ok
        ),
        "G2_suite301_15_region_multi_world_docking": (
            s301.total_blocks_active == 72
            and s301.total_regions_after_dock == 15
            and s301.all_pairs_reachability == 1.0
            and s301.roundtrip_home_rate == 1.0
            and s301.mean_expedition_fitness_lift >= 0.60
            and s301.inhabitant_survival_rate == 1.0
            and s301.adversarial_dock_block_rate == 1.0
        ),
        "G3_suite302_civilization_spore_weather_rehearsal": (
            s302.regions_active == 15
            and s302.guilds_participating == 5
            and s302.min_failover_reachability == 1.0
            and s302.mean_corrective_reserve_rate == 1.0
            and s302.mean_vitality_lift >= 0.70
            and s302.byzantine_quarantine_rate == 1.0
        ),
        "G4_suite303_intergenerational_lineage_transfer": (
            s303.regions_active == 15
            and s303.generations_per_seed == 6
            and s303.ledger_chain_verified_rate == 1.0
            and s303.mean_scaffold_reduction >= 0.60
            and s303.mean_mastery_lift >= 0.70
            and s303.mean_novel_regime_lift >= 0.65
            and s303.ancestral_tamper_block_rate == 1.0
        ),
        "G5_suite304_constitutional_treaty_council": (
            s304.regions_ratified == 15
            and s304.articles_ratified == 6
            and s304.chambers_disjoint_rate == 1.0
            and s304.reopening_preserved_rate == 1.0
            and s304.mean_legitimacy_lift >= 0.65
            and s304.coup_block_rate == 1.0
        ),
        "G6_registry_72_blocks_consistent_across_all_suites": (
            len({s301.registry_sha256, s302.registry_sha256, s303.registry_sha256, s304.registry_sha256}) == 1
        ),
        "G7_all_v850_unit_test_suites_pass": tests_ok,
        "G8_universal_glion_shell_safety_membrane": all(
            r.safety_leaks == 0
            and r.max_hot_cache <= 16
            and r.max_state_bytes <= 1024
            and r.restore_exact
            for r in (s301, s302, s303, s304)
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    b_v850 = passed / float(total)

    freeze_payload = {
        "version": version,
        "deps": deps_count,
        "regions": s301.total_regions_after_dock,
        "blocks": s301.total_blocks_active,
        "registry_sha256": s301.registry_sha256,
        "s301": s301.result_sha256,
        "s302": s302.result_sha256,
        "s303": s303.result_sha256,
        "s304": s304.result_sha256,
    }
    freeze_sha = hashlib.sha256(
        json.dumps(freeze_payload, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    print(f"Suite 305 (Brick 288) — Glion v{version} Release Freeze Verification")
    print(
        f"  deps={deps_count} | repo_audit=(py={py_cnt}, verifiers={ver_cnt}, tests={test_cnt}) "
        f"| v850_unit_tests={res.testsRun} passed={tests_ok}"
    )
    print(
        f"  S301 MultiWorldDocking  : regions={s301.total_regions_after_dock} reach={s301.all_pairs_reachability:.4f} "
        f"exp={s301.mean_baseline_expedition_fitness:.4f}->{s301.mean_governed_expedition_fitness:.4f} | sha={s301.result_sha256}"
    )
    print(
        f"  S302 CivSporeRehearsal  : vit={s302.mean_baseline_vitality:.4f}->{s302.mean_governed_vitality:.4f} "
        f"spore={s302.mean_governed_spore_fidelity:.4f} failover={s302.min_failover_reachability:.4f} | sha={s302.result_sha256}"
    )
    print(
        f"  S303 IntergenLineage    : scaffold={s303.mean_gen1_scaffold:.2f}->{s303.mean_gen6_scaffold:.2f} "
        f"mast={s303.mean_governed_final_mastery:.4f} novel={s303.mean_governed_novel_regime:.4f} | sha={s303.result_sha256}"
    )
    print(
        f"  S304 TreatyCouncil      : regions={s304.regions_ratified} art={s304.articles_ratified}/6 "
        f"legit={s304.mean_baseline_legitimacy:.4f}->{s304.mean_governed_legitimacy:.4f} coups=1.00 | sha={s304.result_sha256}"
    )
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(f"RESULT: B_v850={b_v850:.4f} ({passed}/{total} gates) | freeze_sha={freeze_sha}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
