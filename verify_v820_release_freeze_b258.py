#!/usr/bin/env python3
"""Suite 275 (Brick 258 / Glion v8.2.0 Release Freeze Verifier).

Runs all six v8.2.0 3D Living Geometry World & Living Crystal Gateway milestone
suites (Suites 269-274), unit tests for Bricks 252-257, verifies `pyproject.toml`
version `8.2.0` with `dependencies = []` and `geometry_world*` package inclusion,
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

from sim_env.geopoint_living_line_benchmark_b252 import run_geopoint_living_line_benchmark
from sim_env.living_crystal_gateway_benchmark_b257 import run_living_crystal_gateway_benchmark
from sim_env.overseer_3d_architecture_benchmark_b255 import run_overseer_3d_architecture_benchmark
from sim_env.polyhedral_morphogenesis_benchmark_b253 import run_polyhedral_morphogenesis_benchmark
from sim_env.self_evolving_line_relations_benchmark_b254 import run_self_evolving_line_relations_benchmark
from sim_env.wayfarer_portals_crystal_cave_benchmark_b256 import run_wayfarer_portals_crystal_cave_benchmark


def _audit_pyproject(root: pathlib.Path) -> tuple[str, int, bool]:
    text = (root / "pyproject.toml").read_text(encoding="utf-8")
    vm = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    dm = re.search(r'^dependencies\s*=\s*\[([^\]]*)\]', text, re.MULTILINE)
    version = vm.group(1) if vm else ""
    deps_raw = dm.group(1).strip() if dm else "MISSING"
    deps_count = 0 if deps_raw == "" else len([x for x in deps_raw.split(",") if x.strip()])
    has_pkg = '"geometry_world*"' in text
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
    notes_ok = (root / "docs" / "RELEASE_NOTES_v8.2.0.md").exists()

    # Run all six v8.2.0 milestone benchmarks (Suites 269-274)
    s269 = run_geopoint_living_line_benchmark()
    s270 = run_polyhedral_morphogenesis_benchmark()
    s271 = run_self_evolving_line_relations_benchmark()
    s272 = run_overseer_3d_architecture_benchmark()
    s273 = run_wayfarer_portals_crystal_cave_benchmark()
    s274 = run_living_crystal_gateway_benchmark()

    # Run unit tests for Bricks 252-257
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for mod in (
        "tests.test_geopoint_living_line_b252",
        "tests.test_polyhedral_morphogenesis_b253",
        "tests.test_self_evolving_line_relations_b254",
        "tests.test_overseer_3d_architecture_b255",
        "tests.test_wayfarer_portals_crystal_cave_b256",
        "tests.test_living_crystal_gateway_b257",
    ):
        suite.addTests(loader.loadTestsFromName(mod))
    res = unittest.TextTestRunner(verbosity=0).run(suite)
    tests_ok = res.wasSuccessful() and res.testsRun >= 12

    gates = {
        "G1_pyproject_v820_zero_deps_pkg_and_notes": (
            version == "8.2.0" and deps_count == 0 and has_pkg and notes_ok
        ),
        "G2_suite269_geopoint_living_line": (
            s269.connection_speedup_ratio >= 5.0
            and s269.max_line_multiplicity >= 3
            and s269.coverage_after_spawn > s269.coverage_before_spawn
            and s269.rogue_quarantine_rate == 1.0
            and s269.restore_exact_match
            and s269.glion_safe
        ),
        "G3_suite270_polyhedral_morphogenesis": (
            s270.all_euler_chi_two
            and s270.rigid_shell_shapes_pass
            and (not s270.dodeca_unbraced_rigid)
            and s270.dodeca_braced_rigid
            and s270.geodesic_phase_coherence >= 0.85
            and s270.heal_euler_restored
            and s270.restore_exact_match
            and s270.glion_safe
        ),
        "G4_suite271_self_evolving_line_relations": (
            s271.gen1_accepted
            and s271.gen2_mdl_accepted
            and s271.gen2_ast_reduction >= 10
            and s271.mse_speedup_ratio >= 5.0
            and s271.adversarial_blocked_rate == 1.0
            and s271.lineage_auditable
            and s271.restore_exact_match
            and s271.glion_safe
        ),
        "G5_suite272_overseer_3d_architecture": (
            s272.all_modules_chi_two
            and s272.all_modules_rigid
            and s272.bridge_law_generation == 2
            and s272.security_blocked_rate == 1.0
            and s272.full_integrity_score >= 0.92
            and s272.integrity_gain >= 0.45
            and s272.restore_exact_match
            and s272.glion_safe
        ),
        "G6_suite273_wayfarer_portals_crystal_cave": (
            s273.all_pairs_reachability == 1.0
            and s273.bidirectional_roundtrips_ok
            and s273.distinct_lattices_grown == 4
            and s273.both_chambers_grown
            and s273.fitness_gain >= 0.45
            and s273.rogue_portal_quarantine_rate == 1.0
            and s273.restore_exact_match
            and s273.glion_safe
        ),
        "G7_suite274_living_crystal_gateway": (
            s274.constructed_open_crystals == 4
            and s274.constructed_stacked_layers == 16
            and s274.fractured_open_crystals <= 1
            and s274.healed_open_crystals == 4
            and s274.all_species_roundtrip_rate == 1.0
            and s274.rogue_prism_quarantine_rate == 1.0
            and s274.restore_exact_match
            and s274.glion_safe
        ),
        "G8_unit_tests_and_universal_safety": (
            tests_ok
            and all(s.hot_cache_le16 and s.state_bytes <= 1024 for s in (s269, s270, s271, s272, s273, s274))
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    b_v820 = passed / float(total)

    freeze_payload = {
        "version": version,
        "deps": deps_count,
        "s269": s269.result_sha256,
        "s270": s270.result_sha256,
        "s271": s271.result_sha256,
        "s272": s272.result_sha256,
        "s273": s273.result_sha256,
        "s274": s274.result_sha256,
    }
    freeze_sha = hashlib.sha256(
        json.dumps(freeze_payload, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    print(f"Suite 275 (Brick 258) — Glion v{version} Release Freeze Verification")
    print(f"  deps={deps_count} | repo_audit=(py={py_cnt}, verifiers={ver_cnt}, tests={test_cnt}) | unit_tests={res.testsRun} passed={tests_ok}")
    print(f"  S269 GeoPointLivingLine  : speedup={s269.connection_speedup_ratio:.1f}x | cov={s269.coverage_before_spawn:.2f}->{s269.coverage_after_spawn:.2f} | sha={s269.result_sha256}")
    print(f"  S270 PolyhedralMorph     : chi2={s270.all_euler_chi_two} | red={s270.mean_morph_error_reduction:.1f}x | coh={s270.geodesic_phase_coherence:.4f} | sha={s270.result_sha256}")
    print(f"  S271 SelfEvolvingLines   : gen2_ast=-{s271.gen2_ast_reduction} | speedup={s271.mse_speedup_ratio:.1f}x | adv_blk={s271.adversarial_blocked_rate:.2f} | sha={s271.result_sha256}")
    print(f"  S272 Overseer3DArch      : B_arch={s272.full_integrity_score:.4f} vs {s272.baseline_integrity_score:.4f} | pts={s272.total_glion_points} | sha={s272.result_sha256}")
    print(f"  S273 PortalsCrystalCave  : reach={s273.all_pairs_reachability:.2f} | lattices={s273.distinct_lattices_grown}/4 | gain=+{s273.fitness_gain:.4f} | sha={s273.result_sha256}")
    print(f"  S274 LivingCrystalGate   : open={s274.constructed_open_crystals}/4 | dmg={s274.fractured_open_crystals}/4->heal={s274.healed_open_crystals}/4 | bw={s274.evolved_aperture_bandwidth:.2f} | sha={s274.result_sha256}")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(f"RESULT: B_v820={b_v820:.4f} ({passed}/{total} gates) | freeze_sha={freeze_sha}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
