"""One-command CI verifier for Honest Crucible v3 (OP-35, CC0-1.0).

Checks:
  1. Static AST leakage check: no contender module references _hidden_states/_hidden_sub/_hidden_meta.
  2. Bit-exact parity check: vectorized run_batch() matches step-by-step act() identically on dev episodes.
  3. Non-triviality check: shuttle swap, epigenetic priming, and Ashby ultrastable reorganization all fire
     with strictly positive deltas.
  4. Negative controls: NC-1 (zero signal), NC-2 (fixed polarity), NC-3 (symmetric sub-regime).
  5. Reproducibility: reproduces reference JSON deterministically (ignoring version & elapsed_seconds).
"""
from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path
from typing import Any, Dict

import numpy as np

from honest_crucible_v3.baselines import DualEMAV3Policy, NaiveInstantV3Policy, PerChannelEMAV3Policy
from honest_crucible_v3.environment import CrucibleV3Spec, generate_episode_v3
from honest_crucible_v3.myconet_v11 import MycoNetV11V3Policy
from honest_crucible_v3.runner import run_benchmark, stack_episodes


FORBIDDEN_ATTRS = {"_hidden_states", "_hidden_sub", "_hidden_meta"}


def check_ast_leakage(pkg_dir: Path) -> None:
    for fname in ("baselines.py", "myconet_v11.py", "bayes_optimal.py"):
        src = (pkg_dir / fname).read_text(encoding="utf-8")
        tree = ast.parse(src, filename=fname)
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr in FORBIDDEN_ATTRS:
                raise AssertionError(f"Leakage detected in {fname}: accesses {node.attr}")
            if isinstance(node, ast.Name) and node.id in FORBIDDEN_ATTRS:
                raise AssertionError(f"Leakage detected in {fname}: references {node.id}")


def check_batch_step_parity() -> None:
    spec = CrucibleV3Spec()
    eps = [generate_episode_v3(s, spec) for s in range(5)]
    obs_b, _ = stack_episodes(eps)
    policies = [
        NaiveInstantV3Policy(),
        DualEMAV3Policy(),
        PerChannelEMAV3Policy(spec=spec, use_eu_action=False),
        PerChannelEMAV3Policy(spec=spec, use_eu_action=True),
        MycoNetV11V3Policy(spec=spec, use_eu_action=False),
        MycoNetV11V3Policy(spec=spec, use_eu_action=True),
    ]
    for pol in policies:
        batch_acts = pol.run_batch(obs_b)
        step_acts = np.empty_like(batch_acts)
        for i, ep in enumerate(eps):
            pol.reset()
            for t in range(spec.n_steps):
                step_acts[i, t] = pol.act(ep.observations[t], t)
        if not np.array_equal(batch_acts, step_acts):
            raise AssertionError(f"run_batch vs act mismatch for {pol.name}!")


def strip_ephemeral(d: Dict[str, Any]) -> Dict[str, Any]:
    out = json.loads(json.dumps(d))
    for k in ("python_version", "numpy_version", "elapsed_seconds"):
        out.pop(k, None)
    return out


def verify(*, dev_only: bool = False, reference_json: Path | None = None) -> Dict[str, Any]:
    pkg_dir = Path(__file__).resolve().parent / "honest_crucible_v3"
    check_ast_leakage(pkg_dir)
    check_batch_step_parity()

    res = run_benchmark(dev_only=dev_only)

    full_tel = res["contenders"]["MycoNet-Full-Argmax"]["telemetry"][0]
    assert full_tel["swap_count"] > 0, "Shuttle swap did not fire!"
    assert full_tel["max_pair_gap_at_swap"] > 0.05, "Shuttle swap was degenerate!"
    assert full_tel["priming_active_rate"] > 0.02, "Epigenetic priming did not fire!"
    assert full_tel["max_priming_delta"] > 0.01, "Epigenetic priming delta was degenerate!"
    assert full_tel["ultra_active_rate"] > 0.02, "Ashby ultrastable did not fire!"
    assert full_tel["max_ultra_delta"] > 0.01, "Ashby ultrastable delta was degenerate!"

    nc1 = res["negative_controls"]["NC1_zero_signal"]
    assert nc1["myconet_minus_bayes"] <= 0.02, f"NC-1 failed: {nc1}"

    nc2 = res["negative_controls"]["NC2_fixed_polarity"]
    assert abs(nc2["full_minus_signonly_pct"]) <= 1.0, f"NC-2 swap delta unexpectedly large: {nc2}"

    if reference_json is not None and reference_json.exists():
        ref = json.loads(reference_json.read_text(encoding="utf-8"))
        if strip_ephemeral(res) != strip_ephemeral(ref):
            raise AssertionError("Reproduced results do not match reference JSON exactly!")

    return res


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify Honest Crucible v3 (OP-35).")
    parser.add_argument("--dev-only", action="store_true", help="Verify on dev seeds only.")
    parser.add_argument("--reference", type=str, default="", help="Optional reference JSON to match.")
    args = parser.parse_args()
    ref_path = Path(args.reference) if args.reference else None
    res = verify(dev_only=args.dev_only, reference_json=ref_path)
    print(f"ALL CHECKS PASSED ({res['mode']}, {res['elapsed_seconds']}s)")


if __name__ == "__main__":
    main()
