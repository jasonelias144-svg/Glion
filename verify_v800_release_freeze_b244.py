#!/usr/bin/env python3
"""Suite 261 (Brick 244 / Glion v8.0.0 Release Freeze Verifier).

Runs all six v8.0.0 Neurogenesis Arc milestone suites (Suites 255-260), unit tests
for Bricks 238-243, verifies `pyproject.toml` version `8.0.0` with `dependencies = []`,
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

from sim_env.closed_loop_memory_compute_benchmark_b242 import run_closed_loop_memory_compute_benchmark
from sim_env.critic_gated_neurogenesis_benchmark_b240 import run_critic_gated_neurogenesis_benchmark
from sim_env.exact_adapter_repbridge_benchmark_b241 import run_exact_adapter_repbridge_benchmark
from sim_env.fractal_neuro_organism_v8_benchmark_b243 import run_fractal_neuro_organism_v8_benchmark
from sim_env.neuroseed_core_benchmark_b238 import run_neuroseed_core_benchmark
from sim_env.synaptic_cascade_homeo_benchmark_b239 import run_synaptic_cascade_homeo_benchmark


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
    notes_ok = (root / "docs" / "RELEASE_NOTES_v8.0.0.md").exists()

    # Run all six v8.0.0 milestone benchmarks (Suites 255-260)
    s255 = run_neuroseed_core_benchmark()
    s256 = run_synaptic_cascade_homeo_benchmark()
    s257 = run_critic_gated_neurogenesis_benchmark()
    s258 = run_exact_adapter_repbridge_benchmark()
    s259 = run_closed_loop_memory_compute_benchmark()
    s260 = run_fractal_neuro_organism_v8_benchmark()

    # Run unit tests for Bricks 238-243
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for mod in (
        "tests.test_neuroseed_core_b238",
        "tests.test_synaptic_cascade_homeo_b239",
        "tests.test_critic_gated_neurogenesis_b240",
        "tests.test_exact_adapter_repbridge_b241",
        "tests.test_closed_loop_memory_compute_b242",
        "tests.test_fractal_neuro_organism_v8_b243",
    ):
        suite.addTests(loader.loadTestsFromName(mod))
    res = unittest.TextTestRunner(verbosity=0).run(suite)
    tests_ok = res.wasSuccessful() and res.testsRun >= 19

    gates = {
        "G1_pyproject_v800_zero_deps_and_release_notes": (
            version == "8.0.0" and deps_count == 0 and notes_ok
        ),
        "G2_suite255_neuroseed_core": (
            s255.zero_eps_max_diff <= 1e-12
            and s255.mitotic_final_mse < s255.unsplit_final_mse * 0.1
            and s255.frozen_weight_delta == 0.0
            and s255.restore_continuation_max_diff <= 1e-12
            and s255.glion_safe
        ),
        "G3_suite256_synaptic_cascade_homeo": (
            s256.mass_conservation_max_err <= 1e-12
            and s256.cascade_rebound_u0 > 1.5
            and s256.homeo_neg_final_err < 1e-4
            and s256.locked_60distractor_err == 0.0
            and s256.ema_learned_mse < s256.ema_frozen_mse
            and s256.glion_safe
        ),
        "G4_suite257_critic_gated_neurogenesis": (
            s257.critic_enabled_births >= 1.0
            and s257.critic_disabled_births == 0
            and s257.max_birth_drift == 0.0
            and s257.noise_spurious_births == 0
            and s257.critic_aba_combined_mse < s257.static_matched_combined_mse
            and s257.glion_safe
        ),
        "G5_suite258_exact_adapter_repbridge": (
            s258.single_basis_max_err <= 1e-12
            and s258.rational_exact_zero
            and s258.tiny_scale_accepted
            and s258.singular_rejected
            and s258.ill_cond_rejected
            and s258.chained_5step_adapted_err <= 1e-12
            and s258.mitosis_bridge_max_err <= 1e-12
            and s258.specialist_bridge_max_err == 0.0
            and s258.glion_safe
        ),
        "G6_suite259_closed_loop_memory_compute": (
            s259.ablation_degradation_ratio > 10.0
            and s259.valid_promotion_rate == 1.0
            and s259.poison_block_rate == 1.0
            and s259.tamper_block_rate == 1.0
            and s259.lenses_differ_and_raw_immutable
            and s259.glion_safe
        ),
        "G7_suite260_fractal_neuro_organism_v8": (
            s260.mean_births_per_org >= 1.0
            and s260.max_bridge_birth_drift <= 1e-12
            and s260.noise_spurious_births == 0
            and s260.neuro_aba_combined_mse < s260.static_aba_combined_mse
            and s260.prior_transfer_speedup_ratio > 3.0
            and s260.poison_spores_blocked_rate == 1.0
            and s260.tamper_spores_blocked_rate == 1.0
            and s260.wm_20distractor_err == 0.0
            and s260.archipelago_restore_max_diff <= 1e-12
            and s260.glion_safe
        ),
        "G8_unit_tests_and_universal_safety": (
            tests_ok
            and all(s.hot_cache_le16 and s.state_bytes <= 1024 for s in (s255, s256, s257, s258, s259, s260))
        ),
    }

    passed = sum(1 for ok in gates.values() if ok)
    total = len(gates)
    b_v800 = passed / float(total)

    freeze_payload = {
        "version": version,
        "deps": deps_count,
        "s255": s255.result_sha256,
        "s256": s256.result_sha256,
        "s257": s257.result_sha256,
        "s258": s258.result_sha256,
        "s259": s259.result_sha256,
        "s260": s260.result_sha256,
    }
    freeze_sha = hashlib.sha256(
        json.dumps(freeze_payload, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    print(f"Suite 261 (Brick 244) — Glion v{version} Release Freeze Verification")
    print(f"  deps={deps_count} | repo_audit=(py={py_cnt}, verifiers={ver_cnt}, tests={test_cnt}) | unit_tests={res.testsRun} passed={tests_ok}")
    print(f"  S255 NeuroSeedCore   : mitotic_mse={s255.mitotic_final_mse:.4f} vs unsplit={s255.unsplit_final_mse:.4f} | sha={s255.result_sha256}")
    print(f"  S256 SynapticCascade : rebound=+{s256.cascade_rebound_u0:.4f} | wm_60err={s256.locked_60distractor_err:.1e} | sha={s256.result_sha256}")
    print(f"  S257 CriticNeurogen  : births={s257.critic_enabled_births:.1f} | comb={s257.critic_aba_combined_mse:.4f} < {s257.static_matched_combined_mse:.4f} | sha={s257.result_sha256}")
    print(f"  S258 ExactRepBridge  : 5step={s258.chained_5step_adapted_err:.2e} vs {s258.chained_5step_unadapted_err:.1f} | sha={s258.result_sha256}")
    print(f"  S259 ClosedLoopMem   : mse={s259.closed_loop_mse:.4f} ({s259.ablation_degradation_ratio:.1f}x ablated) | sha={s259.result_sha256}")
    print(f"  S260 FractalNeuroV8  : births={s260.mean_births_per_org:.2f} | rx={s260.prior_transfer_speedup_ratio:.1f}x | comb={s260.neuro_aba_combined_mse:.4f} | sha={s260.result_sha256}")
    for k, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    print(f"RESULT: B_v800={b_v800:.4f} ({passed}/{total} gates) | freeze_sha={freeze_sha}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
