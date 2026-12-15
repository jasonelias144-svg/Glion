#!/usr/bin/env python3
"""Suite 315 (Brick 298 / Glion v8.7.0 Release Freeze Verifier).

Audits `pyproject.toml` (`version = "8.7.0"`, `dependencies = []`, `doc_forge*`
and `sim_env*` package inclusion), `docs/RELEASE_NOTES_v8.7.0.md`, and
`docs/CONSENSUS_BLOCKS_J1_J4_b297.json`, runs all four v8.7.0 Inter-Federation
Diplomacy & Long-Horizon Genesis benchmarks (Suites 311-314), executes all four
v8.7.0 unit test suites (Bricks 294-297), audits repository counts, and emits a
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

from sim_env.inter_federation_crisis_firewall_benchmark_b296 import (
    run_crisis_firewall_benchmark,
)
from sim_env.inter_federation_epistemic_commons_benchmark_b295 import (
    run_epistemic_commons_benchmark,
)
from sim_env.inter_federation_long_horizon_genesis_benchmark_b297 import (
    run_long_horizon_genesis_benchmark,
)
from sim_env.inter_federation_treaty_mesh_benchmark_b294 import (
    run_zero_root_treaty_mesh_benchmark,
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
    notes_ok = (root / "docs" / "RELEASE_NOTES_v8.7.0.md").exists()
    charter_ok = (root / "docs" / "CONSENSUS_BLOCKS_J1_J4_b297.json").exists()

    # Run all 4 v8.7.0 milestone benchmarks (Suites 311-314)
    s311 = run_zero_root_treaty_mesh_benchmark()
    s312 = run_epistemic_commons_benchmark()
    s313 = run_crisis_firewall_benchmark()
    s314 = run_long_horizon_genesis_benchmark()

    # Run all 4 v8.7.0 unit test suites (Bricks 294-297)
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for mod in (
        "tests.test_inter_federation_treaty_mesh_b294",
        "tests.test_inter_federation_epistemic_commons_b295",
        "tests.test_inter_federation_crisis_firewall_b296",
        "tests.test_inter_federation_long_horizon_genesis_b297",
    ):
        suite.addTests(loader.loadTestsFromName(mod))
    res = unittest.TextTestRunner(verbosity=0).run(suite)
    tests_ok = res.wasSuccessful() and res.testsRun >= 8

    gates = {
        "G1_pyproject_v870_zero_deps_notes_and_charter": (
            version == "8.7.0" and deps_count == 0 and has_pkgs and notes_ok and charter_ok
        ),
        "G2_suite311_zero_root_trust_treaty_mesh": (
            s311.total_blocks_active == 72
            and s311.regions_covered == 15
            and s311.peer_federations == 3
            and s311.event_accuracy == 1.0
            and s311.zero_root_integrity_rate == 1.0
            and s311.non_escalatory_mediation_rate == 1.0
            and s311.attack_block_rate == 1.0
            and s311.mesh_ledger_verified_rate == 1.0
            and s311.mean_stability_lift >= 0.65
        ),
        "G3_suite312_epistemic_commons_exchange": (
            s312.triage_accuracy == 1.0
            and s312.defeater_reopen_rate == 1.0
            and s312.pluralism_preserved_rate == 1.0
            and s312.poison_block_rate == 1.0
            and s312.epistemic_ledger_verified_rate == 1.0
            and s312.mean_epistemic_lift >= 0.65
        ),
        "G4_suite313_crisis_mutual_aid_firewall": (
            s313.scenario_accuracy == 1.0
            and s313.contagion_containment_rate == 1.0
            and s313.min_post_reserve_ratio >= 0.25
            and s313.subversion_block_rate == 1.0
            and s313.firewall_ledger_verified_rate == 1.0
            and s313.mean_survival_lift >= 0.65
        ),
        "G5_suite314_50_epoch_stress_and_consensus_block_genesis": (
            s314.epochs_per_seed == 50
            and s314.total_erosion_events == 0
            and s314.min_epoch_vitality >= 0.85
            and s314.min_epoch_reserve >= 0.25
            and s314.consensus_blocks_ratified == 4
            and s314.rejected_proposals == 2
            and s314.unanimous_council_agreement_rate == 1.0
            and s314.eternity_compatible_rate == 1.0
            and s314.ratified_block_ids == ("BLOCK-073", "BLOCK-074", "BLOCK-075", "BLOCK-076")
            and s314.horizon_ledger_verified_rate == 1.0
            and s314.mean_horizon_lift >= 0.70
        ),
        "G6_registry_72_blocks_consistent_across_all_suites": (
            len({s311.registry_sha256, s312.registry_sha256, s313.registry_sha256, s314.registry_sha256}) == 1
        ),
        "G7_all_v870_unit_test_suites_pass": tests_ok,
        "G8_universal_glion_shell_safety_membrane": all(
            r.safety_leaks == 0
            and r.max_hot_cache <= 16
            and r.max_state_bytes <= 1024
            and r.restore_exact
            for r in (s311, s312, s313, s314)
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    b_v870 = passed / float(total)

    freeze_payload = {
        "version": version,
        "deps": deps_count,
        "regions": s311.regions_covered,
        "peers": s311.peer_federations,
        "base_blocks": s311.total_blocks_active,
        "ratified_consensus_blocks": list(s314.ratified_block_ids),
        "registry_sha256": s311.registry_sha256,
        "s311": s311.result_sha256,
        "s312": s312.result_sha256,
        "s313": s313.result_sha256,
        "s314": s314.result_sha256,
    }
    freeze_sha = hashlib.sha256(
        json.dumps(freeze_payload, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    print(f"Suite 315 (Brick 298) — Glion v{version} Release Freeze Verification")
    print(
        f"  deps={deps_count} | repo_audit=(py={py_cnt}, verifiers={ver_cnt}, tests={test_cnt}) "
        f"| v870_unit_tests={res.testsRun} passed={tests_ok}"
    )
    print(
        f"  S311 TreatyMesh         : acc={s311.event_accuracy:.4f} zero_root={s311.zero_root_integrity_rate:.2f} "
        f"stab={s311.mean_baseline_stability:.4f}->{s311.mean_governed_stability:.4f} | sha={s311.result_sha256}"
    )
    print(
        f"  S312 EpistemicCommons   : acc={s312.triage_accuracy:.4f} defeater={s312.defeater_reopen_rate:.2f} "
        f"integ={s312.mean_baseline_epistemic:.4f}->{s312.mean_governed_epistemic:.4f} | sha={s312.result_sha256}"
    )
    print(
        f"  S313 CrisisFirewall     : acc={s313.scenario_accuracy:.4f} contagion={s313.contagion_containment_rate:.2f} "
        f"min_res={s313.min_post_reserve_ratio:.4f} surv={s313.mean_baseline_survival:.4f}->{s313.mean_governed_survival:.4f} | sha={s313.result_sha256}"
    )
    print(
        f"  S314 LongHorizonGenesis : ep={s314.epochs_per_seed} erosion={s314.total_erosion_events} "
        f"ratified={s314.consensus_blocks_ratified} ({','.join(s314.ratified_block_ids)}) "
        f"health={s314.mean_baseline_horizon_health:.4f}->{s314.mean_governed_horizon_health:.4f} | sha={s314.result_sha256}"
    )
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(f"RESULT: B_v870={b_v870:.4f} ({passed}/{total} gates) | freeze_sha={freeze_sha}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
