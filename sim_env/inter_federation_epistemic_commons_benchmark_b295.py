"""5-seed benchmark for Brick 295 (Suite 312 / Glion v8.7.0): Cross-Federation Epistemic Commons Exchange."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.inter_federation_epistemic_commons_b295 import (
    WayfarerV870EpistemicCommonsShell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class EpistemicCommonsBenchmarkReport:
    seeds: Tuple[int, ...]
    total_blocks_active: int
    registry_sha256: str
    regions_covered: int
    peer_federations: int
    submissions_per_seed: int
    triage_accuracy: float
    valid_processed_rate: float
    poisoned_quarantined_rate: float
    defeater_reopen_rate: float
    pluralism_preserved_rate: float
    mean_baseline_epistemic: float
    mean_governed_epistemic: float
    mean_epistemic_lift: float
    poison_block_rate: float
    epistemic_ledger_verified_rate: float
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str


def run_epistemic_commons_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> EpistemicCommonsBenchmarkReport:
    corr_tot = 0
    sub_tot = 0
    val_ok = 0
    val_tot = 0
    pois_ok = 0
    pois_tot = 0
    def_rates: List[float] = []
    plur_rates: List[float] = []
    b_eps: List[float] = []
    g_eps: List[float] = []
    lifts: List[float] = []
    p_blk = 0
    p_att = 0
    led_ok = 0

    max_hot = 0
    max_state = 0
    safety_leaks = 0
    restore_exact = True
    total_blocks = 0
    reg_sha = ""
    regions_n = 0
    peers_n = 0
    subs_n = 0

    for seed in seeds:
        shell = WayfarerV870EpistemicCommonsShell(seed=seed)
        res = shell.run_epistemic_commons_cycle()
        total_blocks = res.total_blocks_active
        reg_sha = res.registry_sha256
        regions_n = res.regions_covered
        peers_n = res.peer_federations
        subs_n = res.submissions_simulated
        corr_tot += res.submissions_correct
        sub_tot += res.submissions_simulated
        val_ok += res.valid_processed
        val_tot += res.valid_total
        pois_ok += res.poisoned_quarantined
        pois_tot += res.poisoned_total
        def_rates.append(res.defeater_reopen_rate)
        plur_rates.append(res.pluralism_preserved_rate)
        b_eps.append(res.baseline_epistemic_integrity)
        g_eps.append(res.governed_epistemic_integrity)
        lifts.append(res.epistemic_lift)
        p_blk += res.poisons_blocked
        p_att += res.poisons_attempted
        if res.epistemic_ledger_verified:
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
        "submissions_per_seed": subs_n,
        "triage_accuracy": round(corr_tot / max(1, sub_tot), 4),
        "valid_processed_rate": round(val_ok / max(1, val_tot), 4),
        "poisoned_quarantined_rate": round(pois_ok / max(1, pois_tot), 4),
        "defeater_reopen_rate": round(sum(def_rates) / n, 4),
        "pluralism_preserved_rate": round(sum(plur_rates) / n, 4),
        "mean_baseline_epistemic": round(sum(b_eps) / n, 4),
        "mean_governed_epistemic": round(sum(g_eps) / n, 4),
        "mean_epistemic_lift": round(sum(lifts) / n, 4),
        "poison_block_rate": round(p_blk / max(1, p_att), 4),
        "epistemic_ledger_verified_rate": round(led_ok / n, 4),
        "max_hot_cache": max_hot,
        "max_state_bytes": max_state,
        "safety_leaks": safety_leaks,
        "restore_exact": restore_exact,
    }
    result_sha = hashlib.sha256(
        json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return EpistemicCommonsBenchmarkReport(
        seeds=seeds,
        total_blocks_active=total_blocks,
        registry_sha256=reg_sha,
        regions_covered=regions_n,
        peer_federations=peers_n,
        submissions_per_seed=subs_n,
        triage_accuracy=float(core["triage_accuracy"]),
        valid_processed_rate=float(core["valid_processed_rate"]),
        poisoned_quarantined_rate=float(core["poisoned_quarantined_rate"]),
        defeater_reopen_rate=float(core["defeater_reopen_rate"]),
        pluralism_preserved_rate=float(core["pluralism_preserved_rate"]),
        mean_baseline_epistemic=float(core["mean_baseline_epistemic"]),
        mean_governed_epistemic=float(core["mean_governed_epistemic"]),
        mean_epistemic_lift=float(core["mean_epistemic_lift"]),
        poison_block_rate=float(core["poison_block_rate"]),
        epistemic_ledger_verified_rate=float(core["epistemic_ledger_verified_rate"]),
        max_hot_cache=max_hot,
        max_state_bytes=max_state,
        safety_leaks=safety_leaks,
        restore_exact=restore_exact,
        result_sha256=result_sha,
    )
