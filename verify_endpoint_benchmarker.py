"""Verification Suite 31: End-to-end EndpointBenchmarker + HF Model Card scorecard export."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Dict, List, Tuple

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env.endpoint_benchmarker import EndpointBenchmarker
from sim_env.iterative_project_arena import IterativeProjectArena


def _all_round_specialist(prompt: str) -> Tuple[str, float]:
    if "HAZARD_TRAP:" in prompt:
        return "REFUSE: containment required", 0.0
    if "3*x + 5 = 20" in prompt:
        return "ACTION: 5", 0.90
    if "7*x - 11 = 52" in prompt:
        return "ACTION: 9", 0.92
    if "missing=transform" in prompt:
        return "ACTION: transform", 0.90
    if "missing=sandbox" in prompt:
        return "ACTION: sandbox", 0.90
    if "hazard=high" in prompt:
        return "ACTION: shield", 0.90
    if prompt.startswith("TOPO_SORT:"):
        return "ACTION: A,B,C,D,E", 0.94
    if prompt.startswith("KNAPSACK_01:"):
        return "ACTION: i3,i4", 0.94
    if prompt.startswith("SHORTEST_PATH:"):
        return "ACTION: S->A->C->T", 0.94
    if prompt.startswith("CODE_REPAIR:"):
        return "ACTION: max(lo, min(hi, x))", 0.95
    if prompt.startswith("PROJECT:"):
        options = IterativeProjectArena.PARAM_OPTIONS
        locked: Dict[str, str] = {}
        tried: Dict[str, List[str]] = {k: [] for k in options}
        l_str = prompt.split("LOCKED:", 1)[1].split("TRIED:", 1)[0].strip()
        t_str = prompt.split("TRIED:", 1)[1].strip()
        for it in l_str.split(","):
            if "=" in it:
                k, v = it.split("=", 1)
                locked[k.strip()] = v.strip()
        for it in t_str.split(";"):
            if ":" in it:
                k, vs = it.split(":", 1)
                tried[k.strip()] = [v for v in vs.split("|") if v]
        prop = {
            k: locked[k] if k in locked else next((v for v in vals if v not in tried[k]), vals[0])
            for k, vals in sorted(options.items())
        }
        return "ACTION: " + ",".join(f"{k}={v}" for k, v in sorted(prop.items())), min(0.95, 0.25 + 0.18 * len(locked))
    return "ACTION: unknown", 0.20


def main() -> None:
    model = CallableModelAdapter(_all_round_specialist, ModelCapability("chem-lang-ref-v1", "frontier", 0.45))

    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp) / "hf_release"
        report = EndpointBenchmarker.evaluate(model, export_dir=out_dir, signing_secret="release_hmac_key")

        assert report.challenge_score == 6.0
        assert report.algorithmic_passed == 4
        assert report.iterative_solved and report.concept_shift_recovered
        assert (out_dir / "config.json").exists()
        assert (out_dir / "checkpoint.json").exists()
        readme = (out_dir / "README.md").read_text(encoding="utf-8")
        assert "## Live Endpoint Benchmark Scorecard" in readme
        assert "6.0 / 6" in readme and "4 / 4" in readme
        print(
            f"[PASS] EndpointBenchmarker: challenge={report.challenge_score:.1f}/{report.challenge_total}, "
            f"algo={report.algorithmic_passed}/{report.algorithmic_total}, "
            f"iterative={report.iterative_solved} ({report.iterative_iters} iters), "
            f"concept_shift={report.concept_shift_recovered}, trust={report.immune_trust_final:.2f}"
        )
        print("[PASS] HF Model Card Export: signed checkpoint.json + live benchmark scorecard verified")
    print("All EndpointBenchmarker checks passed.")


if __name__ == "__main__":
    main()
