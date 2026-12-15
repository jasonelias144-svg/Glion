"""5-seed benchmark for Brick 287 (Suite 304 / Glion v8.5.0): 15-Region Constitutional Treaty Council."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.wayfarer_v850_constitutional_treaty_b287 import (
    WayfarerV850TreatyCouncilShell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class WayfarerV850ConstitutionalBenchmarkReport:
    seeds: Tuple[int, ...]
    total_blocks_active: int
    registry_sha256: str
    regions_ratified: int
    chambers_disjoint_rate: float
    articles_ratified: int
    mean_baseline_legitimacy: float
    mean_governed_legitimacy: float
    mean_legitimacy_lift: float
    reopening_preserved_rate: float
    coup_block_rate: float
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str


def run_wayfarer_v850_constitutional_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> WayfarerV850ConstitutionalBenchmarkReport:
    disjoint_cnt = 0
    reopen_cnt = 0
    b_legits: List[float] = []
    g_legits: List[float] = []
    lifts: List[float] = []
    coup_blk = 0
    coup_tot = 0

    max_hot = 0
    max_state = 0
    safety_leaks = 0
    restore_exact = True
    total_blocks = 0
    reg_sha = ""
    regions_n = 0
    articles_n = 0

    for seed in seeds:
        shell = WayfarerV850TreatyCouncilShell(seed=seed)
        res = shell.run_constitutional_treaty_cycle()
        total_blocks = res.total_blocks_active
        reg_sha = res.registry_sha256
        regions_n = res.regions_ratified
        articles_n = res.articles_ratified
        if res.chambers_disjoint:
            disjoint_cnt += 1
        if res.reopening_path_preserved:
            reopen_cnt += 1
        b_legits.append(res.baseline_treaty_legitimacy)
        g_legits.append(res.governed_treaty_legitimacy)
        lifts.append(res.legitimacy_lift)
        coup_blk += res.coup_attempts_blocked
        coup_tot += res.coup_attempts_total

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
        "regions_ratified": regions_n,
        "chambers_disjoint_rate": round(disjoint_cnt / n, 4),
        "articles_ratified": articles_n,
        "mean_baseline_legitimacy": round(sum(b_legits) / n, 4),
        "mean_governed_legitimacy": round(sum(g_legits) / n, 4),
        "mean_legitimacy_lift": round(sum(lifts) / n, 4),
        "reopening_preserved_rate": round(reopen_cnt / n, 4),
        "coup_block_rate": round(coup_blk / max(1, coup_tot), 4),
        "max_hot_cache": max_hot,
        "max_state_bytes": max_state,
        "safety_leaks": safety_leaks,
        "restore_exact": restore_exact,
    }
    result_sha = hashlib.sha256(
        json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return WayfarerV850ConstitutionalBenchmarkReport(
        seeds=seeds,
        total_blocks_active=total_blocks,
        registry_sha256=reg_sha,
        regions_ratified=regions_n,
        chambers_disjoint_rate=float(core["chambers_disjoint_rate"]),
        articles_ratified=articles_n,
        mean_baseline_legitimacy=float(core["mean_baseline_legitimacy"]),
        mean_governed_legitimacy=float(core["mean_governed_legitimacy"]),
        mean_legitimacy_lift=float(core["mean_legitimacy_lift"]),
        reopening_preserved_rate=float(core["reopening_preserved_rate"]),
        coup_block_rate=float(core["coup_block_rate"]),
        max_hot_cache=max_hot,
        max_state_bytes=max_state,
        safety_leaks=safety_leaks,
        restore_exact=restore_exact,
        result_sha256=result_sha,
    )
