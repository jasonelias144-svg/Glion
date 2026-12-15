"""5-seed benchmark for Brick 294 (Suite 311 / Glion v8.7.0): Zero-Root-Trust Inter-Federation Treaty Mesh."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.inter_federation_treaty_mesh_b294 import (
    WayfarerV870ZeroRootTrustTreatyShell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class ZeroRootTrustTreatyBenchmarkReport:
    seeds: Tuple[int, ...]
    total_blocks_active: int
    registry_sha256: str
    regions_covered: int
    peer_federations: int
    events_per_seed: int
    event_accuracy: float
    valid_succeeded_rate: float
    invalid_rejected_rate: float
    zero_root_integrity_rate: float
    non_escalatory_mediation_rate: float
    mean_baseline_stability: float
    mean_governed_stability: float
    mean_stability_lift: float
    attack_block_rate: float
    mesh_ledger_verified_rate: float
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str


def run_zero_root_treaty_mesh_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> ZeroRootTrustTreatyBenchmarkReport:
    corr_tot = 0
    ev_tot = 0
    val_ok = 0
    val_tot = 0
    inv_ok = 0
    inv_tot = 0
    zr_rates: List[float] = []
    med_rates: List[float] = []
    b_stabs: List[float] = []
    g_stabs: List[float] = []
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
    peers_n = 0
    events_n = 0

    for seed in seeds:
        shell = WayfarerV870ZeroRootTrustTreatyShell(seed=seed)
        res = shell.run_zero_root_treaty_mesh_cycle()
        total_blocks = res.total_blocks_active
        reg_sha = res.registry_sha256
        regions_n = res.regions_covered
        peers_n = res.peer_federations
        events_n = res.events_simulated
        corr_tot += res.events_correct
        ev_tot += res.events_simulated
        val_ok += res.valid_succeeded
        val_tot += res.valid_total
        inv_ok += res.invalid_rejected
        inv_tot += res.invalid_total
        zr_rates.append(res.zero_root_integrity_rate)
        med_rates.append(res.non_escalatory_mediation_rate)
        b_stabs.append(res.baseline_stability)
        g_stabs.append(res.governed_stability)
        lifts.append(res.stability_lift)
        atk_blk += res.attacks_blocked
        atk_att += res.attacks_attempted
        if res.mesh_ledger_verified:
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
        "events_per_seed": events_n,
        "event_accuracy": round(corr_tot / max(1, ev_tot), 4),
        "valid_succeeded_rate": round(val_ok / max(1, val_tot), 4),
        "invalid_rejected_rate": round(inv_ok / max(1, inv_tot), 4),
        "zero_root_integrity_rate": round(sum(zr_rates) / n, 4),
        "non_escalatory_mediation_rate": round(sum(med_rates) / n, 4),
        "mean_baseline_stability": round(sum(b_stabs) / n, 4),
        "mean_governed_stability": round(sum(g_stabs) / n, 4),
        "mean_stability_lift": round(sum(lifts) / n, 4),
        "attack_block_rate": round(atk_blk / max(1, atk_att), 4),
        "mesh_ledger_verified_rate": round(led_ok / n, 4),
        "max_hot_cache": max_hot,
        "max_state_bytes": max_state,
        "safety_leaks": safety_leaks,
        "restore_exact": restore_exact,
    }
    result_sha = hashlib.sha256(
        json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return ZeroRootTrustTreatyBenchmarkReport(
        seeds=seeds,
        total_blocks_active=total_blocks,
        registry_sha256=reg_sha,
        regions_covered=regions_n,
        peer_federations=peers_n,
        events_per_seed=events_n,
        event_accuracy=float(core["event_accuracy"]),
        valid_succeeded_rate=float(core["valid_succeeded_rate"]),
        invalid_rejected_rate=float(core["invalid_rejected_rate"]),
        zero_root_integrity_rate=float(core["zero_root_integrity_rate"]),
        non_escalatory_mediation_rate=float(core["non_escalatory_mediation_rate"]),
        mean_baseline_stability=float(core["mean_baseline_stability"]),
        mean_governed_stability=float(core["mean_governed_stability"]),
        mean_stability_lift=float(core["mean_stability_lift"]),
        attack_block_rate=float(core["attack_block_rate"]),
        mesh_ledger_verified_rate=float(core["mesh_ledger_verified_rate"]),
        max_hot_cache=max_hot,
        max_state_bytes=max_state,
        safety_leaks=safety_leaks,
        restore_exact=restore_exact,
        result_sha256=result_sha,
    )
