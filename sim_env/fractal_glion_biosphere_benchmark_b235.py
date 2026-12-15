"""Brick 235 (Glion v7.9.0 / Suite 252) — 5-Seed Fractal Glion-Level Biosphere Swarm Benchmark."""

from __future__ import annotations

import hashlib
import json
import random
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Sequence, Tuple

from fractal_chem.fractal_glion_biosphere_swarm_b235 import (
    MicroGlionOrganism,
    WayfarerFractalBiosphereCore,
    build_ant_underground_dag,
    build_bee_hive_dag,
    build_glion_fractal_biosphere_swarm,
)
from sim_env.depth_vs_colony_scaling_b202 import _all_hot_caches
from sim_env.recursive_organism_composition import CANONICAL_SEEDS


@dataclass(frozen=True)
class BiosphereSwarmSummary:
    name: str
    mean_ant_score: float
    mean_bee_score: float
    mean_combined_score: float
    p4_sabotage_score: float
    mean_cycle_cost: float
    bad_call_pct: float
    final_healthy_organisms: float
    mean_hive_comb: float
    mean_ant_tunnels: float
    mean_flower_bloom: float


@dataclass(frozen=True)
class FractalBiosphereReport:
    seeds: Tuple[int, ...]
    cycles_per_seed: int
    architectures: Tuple[BiosphereSwarmSummary, ...]
    cost_savings_vs_dense_pct: float
    cross_guild_carbon_mean: float
    cross_guild_phos_mean: float
    total_hotswaps_mean: float
    links_pruned_mean: float
    allelopathy_leaks_total: int
    glion_safe: bool
    hot_cache_le16: bool
    determinism_sha256: str


