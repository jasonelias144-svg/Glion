#!/usr/bin/env python3
"""Brick 220 (Suite 237): MycoNet-2 Multi-Physics Fungal Logic — Adamatzky et al. (2022) Verification."""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.myconet2_fungal_logic_benchmark_b220 import FungalLogicBenchmarkEngine
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS


def main() -> None:
    rep = FungalLogicBenchmarkEngine.run_benchmark(seeds=CANONICAL_SEEDS)
    assert rep.mean_fhn_total_gates >= 5.0, f"FHN spike gate mining too sparse: {rep.mean_fhn_total_gates}"
    assert rep.fhn_discovers_xor, "Active FHN spiking failed to discover XOR"
    assert rep.fhn_hierarchy_ok, "FHN biological gate-frequency hierarchy violated"
    assert rep.septa_isolation_ok, "Porous-septa compartmentalization failed to block wave"
    assert rep.rc_zero_active_and_zero_xor, "Passive RC network produced active or XOR gate"
    assert rep.parallel_rc_regime_ok, "Parallel RC threshold regime (OR/SELECT/AND, no AND-NOT) failed"
    assert rep.serial_rc_regime_ok, "Serial RC threshold regime (SELECT/AND-NOT, no OR) failed"
    assert rep.mean_4bit_unique_functions >= 25.0, f"4-bit circuit mining too sparse: {rep.mean_4bit_unique_functions}"
    assert rep.mined_nand4_or4_and4_ok, "4-bit active mycelium failed to mine NAND4, OR4, and AND4"
    assert rep.glion_wrapped_safety_ok, "Glion[MycoNet2-FungalLogic] safety failed"
    assert rep.hot_caches_bounded_16, "Hot-cache exceeded max_entries=16"

    print(
        f"PASS [Brick 220 / Suite 237 — MycoNet-2 Fungal Logic (Adamatzky et al. 2022 FHN + RC + 4-Bit Miner)]: "
        f"fhn_gates={rep.mean_fhn_total_gates:.1f}, fhn_xor=True, septa_isolation=True, "
        f"rc_passive_laws=(zero_active_xor=True, parallel_ok=True, serial_ok=True), "
        f"mined_4bit_unique={rep.mean_4bit_unique_functions:.1f} (NAND4/OR4/AND4=True), "
        f"glion_safe=True, hot_cache_le16=True, sha={rep.report_sha256}"
    )


if __name__ == "__main__":
    main()
