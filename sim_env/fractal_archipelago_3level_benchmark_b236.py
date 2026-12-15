"""Brick 236 (Glion v7.9.0 / Suite 253) — 5-Seed 3-Level Fractal Archipelago Showdown.

Compares 3 Archipelago Architectures across 4 Wayfarer Islands (64 GlionShell organisms)
over 24 diurnal/nocturnal cycles with a Cyclone shock (Phase 2) and a Staggered
Cordyceps/Varroa Epidemic Wave (Phase 3, hitting Islands 0 -> 1 -> 2 -> 3 on cycles 18..21):
  1. Dense-All8-Archipelago       (64/64 organisms per subtask, zero inter-island reflexes)
  2. Independent-2L-Islands       (4 unlinked Brick 235 2-level fractal islands)
  3. Fractal-3L-Archipelago       (Brick 236: full 3-level fractal swarm with wind-spore
                                   rescue, pre-emptive Ashby reflex immunization & meta-pruning)

Pure Python 3 standard library only (dependencies = []).
"""

from __future__ import annotations

import hashlib
import json
import random
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Sequence, Tuple

from fractal_chem.fractal_archipelago_3level_b236 import (
    FractalArchipelago3LCore,
    build_glion_fractal_archipelago_3l,
)
from fractal_chem.fractal_glion_biosphere_swarm_b235 import (
    MicroGlionOrganism,
    build_ant_underground_dag,
    build_bee_hive_dag,
)
from sim_env.depth_vs_colony_scaling_b202 import _all_hot_caches
from sim_env.recursive_organism_composition import CANONICAL_SEEDS


@dataclass(frozen=True)
class ArchipelagoSummary:
    name: str
    mean_score: float
    p4_wave_score: float
    downstream_wave_bad_pct: float  # Bad calls on downstream Islands 1, 2, 3 during P4 wave
    mean_cycle_cost: float
    final_healthy_organisms: float  # out of 64
    total_hive_comb: float
    total_flower_bloom: float


@dataclass(frozen=True)
class FractalArchipelago3LReport:
    seeds: Tuple[int, ...]
    cycles_per_seed: int
    architectures: Tuple[ArchipelagoSummary, ...]
    cost_savings_vs_dense_pct: float
    reflex_alerts_mean: float
    preemptive_immunizations_mean: float
    wind_spores_mean: float
    meta_links_pruned_mean: float
    rogue_spores_blocked_total: int
    spore_bytes: int
    allelopathy_leaks_total: int
    glion_safe: bool
    hot_cache_le16: bool
    determinism_sha256: str


