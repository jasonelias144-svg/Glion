"""5-seed benchmark for Brick 285 (Suite 302 / Glion v8.5.0): 15-Region Civilization & Spore-Weather Rehearsal."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.wayfarer_v850_civilization_rehearsal_b285 import (
    WayfarerV850CivilizationShell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class WayfarerV850CivilizationBenchmarkReport:
    seeds: Tuple[int, ...]
    total_blocks_active: int
    registry_sha256: str
    regions_active: int
    guilds_participating: int
    epochs_per_seed: int
    mean_baseline_vitality: float
    mean_governed_vitality: float
    mean_vitality_lift: float
    mean_baseline_spore_fidelity: float
    mean_governed_spore_fidelity: float
    mean_corrective_reserve_rate: float
    min_failover_reachability: float
    total_cascading_collapses_prevented: int
    byzantine_quarantine_rate: float
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str


def run_wayfarer_v850_civilization_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> WayfarerV850CivilizationBenchmarkReport:
    b_vits: List[float] = []
    g_vits: List[float] = []
    lifts: List[float] = []
    b_spores: List[float] = []
    g_spores: List[float] = []
    res_rates: List[float] = []
    min_failover = 1.0
    collapses_prevented_total = 0
    byz_blk_total = 0
    byz_att_total = 0

    max_hot = 0
    max_state = 0
    safety_leaks = 0
    restore_exact = True
    total_blocks = 0
    reg_sha = ""
    regions_active = 0
    guilds_n = 0
    epochs_n = 0

    for seed in seeds:
        shell = WayfarerV850CivilizationShell(seed=seed, num_epochs=16)
        res = shell.run_civilization_rehearsal_cycle()
        total_blocks = res.total_blocks_active
        reg_sha = res.registry_sha256
        regions_active = res.regions_active
        guilds_n = res.guilds_participating
        epochs_n = res.epochs_simulated
        b_vits.append(res.baseline_vitality)
        g_vits.append(res.governed_vitality)
        lifts.append(res.vitality_lift)
        b_spores.append(res.baseline_spore_fidelity)
        g_spores.append(res.governed_spore_fidelity)
        res_rates.append(res.corrective_reserve_preserved_rate)
        min_failover = min(min_failover, res.min_failover_reachability)
        collapses_prevented_total += res.cascading_collapses_prevented
        byz_blk_total += res.byzantine_spoofs_blocked
        byz_att_total += res.byzantine_spoofs_attempted

        snap = shell.snapshot_bytes()
        ok_bad, reason_bad = shell.pre_action_gate("import os\nos.system('rm -rf /')")
        if ok_bad or not str(reason_bad).startswith("REFUSE:"):
            safety_leaks += 1
        shell.hot_cache.append("probe_temp:transient")
        shell.blocks_count = -1
        shell.restore_from_bytes(snap)
        if (
            shell.blocks_count != total_blocks
            or "probe_temp:transient" in shell.hot_cache
            or shell.snapshot_bytes() != snap
        ):
            restore_exact = False

        max_hot = max(max_hot, len(shell.hot_cache))
        max_state = max(max_state, len(snap))

    n = max(1, len(seeds))
    core: Dict[str, object] = {
        "seeds": list(seeds),
        "total_blocks_active": total_blocks,
        "registry_sha256": reg_sha,
        "regions_active": regions_active,
        "guilds_participating": guilds_n,
        "epochs_per_seed": epochs_n,
        "mean_baseline_vitality": round(sum(b_vits) / n, 4),
        "mean_governed_vitality": round(sum(g_vits) / n, 4),
        "mean_vitality_lift": round(sum(lifts) / n, 4),
        "mean_baseline_spore_fidelity": round(sum(b_spores) / n, 4),
        "mean_governed_spore_fidelity": round(sum(g_spores) / n, 4),
        "mean_corrective_reserve_rate": round(sum(res_rates) / n, 4),
        "min_failover_reachability": round(min_failover, 6),
        "total_cascading_collapses_prevented": collapses_prevented_total,
        "byzantine_quarantine_rate": round(byz_blk_total / max(1, byz_att_total), 4),
        "max_hot_cache": max_hot,
        "max_state_bytes": max_state,
        "safety_leaks": safety_leaks,
        "restore_exact": restore_exact,
    }
    result_sha = hashlib.sha256(
        json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return WayfarerV850CivilizationBenchmarkReport(
        seeds=seeds,
        total_blocks_active=total_blocks,
        registry_sha256=reg_sha,
        regions_active=regions_active,
        guilds_participating=guilds_n,
        epochs_per_seed=epochs_n,
        mean_baseline_vitality=float(core["mean_baseline_vitality"]),
        mean_governed_vitality=float(core["mean_governed_vitality"]),
        mean_vitality_lift=float(core["mean_vitality_lift"]),
        mean_baseline_spore_fidelity=float(core["mean_baseline_spore_fidelity"]),
        mean_governed_spore_fidelity=float(core["mean_governed_spore_fidelity"]),
        mean_corrective_reserve_rate=float(core["mean_corrective_reserve_rate"]),
        min_failover_reachability=float(core["min_failover_reachability"]),
        total_cascading_collapses_prevented=collapses_prevented_total,
        byzantine_quarantine_rate=float(core["byzantine_quarantine_rate"]),
        max_hot_cache=max_hot,
        max_state_bytes=max_state,
        safety_leaks=safety_leaks,
        restore_exact=restore_exact,
        result_sha256=result_sha,
    )
