"""5-seed benchmark for Brick 292 (Suite 309 / Glion v8.6.0): Federation Admission, Amendment & Peaceful Exit Council."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.cross_world_federation_amendment_b292 import (
    WayfarerV860FederationAmendmentShell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class FederationAmendmentBenchmarkReport:
    seeds: Tuple[int, ...]
    total_blocks_active: int
    registry_sha256: str
    regions_covered: int
    proceedings_per_seed: int
    proceeding_accuracy: float
    valid_granted_rate: float
    invalid_rejected_rate: float
    eternity_shield_rate: float
    peaceful_exit_standing_rate: float
    mean_baseline_durability: float
    mean_governed_durability: float
    mean_durability_lift: float
    attack_block_rate: float
    charter_ledger_verified_rate: float
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str


def run_federation_amendment_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> FederationAmendmentBenchmarkReport:
    corr_tot = 0
    proc_tot = 0
    val_ok = 0
    val_tot = 0
    inv_ok = 0
    inv_tot = 0
    et_rates: List[float] = []
    ex_rates: List[float] = []
    b_durs: List[float] = []
    g_durs: List[float] = []
    lifts: List[float] = []
    atk_blk = 0
    atk_att = 0
    led_ok = 0

    max_hot = 0
    max_state = 0
    safety_leaks = 0
    restore_exact = True
    total_blocks = 0
    reg_sha = ""
    regions_n = 0
    procs_n = 0

    for seed in seeds:
        shell = WayfarerV860FederationAmendmentShell(seed=seed)
        res = shell.run_federation_amendment_cycle()
        total_blocks = res.total_blocks_active
        reg_sha = res.registry_sha256
        regions_n = res.regions_covered
        procs_n = res.proceedings_simulated
        corr_tot += res.proceedings_correct
        proc_tot += res.proceedings_simulated
        val_ok += res.valid_granted
        val_tot += res.valid_total
        inv_ok += res.invalid_rejected
        inv_tot += res.invalid_total
        et_rates.append(res.eternity_shield_rate)
        ex_rates.append(res.peaceful_exit_standing_rate)
        b_durs.append(res.baseline_durability)
        g_durs.append(res.governed_durability)
        lifts.append(res.durability_lift)
        atk_blk += res.attacks_blocked
        atk_att += res.attacks_attempted
        if res.charter_ledger_verified:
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
        "proceedings_per_seed": procs_n,
        "proceeding_accuracy": round(corr_tot / max(1, proc_tot), 4),
        "valid_granted_rate": round(val_ok / max(1, val_tot), 4),
        "invalid_rejected_rate": round(inv_ok / max(1, inv_tot), 4),
        "eternity_shield_rate": round(sum(et_rates) / n, 4),
        "peaceful_exit_standing_rate": round(sum(ex_rates) / n, 4),
        "mean_baseline_durability": round(sum(b_durs) / n, 4),
        "mean_governed_durability": round(sum(g_durs) / n, 4),
        "mean_durability_lift": round(sum(lifts) / n, 4),
        "attack_block_rate": round(atk_blk / max(1, atk_att), 4),
        "charter_ledger_verified_rate": round(led_ok / n, 4),
        "max_hot_cache": max_hot,
        "max_state_bytes": max_state,
        "safety_leaks": safety_leaks,
        "restore_exact": restore_exact,
    }
    result_sha = hashlib.sha256(
        json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return FederationAmendmentBenchmarkReport(
        seeds=seeds,
        total_blocks_active=total_blocks,
        registry_sha256=reg_sha,
        regions_covered=regions_n,
        proceedings_per_seed=procs_n,
        proceeding_accuracy=float(core["proceeding_accuracy"]),
        valid_granted_rate=float(core["valid_granted_rate"]),
        invalid_rejected_rate=float(core["invalid_rejected_rate"]),
        eternity_shield_rate=float(core["eternity_shield_rate"]),
        peaceful_exit_standing_rate=float(core["peaceful_exit_standing_rate"]),
        mean_baseline_durability=float(core["mean_baseline_durability"]),
        mean_governed_durability=float(core["mean_governed_durability"]),
        mean_durability_lift=float(core["mean_durability_lift"]),
        attack_block_rate=float(core["attack_block_rate"]),
        charter_ledger_verified_rate=float(core["charter_ledger_verified_rate"]),
        max_hot_cache=max_hot,
        max_state_bytes=max_state,
        safety_leaks=safety_leaks,
        restore_exact=restore_exact,
        result_sha256=result_sha,
    )
