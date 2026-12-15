#!/usr/bin/env python3
"""Suite 300 (Brick 283 / Glion v8.4.0 Release Freeze Verifier).

Audits `pyproject.toml` (`version = "8.4.0"`, `dependencies = []`, `doc_forge*`
package inclusion) and `docs/RELEASE_NOTES_v8.4.0.md`, runs the v8.4.0
Document-to-Code Knowledge Distillation & Cross-Ecosystem milestone benchmarks
(including all 72 cumulative Blocks across 8 source documents and 4 new
simulation worlds), executes all 17 v8.4.0 unit test suites (Bricks 266-282),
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

from sim_env.codex_distiller_benchmark_b266 import run_codex_distiller_benchmark
from sim_env.lrl5_cross_ecosystem_benchmark_b279 import (
    run_lrl5_cross_ecosystem_benchmark,
)
from sim_env.lrl5_cross_ecosystem_wave2_benchmark_b280 import (
    run_lrl5_cross_ecosystem_wave2_benchmark,
)
from sim_env.lrl6_cross_ecosystem_benchmark_b281 import (
    run_lrl6_cross_ecosystem_wave1_benchmark,
)
from sim_env.lrl6_cross_ecosystem_wave2_benchmark_b282 import (
    run_lrl6_cross_ecosystem_wave2_benchmark,
)


def _audit_pyproject(root: pathlib.Path) -> tuple[str, int, bool]:
    text = (root / "pyproject.toml").read_text(encoding="utf-8")
    vm = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    dm = re.search(r'^dependencies\s*=\s*\[([^\]]*)\]', text, re.MULTILINE)
    version = vm.group(1) if vm else ""
    deps_raw = dm.group(1).strip() if dm else "MISSING"
    deps_count = 0 if deps_raw == "" else len([x for x in deps_raw.split(",") if x.strip()])
    has_pkg = '"doc_forge*"' in text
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
    notes_ok = (root / "docs" / "RELEASE_NOTES_v8.4.0.md").exists()

    # Run v8.4.0 anchor milestone benchmarks (Distiller + all 4 Cross-Ecosystem Worlds & 72-Block chain)
    s283 = run_codex_distiller_benchmark()
    s296 = run_lrl5_cross_ecosystem_benchmark(live_lrl5_path=None)
    s297 = run_lrl5_cross_ecosystem_wave2_benchmark(live_lrl5_path=None)
    s298 = run_lrl6_cross_ecosystem_wave1_benchmark(live_lrl6_path=None)
    s299 = run_lrl6_cross_ecosystem_wave2_benchmark(live_lrl6_path=None)

    # Run all 17 v8.4.0 unit test modules (Bricks 266-282)
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    v840_test_modules = (
        "tests.test_codex_distiller_b266",
        "tests.test_codex_blocks_guild_b267",
        "tests.test_codex_wave2_blocks_b268",
        "tests.test_lrl_cadence_blocks_b269",
        "tests.test_lrl_wave2_blocks_b270",
        "tests.test_lrl1_typed_dynamics_blocks_b271",
        "tests.test_lrl1_wave2_blocks_b272",
        "tests.test_lrl2_contract_bridge_blocks_b273",
        "tests.test_lrl2_wave2_blocks_b274",
        "tests.test_lrl3_core_spec_blocks_b275",
        "tests.test_lrl3_wave2_blocks_b276",
        "tests.test_lrl4_adversarial_freeze_blocks_b277",
        "tests.test_lrl4_wave2_blocks_b278",
        "tests.test_lrl5_cross_ecosystem_wave1_b279",
        "tests.test_lrl5_cross_ecosystem_wave2_b280",
        "tests.test_lrl6_cross_ecosystem_wave1_b281",
        "tests.test_lrl6_cross_ecosystem_wave2_b282",
    )
    for mod in v840_test_modules:
        suite.addTests(loader.loadTestsFromName(mod))
    res = unittest.TextTestRunner(verbosity=0).run(suite)
    tests_ok = res.wasSuccessful() and res.testsRun >= 34

    gates = {
        "G1_pyproject_v840_zero_deps_doc_forge_and_notes": (
            version == "8.4.0" and deps_count == 0 and has_pkg and notes_ok
        ),
        "G2_suite283_codex_streaming_distiller": (
            s283.provenance_verified_rate == 1.0
            and s283.hallucination_rejected_rate == 1.0
            and s283.injection_blocked_rate == 1.0
            and s283.score_lift >= 0.45
            and s283.restore_exact_match
            and s283.glion_safe
        ),
        "G3_suite296_lrl5_wave1_polyphonic_polis_world": (
            s296.total_blocks_registered == 54
            and s296.mean_provenance_accuracy == 1.0
            and s296.mean_polis_governed_integrity > s296.mean_polis_baseline_integrity + 0.55
            and s296.total_polis_tragic_losses_prevented >= 20
            and s296.safety_leaks == 0
            and s296.restore_exact
        ),
        "G4_suite297_lrl5_wave2_contrapunctus_world": (
            s297.total_blocks_registered == 60
            and s297.lrl5_total_blocks == 12
            and s297.mean_contrapunctus_governed_coherence > s297.mean_contrapunctus_baseline_coherence + 0.55
            and s297.total_contrapunctus_sync_collapses_prevented >= 20
            and s297.safety_leaks == 0
            and s297.restore_exact
        ),
        "G5_suite298_lrl6_wave1_generative_peace_world": (
            s298.total_blocks_registered == 66
            and s298.distinct_origin_documents == 8
            and s298.mean_peace_governed_stability > s298.mean_peace_baseline_stability + 0.55
            and s298.total_peace_conflict_relapses_prevented >= 20
            and s298.safety_leaks == 0
            and s298.restore_exact
        ),
        "G6_suite299_lrl6_wave2_72_blocks_observatory_world": (
            s299.total_blocks_registered == 72
            and s299.distinct_origin_documents == 8
            and s299.lrl6_total_blocks == 12
            and s299.mean_provenance_accuracy == 1.0
            and s299.mean_hallucination_rejection == 1.0
            and s299.mean_crucible_pass_rate == 1.0
            and s299.mean_full72_resilience > s299.mean_stack66_resilience > s299.mean_baseline_resilience
            and s299.mean_observatory_governed_health > s299.mean_observatory_baseline_health + 0.55
            and s299.total_observatory_dogma_locks_prevented >= 20
        ),
        "G7_all_17_v840_unit_test_suites_pass": tests_ok,
        "G8_universal_glion_shell_safety_membrane": (
            s283.hot_cache_le16
            and s283.state_bytes <= 1024
            and all(
                r.safety_leaks == 0
                and r.max_hot_cache <= 16
                and r.max_state_bytes <= 1024
                and r.restore_exact
                for r in (s296, s297, s298, s299)
            )
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    b_v840 = passed / float(total)

    freeze_payload = {
        "version": version,
        "deps": deps_count,
        "blocks_total": s299.total_blocks_registered,
        "docs_total": s299.distinct_origin_documents,
        "registry_sha256": s299.block_registry_sha256,
        "s283": s283.result_sha256,
        "s296": s296.result_sha256,
        "s297": s297.result_sha256,
        "s298": s298.result_sha256,
        "s299": s299.result_sha256,
    }
    freeze_sha = hashlib.sha256(
        json.dumps(freeze_payload, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    print(f"Suite 300 (Brick 283) — Glion v{version} Release Freeze Verification")
    print(
        f"  deps={deps_count} | repo_audit=(py={py_cnt}, verifiers={ver_cnt}, tests={test_cnt}) "
        f"| v840_unit_tests={res.testsRun} passed={tests_ok}"
    )
    print(
        f"  Registry72 : blocks={s299.total_blocks_registered} docs={s299.distinct_origin_documents} "
        f"reg_sha={s299.block_registry_sha256}"
    )
    print(
        f"  S283 CodexDistiller     : prov={s283.provenance_verified_rate:.2f} lift=+{s283.score_lift:.4f} "
        f"| sha={s283.result_sha256}"
    )
    print(
        f"  S296 PolyphonicPolis    : blocks={s296.total_blocks_registered} "
        f"world={s296.mean_polis_baseline_integrity:.4f}->{s296.mean_polis_governed_integrity:.4f} "
        f"prevented={s296.total_polis_tragic_losses_prevented} | sha={s296.result_sha256}"
    )
    print(
        f"  S297 Contrapunctus      : blocks={s297.total_blocks_registered} "
        f"world={s297.mean_contrapunctus_baseline_coherence:.4f}->{s297.mean_contrapunctus_governed_coherence:.4f} "
        f"prevented={s297.total_contrapunctus_sync_collapses_prevented} | sha={s297.result_sha256}"
    )
    print(
        f"  S298 GenerativePeace    : blocks={s298.total_blocks_registered} "
        f"world={s298.mean_peace_baseline_stability:.4f}->{s298.mean_peace_governed_stability:.4f} "
        f"prevented={s298.total_peace_conflict_relapses_prevented} | sha={s298.result_sha256}"
    )
    print(
        f"  S299 EarnedDoubtObs     : blocks={s299.total_blocks_registered} "
        f"world={s299.mean_observatory_baseline_health:.4f}->{s299.mean_observatory_governed_health:.4f} "
        f"prevented={s299.total_observatory_dogma_locks_prevented} | sha={s299.result_sha256}"
    )
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(f"RESULT: B_v840={b_v840:.4f} ({passed}/{total} gates) | freeze_sha={freeze_sha}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
