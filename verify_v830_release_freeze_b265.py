#!/usr/bin/env python3
"""Suite 282 (Brick 265 / Glion v8.3.0 Release Freeze Verifier).

Runs all six v8.3.0 Fractal Community World-Building & Ecosystem Enrichment
milestone suites (Suites 276-281), unit tests for Bricks 259-264, verifies
`pyproject.toml` version `8.3.0` with `dependencies = []` and
`community_forge*` package inclusion, audits repository counts, and emits a
deterministic freeze SHA-256.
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

from sim_env.community_world_assembler_benchmark_b260 import run_community_world_assembler_benchmark
from sim_env.community_world_enrichment_benchmark_b264 import run_community_world_enrichment_benchmark
from sim_env.fractal_brick_guild_benchmark_b259 import run_fractal_brick_guild_benchmark
from sim_env.recursive_world_refinement_benchmark_b262 import run_recursive_world_refinement_benchmark
from sim_env.second_world_abyss_benchmark_b263 import run_second_world_abyss_benchmark
from sim_env.wayfarer_world_docking_benchmark_b261 import run_wayfarer_world_docking_benchmark


def _audit_pyproject(root: pathlib.Path) -> tuple[str, int, bool]:
    text = (root / "pyproject.toml").read_text(encoding="utf-8")
    vm = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    dm = re.search(r'^dependencies\s*=\s*\[([^\]]*)\]', text, re.MULTILINE)
    version = vm.group(1) if vm else ""
    deps_raw = dm.group(1).strip() if dm else "MISSING"
    deps_count = 0 if deps_raw == "" else len([x for x in deps_raw.split(",") if x.strip()])
    has_pkg = '"community_forge*"' in text
    return version, deps_count, has_pkg


def _audit_repo(root: pathlib.Path) -> tuple[int, int, int]:
    py_files = [p for p in root.rglob("*.py") if "__pycache__" not in p.parts]
    verifiers = [p for p in root.glob("verify_*.py")]
    tests = [p for p in (root / "tests").glob("test_*.py")] if (root / "tests").exists() else []
    return len(py_files), len(verifiers), len(tests)


def main() -> int:
    root = pathlib.Path(__file__).resolve().parent
    version, deps_count, has_pkg = _audit_pyproject(root)
    py_cnt, ver_cnt, test_cnt = _audit_repo(root)
    notes_ok = (root / "docs" / "RELEASE_NOTES_v8.3.0.md").exists()

    # Run all six v8.3.0 milestone benchmarks (Suites 276-281)
    s276 = run_fractal_brick_guild_benchmark()
    s277 = run_community_world_assembler_benchmark()
    s278 = run_wayfarer_world_docking_benchmark()
    s279 = run_recursive_world_refinement_benchmark()
    s280 = run_second_world_abyss_benchmark()
    s281 = run_community_world_enrichment_benchmark()

    # Run unit tests for Bricks 259-264
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for mod in (
        "tests.test_fractal_brick_guild_b259",
        "tests.test_community_world_assembler_b260",
        "tests.test_wayfarer_world_docking_b261",
        "tests.test_recursive_world_refinement_b262",
        "tests.test_second_world_abyss_b263",
        "tests.test_community_world_enrichment_b264",
    ):
        suite.addTests(loader.loadTestsFromName(mod))
    res = unittest.TextTestRunner(verbosity=0).run(suite)
    tests_ok = res.wasSuccessful() and res.testsRun >= 12

    gates = {
        "G1_pyproject_v830_zero_deps_pkg_and_notes": (
            version == "8.3.0" and deps_count == 0 and has_pkg and notes_ok
        ),
        "G2_suite276_fractal_brick_guild": (
            s276.guild_completion_rate == 1.0
            and s276.distinct_contributors == 4
            and s276.guild_completion_rate >= s276.lone_coder_completion_rate + 0.40
            and s276.repair_recovery_rate == 1.0
            and s276.saboteur_quarantine_rate == 1.0
            and s276.restore_exact_match
            and s276.glion_safe
        ),
        "G3_suite277_community_world_assembler": (
            s277.assembly_pass_rate == 1.0
            and s277.live_tick_verified_rate == 1.0
            and s277.mdl_optimized_rate == 1.0
            and s277.mean_ast_nodes_saved >= 20.0
            and s277.incomplete_blocked_rate == 1.0
            and s277.tamper_blocked_rate == 1.0
            and s277.membrane_blocked_rate == 1.0
            and s277.restore_exact_match
            and s277.glion_safe
        ),
        "G4_suite278_wayfarer_world_docking": (
            s278.dock_success_rate == 1.0
            and s278.total_regions_after_dock == 10
            and s278.all_pairs_reachability == 1.0
            and s278.roundtrip_home_ok
            and s278.inhabitant_survival_rate == 1.0
            and s278.inhabited_fitness >= 0.90
            and s278.fitness_gain >= 0.65
            and s278.tampered_dock_rejected_rate == 1.0
            and s278.rogue_handshake_blocked_rate == 1.0
            and s278.restore_exact_match
            and s278.glion_safe
        ),
        "G5_suite279_recursive_world_refinement": (
            s279.upgrade_success_rate == 1.0
            and s279.lineage_verified
            and s279.v2_cyclone_survival == 1.0
            and s279.v2_cyclone_survival > s279.v1_cyclone_survival + 0.50
            and s279.v2_cyclone_fitness >= 0.92
            and s279.recursive_fitness_gain >= 0.55
            and s279.adversarial_v2_blocked_rate == 1.0
            and s279.v2_reachability == 1.0
            and s279.v2_rogue_quarantine_rate == 1.0
            and s279.restore_exact_match
            and s279.glion_safe
        ),
        "G6_suite280_second_world_abyss_forge": (
            s280.guild_completion_rate == 1.0
            and s280.repairs_recovered_total == 10
            and s280.saboteurs_blocked_total == 10
            and s280.mean_ast_saved >= 20.0
            and s280.total_wayfarer_regions == 11
            and s280.all_pairs_reachability == 1.0
            and s280.cross_world_transit_rate == 1.0
            and s280.v1_megaplume_survival == 0.0
            and s280.v2_megaplume_survival == 1.0
            and s280.v2_megaplume_fitness >= 0.95
            and s280.adversarial_v2_blocked_rate == 1.0
            and s280.restore_exact_match
            and s280.glion_safe
        ),
        "G7_suite281_community_world_enrichment": (
            s281.enrichment_completion_rate == 1.0
            and s281.repairs_recovered_total == 10
            and s281.saboteurs_blocked_total == 10
            and s281.mean_ast_saved >= 20.0
            and s281.membrane_blocked_rate == 1.0
            and s281.worlds_improved_count == 4
            and s281.enriched_vitality >= 0.92
            and s281.vitality_gain >= 0.80
            and s281.restore_exact_match
            and s281.glion_safe
        ),
        "G8_unit_tests_and_universal_safety": (
            tests_ok
            and all(
                s.hot_cache_le16 and s.state_bytes <= 1024
                for s in (s276, s277, s278, s279, s280, s281)
            )
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    b_v830 = passed / float(total)

    freeze_payload = {
        "version": version,
        "deps": deps_count,
        "s276": s276.result_sha256,
        "s277": s277.result_sha256,
        "s278": s278.result_sha256,
        "s279": s279.result_sha256,
        "s280": s280.result_sha256,
        "s281": s281.result_sha256,
    }
    freeze_sha = hashlib.sha256(
        json.dumps(freeze_payload, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    print(f"Suite 282 (Brick 265) — Glion v{version} Release Freeze Verification")
    print(
        f"  deps={deps_count} | repo_audit=(py={py_cnt}, verifiers={ver_cnt}, tests={test_cnt}) "
        f"| unit_tests={res.testsRun} passed={tests_ok}"
    )
    print(
        f"  S276 FractalBrickGuild   : done={s276.guild_completion_rate:.2f} vs lone={s276.lone_coder_completion_rate:.2f} "
        f"| authors={s276.distinct_contributors}/4 | sha={s276.result_sha256}"
    )
    print(
        f"  S277 CommunityAssembler  : pass={s277.assembly_pass_rate:.2f} | ast=-{s277.mean_ast_nodes_saved:.1f} "
        f"| mem_blk={s277.membrane_blocked_rate:.2f} | sha={s277.result_sha256}"
    )
    print(
        f"  S278 WayfarerDocking     : regions={s278.total_regions_after_dock} | surv={s278.inhabitant_survival_rate:.2f} "
        f"| gain=+{s278.fitness_gain:.4f} | sha={s278.result_sha256}"
    )
    print(
        f"  S279 RecursiveRefinement : cyc_surv={s279.v1_cyclone_survival:.2f}->{s279.v2_cyclone_survival:.2f} "
        f"| gain=+{s279.recursive_fitness_gain:.4f} | sha={s279.result_sha256}"
    )
    print(
        f"  S280 SecondWorldAbyss    : regions={s280.total_wayfarer_regions} | transit={s280.cross_world_transit_rate:.2f} "
        f"| mega_surv={s280.v1_megaplume_survival:.2f}->{s280.v2_megaplume_survival:.2f} | sha={s280.result_sha256}"
    )
    print(
        f"  S281 WorldEnrichment     : worlds={s281.worlds_improved_count}/4 | vit={s281.baseline_vitality:.4f}->{s281.enriched_vitality:.4f} "
        f"(+{s281.vitality_gain:.4f}) | sha={s281.result_sha256}"
    )
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(f"RESULT: B_v830={b_v830:.4f} ({passed}/{total} gates) | freeze_sha={freeze_sha}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
