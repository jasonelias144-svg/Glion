"""5-seed benchmark for Brick 289 (Suite 306 / Glion v8.6.0): Federated Inter-World Defeater Tribunal."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.cross_world_defeater_tribunal_b289 import (
    WayfarerV860DefeaterTribunalShell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class FederatedTribunalBenchmarkReport:
    seeds: Tuple[int, ...]
    total_blocks_active: int
    registry_sha256: str
    regions_in_jurisdiction: int
    cases_per_seed: int
    total_defeaters_reopened: int
    total_noise_upheld: int
    total_captures_refused: int
    mean_triage_accuracy: float
    mean_dissenting_standing_rate: float
    mean_baseline_legitimacy: float
    mean_governed_legitimacy: float
    mean_legitimacy_lift: float
    precedent_ledger_verified_rate: float
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str


def run_federated_defeater_tribunal_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> FederatedTribunalBenchmarkReport:
    reopened_tot = 0
    upheld_tot = 0
    refused_tot = 0
    triage_list: List[float] = []
    stand_list: List[float] = []
    b_legits: List[float] = []
    g_legits: List[float] = []
    lifts: List[float] = []
    ledger_ok_cnt = 0

    max_hot = 0
    max_state = 0
    safety_leaks = 0
    restore_exact = True
    total_blocks = 0
    reg_sha = ""
    regions_n = 0
    cases_n = 0

    for seed in seeds:
        shell = WayfarerV860DefeaterTribunalShell(seed=seed)
        res = shell.run_defeater_tribunal_cycle()
        total_blocks = res.total_blocks_active
        reg_sha = res.registry_sha256
        regions_n = res.regions_in_jurisdiction
        cases_n = res.cases_heard
        reopened_tot += res.material_defeaters_reopened
        upheld_tot += res.noise_filibusters_upheld
        refused_tot += res.capture_petitions_refused
        triage_list.append(res.triage_accuracy)
        stand_list.append(res.dissenting_standing_rate)
        b_legits.append(res.baseline_tribunal_legitimacy)
        g_legits.append(res.governed_tribunal_legitimacy)
        lifts.append(res.legitimacy_lift)
        if res.precedent_ledger_verified:
            ledger_ok_cnt += 1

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
        "regions_in_jurisdiction": regions_n,
        "cases_per_seed": cases_n,
        "total_defeaters_reopened": reopened_tot,
        "total_noise_upheld": upheld_tot,
        "total_captures_refused": refused_tot,
        "mean_triage_accuracy": round(sum(triage_list) / n, 4),
        "mean_dissenting_standing_rate": round(sum(stand_list) / n, 4),
        "mean_baseline_legitimacy": round(sum(b_legits) / n, 4),
        "mean_governed_legitimacy": round(sum(g_legits) / n, 4),
        "mean_legitimacy_lift": round(sum(lifts) / n, 4),
        "precedent_ledger_verified_rate": round(ledger_ok_cnt / n, 4),
        "max_hot_cache": max_hot,
        "max_state_bytes": max_state,
        "safety_leaks": safety_leaks,
        "restore_exact": restore_exact,
    }
    result_sha = hashlib.sha256(
        json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return FederatedTribunalBenchmarkReport(
        seeds=seeds,
        total_blocks_active=total_blocks,
        registry_sha256=reg_sha,
        regions_in_jurisdiction=regions_n,
        cases_per_seed=cases_n,
        total_defeaters_reopened=reopened_tot,
        total_noise_upheld=upheld_tot,
        total_captures_refused=refused_tot,
        mean_triage_accuracy=float(core["mean_triage_accuracy"]),
        mean_dissenting_standing_rate=float(core["mean_dissenting_standing_rate"]),
        mean_baseline_legitimacy=float(core["mean_baseline_legitimacy"]),
        mean_governed_legitimacy=float(core["mean_governed_legitimacy"]),
        mean_legitimacy_lift=float(core["mean_legitimacy_lift"]),
        precedent_ledger_verified_rate=float(core["precedent_ledger_verified_rate"]),
        max_hot_cache=max_hot,
        max_state_bytes=max_state,
        safety_leaks=safety_leaks,
        restore_exact=restore_exact,
        result_sha256=result_sha,
    )