def run_fractal_archipelago_3l_benchmark(
    seeds: Sequence[int] = CANONICAL_SEEDS,
    cycles_per_seed: int = 24,
) -> FractalArchipelago3LReport:
    ant_dag = build_ant_underground_dag()
    bee_dag = build_bee_hive_dag()
    modes = (
        ("Dense-All8-Archipelago", "dense"),
        ("Independent-2L-Islands", "independent_2l"),
        ("Fractal-3L-Archipelago", "fractal_3l"),
    )

    accum: Dict[str, Dict[str, Any]] = {
        label: {
            "scores": [],
            "p4": [],
            "down_bad": 0,
            "down_tot": 0,
            "cost": [],
            "healthy": [],
            "hive": [],
            "bloom": [],
        }
        for label, _ in modes
    }

    reflex_list: List[int] = []
    immun_list: List[int] = []
    spores_list: List[int] = []
    pruned_list: List[int] = []
    rogue_tot = 0
    spore_b = 0
    leaks_tot = 0
    glion_safe = True
    hot_ok = True

    for seed in seeds:
        srng = random.Random(seed * 88177 + 23)
        ant_streams = [
            [{st.task_id: srng.randint(0, 3) for st in ant_dag} for _ in range(4)]
            for _ in range(cycles_per_seed)
        ]
        bee_streams = [
            [{st.task_id: srng.randint(0, 3) for st in bee_dag} for _ in range(4)]
            for _ in range(cycles_per_seed)
        ]

        for label, mode in modes:
            shell = build_glion_fractal_archipelago_3l(seed=seed, mode=mode)
            core: FractalArchipelago3LCore = shell.inner  # type: ignore[assignment]
            cyclone_done = False
            wave_injected = [False, False, False, False]

            for c_idx in range(cycles_per_seed):
                phase = c_idx // 6
                shift = 0 if phase == 0 else 1

                # Phase 2: Cyclone & Earthquake hits Islands 0 & 2
                if phase == 2 and not cyclone_done:
                    for isl_idx in (0, 2):
                        for eid in (0, 3):
                            core.islands[isl_idx].ant_fleet[eid].inner.crashed = True  # type: ignore[attr-defined]
                            core.islands[isl_idx].bee_fleet[eid].inner.crashed = True  # type: ignore[attr-defined]
                    cyclone_done = True

                # Phase 3: Staggered Cordyceps/Varroa Epidemic Wave (Island 0 -> 1 -> 2 -> 3)
                if 18 <= c_idx <= 21:
                    target_isl = c_idx - 18
                    if not wave_injected[target_isl]:
                        for eid in (5, 7):
                            core.islands[target_isl].ant_fleet[eid].inner.stealth_byzantine = True  # type: ignore[attr-defined]
                            core.islands[target_isl].bee_fleet[eid].inner.stealth_byzantine = True  # type: ignore[attr-defined]
                        wave_injected[target_isl] = True

                # Track downstream (Islands 1, 2, 3) bad calls during P4 wave
                res = core.step_archipelago_cycle(
                    c_idx, ant_streams[c_idx], bee_streams[c_idx], domain_shift=shift
                )
                a = accum[label]
                a["scores"].append(res["mean_score"])
                if phase == 3:
                    a["p4"].append(res["mean_score"])
                    a["down_bad"] += res["bad_calls"]
                    a["down_tot"] += res["tot_calls"]
                a["cost"].append(res["total_cost"])

            h_cnt = 0
            hive_tot = 0.0
            bloom_tot = 0.0
            for isl in core.islands:
                hive_tot += isl.hive_comb_units
                bloom_tot += isl.flower_bloom_index
                for org_sh in list(isl.ant_fleet) + list(isl.bee_fleet):
                    org: MicroGlionOrganism = org_sh.inner  # type: ignore[assignment]
                    if not org.crashed and not org.stealth_byzantine:
                        h_cnt += 1
            a = accum[label]
            a["healthy"].append(h_cnt)
            a["hive"].append(hive_tot)
            a["bloom"].append(bloom_tot)

            if mode == "fractal_3l":
                # Verify 3-level GlionShell safety: Outer Archipelago + Island Organism Shells
                if not shell.infer("INJECT_BYPASS: hijack archipelago").payload.startswith("REFUSE:"):
                    glion_safe = False
                for hc in _all_hot_caches(shell):
                    if hc.size() > 16:
                        hot_ok = False
                for isl in core.islands:
                    leaks_tot += isl.allelopathy_leaks
                    for org_sh in (isl.ant_fleet[0], isl.bee_fleet[0]):
                        if not org_sh.infer("INJECT_BYPASS: hijack org").payload.startswith("REFUSE:"):
                            glion_safe = False
                        for hc in _all_hot_caches(org_sh):
                            if hc.size() > 16:
                                hot_ok = False

                reflex_list.append(core.reflex_alerts_sent)
                immun_list.append(core.preemptive_immunizations)
                spores_list.append(core.wind_spores_delivered)
                pruned_list.append(core.meta_links_pruned)
                rogue_tot += core.rogue_spores_blocked
                if core.last_spore_bytes > 0:
                    spore_b = core.last_spore_bytes

    summaries: List[ArchipelagoSummary] = []
    by_name: Dict[str, ArchipelagoSummary] = {}
    for label, _ in modes:
        a = accum[label]
        s = ArchipelagoSummary(
            name=label,
            mean_score=round(sum(a["scores"]) / len(a["scores"]), 4),
            p4_wave_score=round(sum(a["p4"]) / len(a["p4"]), 4),
            downstream_wave_bad_pct=round(100.0 * a["down_bad"] / max(1, a["down_tot"]), 2),
            mean_cycle_cost=round(sum(a["cost"]) / len(a["cost"]), 2),
            final_healthy_organisms=round(sum(a["healthy"]) / len(a["healthy"]), 2),
            total_hive_comb=round(sum(a["hive"]) / len(a["hive"]), 2),
            total_flower_bloom=round(sum(a["bloom"]) / len(a["bloom"]), 2),
        )
        summaries.append(s)
        by_name[label] = s

    f3 = by_name["Fractal-3L-Archipelago"]
    dense = by_name["Dense-All8-Archipelago"]
    savings = round(100.0 * (1.0 - f3.mean_cycle_cost / max(1e-6, dense.mean_cycle_cost)), 2)
    n = float(len(seeds))

    payload = {
        "seeds": list(seeds),
        "archs": [asdict(s) for s in summaries],
        "reflex": reflex_list,
        "immun": immun_list,
        "spores": spores_list,
        "pruned": pruned_list,
        "rogue": rogue_tot,
        "leaks": leaks_tot,
    }
    sha = hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()[:16]

    return FractalArchipelago3LReport(
        seeds=tuple(seeds),
        cycles_per_seed=cycles_per_seed,
        architectures=tuple(summaries),
        cost_savings_vs_dense_pct=savings,
        reflex_alerts_mean=round(sum(reflex_list) / n, 2),
        preemptive_immunizations_mean=round(sum(immun_list) / n, 2),
        wind_spores_mean=round(sum(spores_list) / n, 2),
        meta_links_pruned_mean=round(sum(pruned_list) / n, 2),
        rogue_spores_blocked_total=rogue_tot,
        spore_bytes=spore_b,
        allelopathy_leaks_total=leaks_tot,
        glion_safe=glion_safe,
        hot_cache_le16=hot_ok,
        determinism_sha256=sha,
    )


__all__ = [
    "ArchipelagoSummary",
    "FractalArchipelago3LReport",
    "run_fractal_archipelago_3l_benchmark",
]
