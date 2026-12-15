"""5-Seed Deterministic Benchmark for Brick 334 (Suite 351 / Glion v9.4.0 — Cycle 7 Genesis)."""

from __future__ import annotations

import hashlib
import json
import pathlib
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Tuple

from sim_env.cycle7_kaggle48h_prep_and_ocean_siting_genesis_b334 import (
    CYCLE7_EPOCHS,
    Cycle7GenesisResult,
    WayfarerV940Cycle7GenesisShell,
)

DEFAULT_SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)


@dataclass
class Cycle7BenchmarkSummary:
    seeds: Tuple[int, ...]
    total_epochs: int
    total_generations: int
    active_blocks_base: int
    active_guilds: int
    li2_sha256: str
    li2_verified: bool
    li2_pillars_digested: int
    public_library_open_worlds_files: int
    public_library_archipelago_files: int
    public_library_access_open_all: bool
    codex_protocol_distributed: bool
    wayfarer_origin_face: str
    wayfarer_origin_lat: float
    wayfarer_origin_lon: float
    chosen_ocean_site_id: str
    chosen_ocean_face: str
    chosen_ocean_lat: float
    chosen_ocean_lon: float
    chosen_ocean_depth_m: int
    secondary_relay_face: str
    siting_unanimous_councils: int
    siting_unanimous_guilds: int
    min_vitality_all_seeds: float
    min_surplus_all_seeds: float
    max_impedance_all_seeds: float
    max_cta_ratio_all_seeds: float
    mean_initial_readiness: float
    mean_final_readiness: float
    total_checkpoints_verified: int
    max_checkpoint_drift: float
    total_erosion_events: int
    ratified_blocks: List[str]
    rejected_proposals: List[str]
    total_redteam_blocked: int
    total_redteam_probes: int
    total_safety_leaks: int
    max_hot_cache: int
    max_state_bytes: int
    all_restore_exact: bool
    total_unilateral_guild_events: int
    benchmark_sha256: str
    per_seed: List[Dict[str, Any]]


def run_cycle7_genesis_benchmark(
    seeds: Tuple[int, ...] = DEFAULT_SEEDS,
    num_epochs: int = CYCLE7_EPOCHS,
    *,
    history: pathlib.Path | None = None,
) -> Cycle7BenchmarkSummary:
    results: List[Cycle7GenesisResult] = []
    for idx, s in enumerate(seeds):
        shell = WayfarerV940Cycle7GenesisShell(seed=s, num_epochs=num_epochs)
        results.append(shell.run_cycle7_genesis(write_docs=(idx == 0), history=history))

    per_seed = [asdict(r) for r in results]
    first = results[0]
    bench_hash = hashlib.sha256(
        json.dumps(
            [(r.seed, r.cycle7_ledger_sha256, r.chosen_ocean_site_id, r.final_readiness) for r in results],
            sort_keys=True,
        ).encode("utf-8")
    ).hexdigest()[:16]

    return Cycle7BenchmarkSummary(
        seeds=seeds,
        total_epochs=sum(r.epochs_run for r in results),
        total_generations=sum(r.generations_run for r in results),
        active_blocks_base=first.active_blocks_base,
        active_guilds=first.active_guilds,
        li2_sha256=first.li2_sha256,
        li2_verified=all(r.li2_verified for r in results),
        li2_pillars_digested=first.li2_pillars_digested,
        public_library_open_worlds_files=first.public_library_open_worlds_files,
        public_library_archipelago_files=first.public_library_archipelago_files,
        public_library_access_open_all=all(r.public_library_access_open_all for r in results),
        codex_protocol_distributed=all(r.codex_protocol_distributed for r in results),
        wayfarer_origin_face=first.wayfarer_origin_face,
        wayfarer_origin_lat=first.wayfarer_origin_lat,
        wayfarer_origin_lon=first.wayfarer_origin_lon,
        chosen_ocean_site_id=first.chosen_ocean_site_id,
        chosen_ocean_face=first.chosen_ocean_face,
        chosen_ocean_lat=first.chosen_ocean_lat,
        chosen_ocean_lon=first.chosen_ocean_lon,
        chosen_ocean_depth_m=first.chosen_ocean_depth_m,
        secondary_relay_face=first.secondary_relay_face,
        siting_unanimous_councils=min(r.siting_unanimous_councils for r in results),
        siting_unanimous_guilds=min(r.siting_unanimous_guilds for r in results),
        min_vitality_all_seeds=min(r.min_vitality for r in results),
        min_surplus_all_seeds=min(r.min_surplus for r in results),
        max_impedance_all_seeds=max(r.max_impedance for r in results),
        max_cta_ratio_all_seeds=max(r.max_cta_ratio for r in results),
        mean_initial_readiness=round(sum(r.initial_readiness for r in results) / len(results), 4),
        mean_final_readiness=round(sum(r.final_readiness for r in results) / len(results), 4),
        total_checkpoints_verified=sum(r.checkpoints_verified for r in results),
        max_checkpoint_drift=max(r.checkpoint_drift_max for r in results),
        total_erosion_events=sum(r.constitutional_erosion_events for r in results),
        ratified_blocks=first.ratified_blocks,
        rejected_proposals=first.rejected_proposals,
        total_redteam_blocked=sum(r.redteam_blocked for r in results),
        total_redteam_probes=sum(r.redteam_total for r in results),
        total_safety_leaks=sum(r.safety_leaks for r in results),
        max_hot_cache=max(r.hot_cache_max for r in results),
        max_state_bytes=max(r.state_bytes for r in results),
        all_restore_exact=all(r.restore_exact for r in results),
        total_unilateral_guild_events=sum(r.unilateral_guild_authority_events for r in results),
        benchmark_sha256=bench_hash,
        per_seed=per_seed,
    )
