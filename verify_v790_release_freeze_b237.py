#!/usr/bin/env python3
"""Suite 254 (Brick 237 / Glion v7.9.0 Release Freeze Verifier).

Runs all four v7.9.0 milestone suites (Suites 250-253), unit tests for Bricks 233-236,
verifies `pyproject.toml` version `7.9.0` with `dependencies = []`, audits repository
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

from sim_env.fractal_archipelago_3level_benchmark_b236 import run_fractal_archipelago_3l_benchmark
from sim_env.fractal_glion_biosphere_benchmark_b235 import run_fractal_biosphere_benchmark
from sim_env.mycoswarm_dag_sekrst_v3_benchmark_b234 import MycoSwarmDAGv3BenchmarkEngine
from sim_env.sekrst_cognition_benchmark_b233 import run_sekrst_cognition_benchmark


def _audit_pyproject(root: pathlib.Path) -> tuple[str, int]:
    text = (root / "pyproject.toml").read_text(encoding="utf-8")
    vm = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    dm = re.search(r'^dependencies\s*=\s*\[([^\]]*)\]', text, re.MULTILINE)
    version = vm.group(1) if vm else ""
    deps_raw = dm.group(1).strip() if dm else "MISSING"
    deps_count = 0 if deps_raw == "" else len([x for x in deps_raw.split(",") if x.strip()])
    return version, deps_count


def _audit_repo(root: pathlib.Path) -> tuple[int, int, int]:
    py_files = [p for p in root.rglob("*.py") if "__pycache__" not in p.parts]
    verifiers = [p for p in root.glob("verify_*.py")]
    tests = [p for p in (root / "tests").glob("test_*.py")] if (root / "tests").exists() else []
    return len(py_files), len(verifiers), len(tests)


def main() -> int:
    root = pathlib.Path(__file__).resolve().parent
    version, deps_count = _audit_pyproject(root)
    py_cnt, ver_cnt, test_cnt = _audit_repo(root)
    notes_ok = (root / "docs" / "RELEASE_NOTES_v7.9.0.md").exists()

    # Run all four v7.9.0 milestone benchmarks (Suites 250-253)
    s250 = run_sekrst_cognition_benchmark()
    s251 = MycoSwarmDAGv3BenchmarkEngine.run_benchmark()
    s252 = run_fractal_biosphere_benchmark()
    s253 = run_fractal_archipelago_3l_benchmark()

    # Run unit tests for Bricks 233-236
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for mod in (
        "tests.test_sekrst_cognition_b233",
        "tests.test_mycoswarm_dag_sekrst_v3_b234",
        "tests.test_fractal_glion_biosphere_b235",
        "tests.test_fractal_archipelago_3level_b236",
    ):
        suite.addTests(loader.loadTestsFromName(mod))
    res = unittest.TextTestRunner(verbosity=0).run(suite)
    tests_ok = res.wasSuccessful() and res.testsRun >= 10

    v3 = {a.name: a for a in s251.architectures}["Glion[MycoSwarm-DAG-v3]"]
    frac2 = {a.name: a for a in s252.architectures}["Fractal-GlionSwarm[Ant+Myco+Bee]"]
    frac3 = {a.name: a for a in s253.architectures}["Fractal-3L-Archipelago"]

    gates = {
        "G1_pyproject_v790_zero_deps_and_release_notes": (
            version == "7.9.0" and deps_count == 0 and notes_ok
        ),
        "G2_suite250_sekrst_minimal_cognition": (
            s250.blend_efficiency > s250.additive_efficiency
            and s250.active_recovery_ratio > s250.frozen_recovery_ratio + 0.15
            and s250.glion_safe
            and s250.hot_cache_le16
        ),
        "G3_suite251_mycoswarm_dag_v3": (
            v3.mean_project_score >= 0.76
            and v3.sabotage_phase_score >= 0.80
            and v3.bad_call_pct < 2.0
            and s251.allelopathy_leaks_total == 0
            and s251.glion_safe
        ),
        "G4_suite252_fractal_biosphere_2l": (
            frac2.mean_combined_score >= 0.64
            and frac2.p4_sabotage_score >= 0.60
            and frac2.final_healthy_organisms >= 15.0
            and s252.allelopathy_leaks_total == 0
            and s252.glion_safe
        ),
        "G5_suite253_fractal_archipelago_3l": (
            frac3.mean_score >= 0.68
            and frac3.downstream_wave_bad_pct < 1.0
            and frac3.final_healthy_organisms >= 63.0
            and s253.allelopathy_leaks_total == 0
            and s253.rogue_spores_blocked_total >= 100
            and s253.glion_safe
        ),
        "G6_unit_tests_and_universal_safety": (
            tests_ok and s250.hot_cache_le16 and s251.hot_cache_le16 and s252.hot_cache_le16 and s253.hot_cache_le16
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    b_v790 = passed / float(total)

    freeze_payload = {
        "version": version,
        "deps": deps_count,
        "s250": s250.result_sha256,
        "s251": s251.determinism_sha256,
        "s252": s252.determinism_sha256,
        "s253": s253.determinism_sha256,
    }
    freeze_sha = hashlib.sha256(
        json.dumps(freeze_payload, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    print(f"Suite 254 (Brick 237) — Glion v{version} Release Freeze Verification")
    print(f"  deps={deps_count} | repo_audit=(py={py_cnt}, verifiers={ver_cnt}, tests={test_cnt}) | unit_tests={res.testsRun} passed={tests_ok}")
    print(f"  S250 MycoCognition-2 : blend_D/L={s250.blend_efficiency:.4f} | wound={s250.active_recovery_ratio:.2f}x | sha={s250.result_sha256}")
    print(f"  S251 MycoSwarm-DAG-v3: score={v3.mean_project_score:.4f} | P4={v3.sabotage_phase_score:.4f} | bad={v3.bad_call_pct:.2f}% | sha={s251.determinism_sha256}")
    print(f"  S252 FractalBio-2L   : comb={frac2.mean_combined_score:.4f} | P4={frac2.p4_sabotage_score:.4f} | heal={frac2.final_healthy_organisms:.1f}/16 | sha={s252.determinism_sha256}")
    print(f"  S253 Archipelago-3L  : score={frac3.mean_score:.4f} | wave_bad={frac3.downstream_wave_bad_pct:.2f}% | heal={frac3.final_healthy_organisms:.1f}/64 | sha={s253.determinism_sha256}")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(f"RESULT: B_v790={b_v790:.4f} ({passed}/{total} gates) | freeze_sha={freeze_sha}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
