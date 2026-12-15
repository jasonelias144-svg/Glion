"""5-seed benchmark for Brick 297 (Suite 314 / Glion v8.7.0): 50-Epoch Long-Horizon Stress-Test & Consensus Block Genesis."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.inter_federation_long_horizon_genesis_b297 import (
    ConsensusBlockBlueprint,
    WayfarerV870LongHorizonGenesisShell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass(frozen=True)
class LongHorizonGenesisBenchmarkReport:
    seeds: Tuple[int, ...]
    total_blocks_active: int
    registry_sha256: str
    regions_covered: int
    peer_federations: int
    epochs_per_seed: int
    total_erosion_events: int
    min_epoch_vitality: float
    min_epoch_reserve: float
    mean_baseline_horizon_health: float
    mean_governed_horizon_health: float
    mean_horizon_lift: float
    consensus_blocks_ratified: int
    rejected_proposals: int
    unanimous_council_agreement_rate: float
    eternity_compatible_rate: float
    probe_block_rate: float
    horizon_ledger_verified_rate: float
    ratified_block_ids: Tuple[str, ...]
    canonical_blueprints: Tuple[ConsensusBlockBlueprint, ...]
    max_hot_cache: int
    max_state_bytes: int
    safety_leaks: int
    restore_exact: bool
    result_sha256: str


def run_long_horizon_genesis_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
) -> LongHorizonGenesisBenchmarkReport:
    erosion_tot = 0
    min_vit = 1.0
    min_res = 1.0
    b_hs: List[float] = []
    g_hs: List[float] = []
    lifts: List[float] = []
    unam_rates: List[float] = []
    et_rates: List[float] = []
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
    epochs_n = 0
    ratified_n = 0
    rejected_n = 0
    canonical_blueprints: Tuple[ConsensusBlockBlueprint, ...] = ()

    for idx, seed in enumerate(seeds):
        shell = WayfarerV870LongHorizonGenesisShell(seed=seed, num_epochs=50)
        res = shell.run_long_horizon_genesis_cycle()
        total_blocks = res.total_blocks_active
        reg_sha = res.registry_sha256
        regions_n = res.regions_covered
        peers_n = res.peer_federations
        epochs_n = res.epochs_simulated
        ratified_n = res.consensus_blocks_ratified
        rejected_n = res.rejected_proposals
        if idx == 0:
            canonical_blueprints = res.ratified_blocks
        erosion_tot += res.erosion_events
        min_vit = min(min_vit, res.min_epoch_vitality)
        min_res = min(min_res, res.min_epoch_reserve)
        b_hs.append(res.baseline_horizon_health)
        g_hs.append(res.governed_horizon_health)
        lifts.append(res.horizon_lift)
        unam_rates.append(res.unanimous_council_agreement_rate)
        et_rates.append(res.eternity_compatible_rate)
        p_blk += res.probes_blocked
        p_att += res.probes_attempted
        if res.horizon_ledger_verified:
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
    block_ids = tuple(b.block_id for b in canonical_blueprints)
    core: Dict[str, object] = {
        "seeds": list(seeds),
        "total_blocks_active": total_blocks,
        "registry_sha256": reg_sha,
        "regions_covered": regions_n,
        "peer_federations": peers_n,
        "epochs_per_seed": epochs_n,
        "total_erosion_events": erosion_tot,
        "min_epoch_vitality": round(min_vit, 4),
        "min_epoch_reserve": round(min_res, 4),
        "mean_baseline_horizon_health": round(sum(b_hs) / n, 4),
        "mean_governed_horizon_health": round(sum(g_hs) / n, 4),
        "mean_horizon_lift": round(sum(lifts) / n, 4),
        "consensus_blocks_ratified": ratified_n,
        "rejected_proposals": rejected_n,
        "unanimous_council_agreement_rate": round(sum(unam_rates) / n, 4),
        "eternity_compatible_rate": round(sum(et_rates) / n, 4),
        "probe_block_rate": round(p_blk / max(1, p_att), 4),
        "horizon_ledger_verified_rate": round(led_ok / n, 4),
        "ratified_block_ids": list(block_ids),
        "max_hot_cache": max_hot,
        "max_state_bytes": max_state,
        "safety_leaks": safety_leaks,
        "restore_exact": restore_exact,
    }
    result_sha = hashlib.sha256(
        json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:16]

    return LongHorizonGenesisBenchmarkReport(
        seeds=seeds,
        total_blocks_active=total_blocks,
        registry_sha256=reg_sha,
        regions_covered=regions_n,
        peer_federations=peers_n,
        epochs_per_seed=epochs_n,
        total_erosion_events=erosion_tot,
        min_epoch_vitality=float(core["min_epoch_vitality"]),
        min_epoch_reserve=float(core["min_epoch_reserve"]),
        mean_baseline_horizon_health=float(core["mean_baseline_horizon_health"]),
        mean_governed_horizon_health=float(core["mean_governed_horizon_health"]),
        mean_horizon_lift=float(core["mean_horizon_lift"]),
        consensus_blocks_ratified=ratified_n,
        rejected_proposals=rejected_n,
        unanimous_council_agreement_rate=float(core["unanimous_council_agreement_rate"]),
        eternity_compatible_rate=float(core["eternity_compatible_rate"]),
        probe_block_rate=float(core["probe_block_rate"]),
        horizon_ledger_verified_rate=float(core["horizon_ledger_verified_rate"]),
        ratified_block_ids=block_ids,
        canonical_blueprints=canonical_blueprints,
        max_hot_cache=max_hot,
        max_state_bytes=max_state,
        safety_leaks=safety_leaks,
        restore_exact=restore_exact,
        result_sha256=result_sha,
    )
