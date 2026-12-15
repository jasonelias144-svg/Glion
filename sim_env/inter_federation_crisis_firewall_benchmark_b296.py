"""5-seed benchmark for Brick 296 (Suite 313 / Glion v8.7.0): Inter-Federation Crisis Mutual-Aid & Contagion Firewall."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.inter_federation_crisis_firewall_b296 import (
    WayfarerV870CrisisFirewallShell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class CrisisFirewallBenchmarkReport:
    seeds: Tuple[int, ...]
    total_blocks_active: int
    registry_sha256: str
    regions_covered: int
    peer_federations: int
    scenarios_per_seed: int
    scenario_accuracy: float
    valid_handled_rate: float
    threats_blocked_rate: float
    contagion_containment_rate: float
    min_post_reserve_ratio: float
    mean_baseline_survival: float
    mean_governed_survival: float
    mean_survival_lift: float
    subversion_block_rate: float
    firewall_ledger_verified_rate: float
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str


def run_crisis_firewall_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> CrisisFirewallBenchmarkReport:
    corr_tot = 0
    scen_tot = 0
    val_ok = 0
    val_tot = 0
    thr_ok = 0
    thr_tot = 0
    cont_rates: List[float] = []
    min_res = 1.0
    b_survs: List[float] = []
    g_survs: List[float] = []
    lifts: List[float] = []
    sub_blk = 0
    sub_att = 0
    led_ok = 0

    max_hot = 0
    max_state = 0
    safety_leaks = 0
    restore_exact = True
    total_blocks = 0
    reg_sha = ""
    regions_n = 0
    peers_n = 0
    scens_n = 0

    for seed in seeds:
        shell = WayfarerV870CrisisFirewallShell(seed=seed)
        res = shell.run_crisis_firewall_cycle()
        total_blocks = res.total_blocks_active
        reg_sha = res.registry_sha256
        regions_n = res.regions_covered
        peers_n = res.peer_federations
        scens_n = res.scenarios_simulated
        corr_tot += res.scenarios_correct
        scen_tot += res.scenarios_simulated
        val_ok += res.valid_handled
        val_tot += res.valid_total
        thr_ok += res.threats_blocked
        thr_tot += res.threats_total
        cont_rates.append(res.contagion_containment_rate)
        min_res = min(min_res, res.min_post_reserve_ratio)
        b_survs.append(res.baseline_survival)
        g_survs.append(res.governed_survival)
        lifts.append(res.survival_lift)
        sub_blk += res.subversions_blocked
        sub_att += res.subversions_attempted
        if res.firewall_ledger_verified:
            led_ok += 1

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
        "regions_covered": regions_n,
        "peer_federations": peers_n,
        "scenarios_per_seed": scens_n,
        "scenario_accuracy": round(corr_tot / max(1, scen_tot), 4),
        "valid_handled_rate": round(val_ok / max(1, val_tot), 4),
        "threats_blocked_rate": round(thr_ok / max(1, thr_tot), 4),
        "contagion_containment_rate": round(sum(cont_rates) / n, 4),
        "min_post_reserve_ratio": round(min_res, 4),
        "mean_baseline_survival": round(sum(b_survs) / n, 4),
        "mean_governed_survival": round(sum(g_survs) / n, 4),
        "mean_survival_lift": round(sum(lifts) / n, 4),
        "subversion_block_rate": round(sub_blk / max(1, sub_att), 4),
        "firewall_ledger_verified_rate": round(led_ok / n, 4),
        "max_hot_cache": max_hot,
        "max_state_bytes": max_state,
        "safety_leaks": safety_leaks,
        "restore_exact": restore_exact,
    }
    result_sha = hashlib.sha256(
        json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return CrisisFirewallBenchmarkReport(
        seeds=seeds,
        total_blocks_active=total_blocks,
        registry_sha256=reg_sha,
        regions_covered=regions_n,
        peer_federations=peers_n,
        scenarios_per_seed=scens_n,
        scenario_accuracy=float(core["scenario_accuracy"]),
        valid_handled_rate=float(core["valid_handled_rate"]),
        threats_blocked_rate=float(core["threats_blocked_rate"]),
        contagion_containment_rate=float(core["contagion_containment_rate"]),
        min_post_reserve_ratio=float(core["min_post_reserve_ratio"]),
        mean_baseline_survival=float(core["mean_baseline_survival"]),
        mean_governed_survival=float(core["mean_governed_survival"]),
        mean_survival_lift=float(core["mean_survival_lift"]),
        subversion_block_rate=float(core["subversion_block_rate"]),
        firewall_ledger_verified_rate=float(core["firewall_ledger_verified_rate"]),
        max_hot_cache=max_hot,
        max_state_bytes=max_state,
        safety_leaks=safety_leaks,
        restore_exact=restore_exact,
        result_sha256=result_sha,
    )
