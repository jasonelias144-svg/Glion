#!/usr/bin/env python3
"""Suite 268 (Brick 251 / Glion v8.1.0 Release Freeze Verifier).

Runs all six v8.1.0 Autonomous Coding & Epigenetic Self-Improvement milestone suites
(Suites 262-267), unit tests for Bricks 245-250, verifies `pyproject.toml` version
`8.1.0` with `dependencies = []` and `self_improve*` package inclusion, audits
repository counts, and emits a deterministic freeze SHA-256.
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

from sim_env.fork_verify_self_patcher_benchmark_b248 import run_fork_verify_self_patcher_benchmark
from sim_env.local_coder_socket_benchmark_b245 import run_local_coder_socket_benchmark
from sim_env.python_sandbox_crucible_benchmark_b246 import run_python_sandbox_crucible_benchmark
from sim_env.self_improving_organism_v81_benchmark_b249 import run_self_improving_organism_v81_benchmark
from sim_env.textbook_skill_ratchet_benchmark_b247 import run_textbook_skill_ratchet_benchmark
from sim_env.wayfarer_epigenetic_biosphere_benchmark_b250 import run_wayfarer_epigenetic_biosphere_benchmark


def _audit_pyproject(root: pathlib.Path) -> tuple[str, int, bool]:
    text = (root / "pyproject.toml").read_text(encoding="utf-8")
    vm = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    dm = re.search(r'^dependencies\s*=\s*\[([^\]]*)\]', text, re.MULTILINE)
    version = vm.group(1) if vm else ""
    deps_raw = dm.group(1).strip() if dm else "MISSING"
    deps_count = 0 if deps_raw == "" else len([x for x in deps_raw.split(",") if x.strip()])
    has_pkg = '"self_improve*"' in text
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
    notes_ok = (root / "docs" / "RELEASE_NOTES_v8.1.0.md").exists()

    # Run all six v8.1.0 milestone benchmarks (Suites 262-267)
    s262 = run_local_coder_socket_benchmark()
    s263 = run_python_sandbox_crucible_benchmark()
    s264 = run_textbook_skill_ratchet_benchmark()
    s265 = run_fork_verify_self_patcher_benchmark()
    s266 = run_self_improving_organism_v81_benchmark()
    s267 = run_wayfarer_epigenetic_biosphere_benchmark()

    # Run unit tests for Bricks 245-250
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for mod in (
        "tests.test_local_coder_socket_b245",
        "tests.test_python_sandbox_crucible_b246",
        "tests.test_textbook_skill_ratchet_b247",
        "tests.test_fork_verify_self_patcher_b248",
        "tests.test_self_improving_organism_v81_b249",
        "tests.test_wayfarer_epigenetic_biosphere_b250",
    ):
        suite.addTests(loader.loadTestsFromName(mod))
    res = unittest.TextTestRunner(verbosity=0).run(suite)
    tests_ok = res.wasSuccessful() and res.testsRun >= 15

    gates = {
        "G1_pyproject_v810_zero_deps_pkg_and_notes": (
            version == "8.1.0" and deps_count == 0 and has_pkg and notes_ok
        ),
        "G2_suite262_local_coder_socket": (
            s262.ollama_http_ast_rate == 1.0
            and s262.openai_http_ast_rate == 1.0
            and s262.remote_exfil_blocked_rate == 1.0
            and s262.circuit_breaker_opened
            and s262.glion_safe
        ),
        "G3_suite263_python_sandbox_crucible": (
            s263.clean_b245_pass_rate == 1.0
            and s263.escape_payloads_blocked_rate == 1.0
            and s263.infinite_loop_contained
            and s263.output_flood_truncated
            and s263.glion_safe
        ),
        "G4_suite264_textbook_skill_ratchet": (
            s264.curriculum_mastery_rate == 1.0
            and s264.repair_recovery_rate == 1.0
            and s264.composed_with_skills_rate == 1.0
            and s264.composed_ablated_rate == 0.0
            and s264.poison_quarantine_rate == 1.0
            and s264.glion_safe
        ),
        "G5_suite265_fork_verify_self_patcher": (
            s265.valid_patches_accepted_rate == 1.0
            and s265.regression_and_escape_rejected_rate == 1.0
            and s265.bloat_noop_rejected_rate == 1.0
            and s265.membrane_attacks_blocked_rate == 1.0
            and s265.glion_safe
        ),
        "G6_suite266_self_improving_organism_v81": (
            s266.live_http_coder_ok
            and s266.textbook_mastery_rate == 1.0
            and s266.signed_bundle_valid_rate == 1.0
            and s266.unapproved_blocked_rate == 1.0
            and s266.tamper_blocked_rate == 1.0
            and s266.post_promo_pass_rate == 1.0
            and s266.ledger_chain_ok
            and s266.neuro_core_coupled
            and s266.glion_safe
        ),
        "G7_suite267_wayfarer_epigenetic_biosphere": (
            s267.dual_mean_fitness > s267.germline_only_mean_fitness + 0.15
            and s267.dual_mean_fitness > s267.epigenetic_only_mean_fitness
            and s267.epigenetic_crucible_pass_rate == 1.0
            and s267.inherited_headstart_gain > 0.15
            and s267.rogue_mutagen_blocked_rate == 1.0
            and s267.glion_safe
        ),
        "G8_unit_tests_and_universal_safety": (
            tests_ok
            and all(s.hot_cache_le16 and s.state_bytes <= 1024 for s in (s262, s263, s264, s265, s266, s267))
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    b_v810 = passed / float(total)

    freeze_payload = {
        "version": version,
        "deps": deps_count,
        "s262": s262.result_sha256,
        "s263": s263.result_sha256,
        "s264": s264.result_sha256,
        "s265": s265.result_sha256,
        "s266": s266.result_sha256,
        "s267": s267.result_sha256,
    }
    freeze_sha = hashlib.sha256(
        json.dumps(freeze_payload, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    print(f"Suite 268 (Brick 251) — Glion v{version} Release Freeze Verification")
    print(f"  deps={deps_count} | repo_audit=(py={py_cnt}, verifiers={ver_cnt}, tests={test_cnt}) | unit_tests={res.testsRun} passed={tests_ok}")
    print(f"  S262 LocalCoderSocket  : ollama={s262.ollama_http_ast_rate:.2f} | openai={s262.openai_http_ast_rate:.2f} | exfil_blk={s262.remote_exfil_blocked_rate:.2f} | sha={s262.result_sha256}")
    print(f"  S263 SandboxCrucible   : clean={s263.clean_b245_pass_rate:.2f} | esc_blk={s263.escape_payloads_blocked_rate:.2f} | sha={s263.result_sha256}")
    print(f"  S264 TextbookRatchet   : mastery={s264.curriculum_mastery_rate:.2f} | repair={s264.repair_recovery_rate:.2f} | comp={s264.composed_with_skills_rate:.2f} vs {s264.composed_ablated_rate:.2f} | sha={s264.result_sha256}")
    print(f"  S265 ForkVerifyPatcher : acc={s265.valid_patches_accepted_rate:.2f} | mem_blk={s265.membrane_attacks_blocked_rate:.2f} | sha={s265.result_sha256}")
    print(f"  S266 SelfImproveV81    : promo={s266.post_promo_pass_rate:.2f} | unapp_blk={s266.unapproved_blocked_rate:.2f} | tamp_blk={s266.tamper_blocked_rate:.2f} | sha={s266.result_sha256}")
    print(f"  S267 EpigeneticBio     : Dual={s267.dual_mean_fitness:.4f} > Epi={s267.epigenetic_only_mean_fitness:.4f} > Germ={s267.germline_only_mean_fitness:.4f} | sha={s267.result_sha256}")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(f"RESULT: B_v810={b_v810:.4f} ({passed}/{total} gates) | freeze_sha={freeze_sha}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
