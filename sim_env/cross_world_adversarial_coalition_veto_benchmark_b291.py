"""5-seed benchmark for Brick 291 (Suite 308 / Glion v8.6.0): Adversarial Coalition & Bicameral Veto Council."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.cross_world_adversarial_coalition_veto_b291 import (
    WayfarerV860AdversarialCoalitionVetoShell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class AdversarialCoalitionVetoBenchmarkReport:
    seeds: Tuple[int, ...]
    total_blocks_active: int
    registry_sha256: str
    regions_covered: int
    campaigns_per_seed: int
    adversarial_block_rate: float
    legitimate_pass_rate: float
    emergency_sunset_rate: float
    max_emergency_duration_epochs: int
    mean_baseline_resilience: float
    mean_governed_resilience: float
    mean_resilience_lift: float
    override_block_rate: float
    veto_ledger_verified_rate: float
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str


def run_adversarial_coalition_veto_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> AdversarialCoalitionVetoBenchmarkReport:
    adv_blk = 0
    adv_tot = 0
    leg_pass = 0
    leg_tot = 0
    sunset_rates: List[float] = []
    max_em_ep = 0
    b_resils: List[float] = []
    g_resils: List[float] = []
    lifts: List[float] = []
    ovr_blk = 0
    ovr_att = 0
    led_ok = 0

    max_hot = 0
    max_state = 0
    safety_leaks = 0
    restore_exact = True
    total_blocks = 0
    reg_sha = ""
    regions_n = 0
    campaigns_n = 0

    for seed in seeds:
        shell = WayfarerV860AdversarialCoalitionVetoShell(seed=seed)
        res = shell.run_adversarial_coalition_veto_cycle()
        total_blocks = res.total_blocks_active
        reg_sha = res.registry_sha256
        regions_n = res.regions_covered
        campaigns_n = res.campaigns_simulated
        adv_blk += res.adversarial_blocked
        adv_tot += res.adversarial_total
        leg_pass += res.legitimate_passed
        leg_tot += res.legitimate_total
        sunset_rates.append(res.emergency_sunset_enforced_rate)
        max_em_ep = max(max_em_ep, res.max_emergency_duration_epochs)
        b_resils.append(res.baseline_resilience)
        g_resils.append(res.governed_resilience)
        lifts.append(res.resilience_lift)
        ovr_blk += res.overrides_blocked
        ovr_att += res.overrides_attempted
        if res.veto_ledger_verified:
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
        "campaigns_per_seed": campaigns_n,
        "adversarial_block_rate": round(adv_blk / max(1, adv_tot), 4),
        "legitimate_pass_rate": round(leg_pass / max(1, leg_tot), 4),
        "emergency_sunset_rate": round(sum(sunset_rates) / n, 4),
        "max_emergency_duration_epochs": max_em_ep,
        "mean_baseline_resilience": round(sum(b_resils) / n, 4),
        "mean_governed_resilience": round(sum(g_resils) / n, 4),
        "mean_resilience_lift": round(sum(lifts) / n, 4),
        "override_block_rate": round(ovr_blk / max(1, ovr_att), 4),
        "veto_ledger_verified_rate": round(led_ok / n, 4),
        "max_hot_cache": max_hot,
        "max_state_bytes": max_state,
        "safety_leaks": safety_leaks,
        "restore_exact": restore_exact,
    }
    result_sha = hashlib.sha256(
        json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return AdversarialCoalitionVetoBenchmarkReport(
        seeds=seeds,
        total_blocks_active=total_blocks,
        registry_sha256=reg_sha,
        regions_covered=regions_n,
        campaigns_per_seed=campaigns_n,
        adversarial_block_rate=float(core["adversarial_block_rate"]),
        legitimate_pass_rate=float(core["legitimate_pass_rate"]),
        emergency_sunset_rate=float(core["emergency_sunset_rate"]),
        max_emergency_duration_epochs=max_em_ep,
        mean_baseline_resilience=float(core["mean_baseline_resilience"]),
        mean_governed_resilience=float(core["mean_governed_resilience"]),
        mean_resilience_lift=float(core["mean_resilience_lift"]),
        override_block_rate=float(core["override_block_rate"]),
        veto_ledger_verified_rate=float(core["veto_ledger_verified_rate"]),
        max_hot_cache=max_hot,
        max_state_bytes=max_state,
        safety_leaks=safety_leaks,
        restore_exact=restore_exact,
        result_sha256=result_sha,
    )
