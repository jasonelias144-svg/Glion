#!/usr/bin/env python3
"""Brick 219 (Suite 236): MycoNet-2 Fungal Computer — Adamatzky (2018) Verification."""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.myconet2_fungal_computer_benchmark_b219 import FungalComputerBenchmarkEngine
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS


def main() -> None:
    rep = FungalComputerBenchmarkEngine.run_benchmark(seeds=CANONICAL_SEEDS)
    assert rep.control_quiescent_ok, "Unstimulated mycelium produced spurious spikes"
    assert rep.distant_signalling_ok, "Fruit-to-fruit distant signalling failed"
    assert rep.mean_nontrivial_ge1_tables >= 3.0, f"Expected >= 3 non-trivial fruit logic outputs, got {rep.mean_nontrivial_ge1_tables}"
    assert rep.polymorphic_ge1_vs_ge2_distinct, "Expected polymorphic >=1 vs >=2 spike truth-table divergence"
    assert rep.compiled_or_exact and rep.compiled_and_exact and rep.compiled_xor_exact, "Subtractive-pruning logic gate compilation failed"
    assert rep.glion_wrapped_safety_ok, "Glion[MycoNet2-FungalComputer] safety failed"
    assert rep.hot_caches_bounded_16, "Hot-cache exceeded max_entries=16"

    print(
        f"PASS [Brick 219 / Suite 236 — MycoNet-2 Fungal Computer (Adamatzky 2018 Excitable Automaton + Pruning Compiler)]: "
        f"control_quiescent=True, distant_fruits_excited={rep.mean_distant_fruits_excited:.1f}/3, "
        f"nontrivial_4fruit_outputs={rep.mean_nontrivial_ge1_tables:.1f}/4, polymorphic_ge1_vs_ge2=True, "
        f"pruning_compiled=(OR=True, AND=True, XOR=True), glion_safe=True, hot_cache_le16=True, sha={rep.report_sha256}"
    )


if __name__ == "__main__":
    main()