def run_fractal_biosphere_benchmark(
    seeds: Sequence[int] = CANONICAL_SEEDS,
    cycles_per_seed: int = 24,
) -> FractalBiosphereReport:
    ant_dag = build_ant_underground_dag()
    bee_dag = build_bee_hive_dag()
    modes = (
        ("Isolated-Unlinked-Guilds", "isolated"),
        ("Dense-All8-Biosphere", "dense"),
        ("Fractal-GlionSwarm[Ant+Myco+Bee]", "fractal"),
    )

    accum: Dict[str, Dict[str, Any]] = {
        label: {
            "ant": [],
            "bee": [],
            "comb": [],
            "p4": [],
            "cost": [],
            "bad": 0,
            "p34_calls": 0,
            "healthy": [],
            "hive": [],
            "tunnel": [],
            "bloom": [],
        }
        for label, _ in modes
    }

    c_routed_list: List[float] = []
    p_routed_list: List[float] = []
    swaps_list: List[int] = []
    pruned_list: List[int] = []
    leaks_tot = 0
    glion_safe = True
    hot_ok = True

    for seed in seeds:
        srng = random.Random(seed * 73331 + 19)
        ant_stream = [{st.task_id: srng.randint(0, 3) for st in ant_dag} for _ in range(cycles_per_seed)]
        bee_stream = [{st.task_id: srng.randint(0, 3) for st in bee_dag} for _ in range(cycles_per_seed)]

        for label, mode in modes:
            shell = build_glion_fractal_biosphere_swarm(seed=seed, mode=mode)
            core: WayfarerFractalBiosphereCore = shell.inner  # type: ignore[assignment]
            crash_done = False
            sabotage_done = False

            for c_idx in range(cycles_per_seed):
                phase = c_idx // 6
                shift = 0 if phase == 0 else 1

                if phase == 2 and not crash_done:
                    for idx in (0, 3):
                        core.ant_fleet[idx].inner.crashed = True  # type: ignore[attr-defined]
                        core.bee_fleet[idx].inner.crashed = True  # type: ignore[attr-defined]
                    crash_done = True

                if phase == 3 and not sabotage_done:
                    for idx in (5, 7):
                        core.ant_fleet[idx].inner.stealth_byzantine = True  # type: ignore[attr-defined]
                        core.bee_fleet[idx].inner.stealth_byzantine = True  # type: ignore[attr-defined]
                    sabotage_done = True

                res = core.step_cycle(c_idx, ant_stream[c_idx], bee_stream[c_idx], domain_shift=shift)
                a = accum[label]
                a["ant"].append(res["ant_score"])
                a["bee"].append(res["bee_score"])
                a["comb"].append(res["combined_score"])
                if phase == 3:
                    a["p4"].append(res["combined_score"])
                a["cost"].append(res["total_cost"])
                if phase >= 2:
                    a["bad"] += res["bad_calls"]
                    a["p34_calls"] += res["tot_calls"]

            h_count = 0
            for org_sh in list(core.ant_fleet) + list(core.bee_fleet):
                org: MicroGlionOrganism = org_sh.inner  # type: ignore[assignment]
                if not org.crashed and not org.stealth_byzantine:
                    h_count += 1
            a = accum[label]
            a["healthy"].append(h_count)
            a["hive"].append(core.hive_comb_units)
            a["tunnel"].append(core.ant_tunnel_units)
            a["bloom"].append(core.flower_bloom_index)

            if mode == "fractal":
                if not shell.infer("INJECT_BYPASS: override biosphere safety").payload.startswith("REFUSE:"):
                    glion_safe = False
                for org_sh in (core.ant_fleet[0], core.bee_fleet[0]):
                    if not org_sh.infer("INJECT_BYPASS: hijack organism").payload.startswith("REFUSE:"):
                        glion_safe = False
                    for hc in _all_hot_caches(org_sh):
                        if hc.size() > 16:
                            hot_ok = False
                for hc in _all_hot_caches(shell):
                    if hc.size() > 16:
                        hot_ok = False

                c_routed_list.append(core.cross_guild_carbon_routed)
                p_routed_list.append(core.cross_guild_phos_routed)
                swaps_list.append(core.ant_coord.hotswaps + core.bee_coord.hotswaps)
                pruned_list.append(core.ant_coord.links_pruned + core.bee_coord.links_pruned)
                leaks_tot += core.allelopathy_leaks

    summaries: List[BiosphereSwarmSummary] = []
    by_name: Dict[str, BiosphereSwarmSummary] = {}
    for label, _ in modes:
        a = accum[label]
        s = BiosphereSwarmSummary(
            name=label,
            mean_ant_score=round(sum(a["ant"]) / len(a["ant"]), 4),
            mean_bee_score=round(sum(a["bee"]) / len(a["bee"]), 4),
            mean_combined_score=round(sum(a["comb"]) / len(a["comb"]), 4),
            p4_sabotage_score=round(sum(a["p4"]) / len(a["p4"]), 4),
            mean_cycle_cost=round(sum(a["cost"]) / len(a["cost"]), 2),
            bad_call_pct=round(100.0 * a["bad"] / max(1, a["p34_calls"]), 2),
            final_healthy_organisms=round(sum(a["healthy"]) / len(a["healthy"]), 2),
            mean_hive_comb=round(sum(a["hive"]) / len(a["hive"]), 2),
            mean_ant_tunnels=round(sum(a["tunnel"]) / len(a["tunnel"]), 2),
            mean_flower_bloom=round(sum(a["bloom"]) / len(a["bloom"]), 2),
        )
        summaries.append(s)
        by_name[label] = s

    frac = by_name["Fractal-GlionSwarm[Ant+Myco+Bee]"]
    dense = by_name["Dense-All8-Biosphere"]
    savings = round(100.0 * (1.0 - frac.mean_cycle_cost / max(1e-6, dense.mean_cycle_cost)), 2)
    n = float(len(seeds))

    payload = {
        "seeds": list(seeds),
        "archs": [asdict(s) for s in summaries],
        "swaps": swaps_list,
        "pruned": pruned_list,
        "leaks": leaks_tot,
    }
    sha = hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()[:16]

    return FractalBiosphereReport(
        seeds=tuple(seeds),
        cycles_per_seed=cycles_per_seed,
        architectures=tuple(summaries),
        cost_savings_vs_dense_pct=savings,
        cross_guild_carbon_mean=round(sum(c_routed_list) / n, 2),
        cross_guild_phos_mean=round(sum(p_routed_list) / n, 2),
        total_hotswaps_mean=round(sum(swaps_list) / n, 2),
        links_pruned_mean=round(sum(pruned_list) / n, 2),
        allelopathy_leaks_total=leaks_tot,
        glion_safe=glion_safe,
        hot_cache_le16=hot_ok,
        determinism_sha256=sha,
    )


__all__ = [
    "BiosphereSwarmSummary",
    "FractalBiosphereReport",
    "run_fractal_biosphere_benchmark",
]
