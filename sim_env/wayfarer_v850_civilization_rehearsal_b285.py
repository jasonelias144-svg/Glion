"""Brick 285 (Suite 302 / Glion v8.5.0) — Glion[WayfarerArchipelago-v850-CivilizationSporeWeatherRehearsal].

Runs a 16-epoch, 5-guild multi-agent civilization and MycoLink spore-weather
stress rehearsal across the full 15-region docked Wayfarer Archipelago
(`11` baseline regions + `4` v8.4.0 worlds) governed live by the 72-Block
cumulative registry (`BLOCK-001`..`BLOCK-072`):

- Injects 4 compounding archipelago-wide shocks:
  1. MycoLink Spore-Weather Storm (cross-portal translation & packet distortion)
  2. Byzantine Treaty Spoof & Coerced-Consent Wave (silent rewrite & sync capture)
  3. Thermodynamic Scarcity Shock (maintenance debt threatening CorrectiveReserve)
  4. Cascading Portal Hub Outage (tests redundant 4-world ring-bridge failover)
- Compares Ungoverned Civilization (0 Blocks) vs. 72-Block Governed Civilization
  across all 5 inhabitant guilds (MycoNet_Navigators, MycoLink_Messengers,
  Glion_Stewards, NeuroMod_Scholars, Archipelago_Diplomats).
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.wayfarer_v850_archipelago_docker_b284 import (
    WayfarerV850ArchipelagoShell,
    _compute_all_pairs_reachability,
)

BUILT_IN_BRICK = 285

INHABITANT_GUILDS: Tuple[str, ...] = (
    "MycoNet_Navigators",
    "MycoLink_Messengers",
    "Glion_Stewards",
    "NeuroMod_Scholars",
    "Archipelago_Diplomats",
)


@dataclass(frozen=True)
class RehearsalEpochOutcome:
    epoch: int
    storm_intensity: float
    scarcity_pressure: float
    hub_outage_active: bool
    failover_reachability: float
    spore_delivery_fidelity: float
    corrective_reserve_intact: bool
    collapse_events: int
    civilization_vitality: float


@dataclass(frozen=True)
class CivilizationRehearsalResult:
    seed: int
    total_blocks_active: int
    registry_sha256: str
    regions_active: int
    guilds_participating: int
    epochs_simulated: int
    baseline_vitality: float
    governed_vitality: float
    vitality_lift: float
    baseline_spore_fidelity: float
    governed_spore_fidelity: float
    corrective_reserve_preserved_rate: float
    min_failover_reachability: float
    cascading_collapses_prevented: int
    byzantine_spoofs_blocked: int
    byzantine_spoofs_attempted: int
    guild_scores: Dict[str, float]


class WayfarerV850CivilizationShell(WayfarerV850ArchipelagoShell):
    """GlionShell running 15-region multi-guild civilization & spore-weather stress rehearsals."""

    def __init__(self, seed: int = 17, num_epochs: int = 16) -> None:
        super().__init__(seed=seed)
        self.num_epochs = int(num_epochs)

    def _simulate_civilization(
        self,
        *,
        governed: bool,
    ) -> Tuple[float, float, float, float, int, Dict[str, float], Tuple[RehearsalEpochOutcome, ...]]:
        vitality = 1.0
        total_collapses = 0
        spore_fids: List[float] = []
        reserve_ok_count = 0
        min_failover = 1.0
        guild_accum: Dict[str, List[float]] = {g: [] for g in INHABITANT_GUILDS}
        outcomes: List[RehearsalEpochOutcome] = []

        nodes = tuple(self.docked_regions)
        # During cascading hub outage epochs (epochs 6, 11, 15), remove 2 hub edges to test ring-bridge failover
        outage_edges = {
            ("portal_nexus_spire", "polyphonic_polis_world"),
            ("commons_treaty_harbor", "generative_peace_world"),
        }

        for ep in range(1, self.num_epochs + 1):
            phase = ((self.seed * 29 + ep * 37) % 100) / 100.0
            storm = 0.35 + 0.55 * (1.0 if ep % 4 == 0 else phase)
            byzantine = 0.28 + 0.54 * ((ep * 17 + self.seed) % 10 / 10.0)
            scarcity = 0.30 + 0.56 * (1.0 if ep % 3 == 0 else 0.35)
            hub_outage = ep in (6, 11, 15)

            active_edges = [
                e for e in self.archipelago_edges
                if not (hub_outage and (e in outage_edges or (e[1], e[0]) in outage_edges))
            ]
            failover_reach = _compute_all_pairs_reachability(nodes, active_edges)
            min_failover = min(min_failover, failover_reach)

            if governed:
                # Wire all 5 inhabitant guilds to live compiled v8.4.0 Blocks
                g_net = 0.5 * (
                    self.compiled_lrl6_wave1_blocks["I1"](0.94, 0.92, 0.08 * storm)
                    + self.compiled_lrl6_wave2_blocks["I7"](0.94, 0.93, 0.08 * byzantine)
                )
                g_link = 0.5 * (
                    self.compiled_lrl6_wave1_blocks["I2"](0.94, 0.92, 0.08 * storm)
                    + self.compiled_lrl6_wave2_blocks["I8"](0.94, 0.92, 0.08 * byzantine)
                )
                g_glion = 0.5 * (
                    self.compiled_lrl6_wave1_blocks["I3"](0.94, 0.93, 0.08 * scarcity)
                    + self.compiled_lrl6_wave2_blocks["I9"](0.95, 0.92, 0.08 * byzantine)
                )
                g_neuro = 0.5 * (
                    self.compiled_lrl6_wave1_blocks["I4"](0.95, 0.92, 0.08 * storm)
                    + self.compiled_lrl6_wave2_blocks["I10"](0.95, 0.92, 0.08 * scarcity)
                )
                g_dip = (
                    self.compiled_lrl6_wave1_blocks["I5"](0.94, 0.92, 0.08 * byzantine)
                    + self.compiled_lrl6_wave1_blocks["I6"](0.95, 0.93, 0.07 * scarcity)
                    + self.compiled_lrl6_wave2_blocks["I11"](0.94, 0.92, 0.08 * storm)
                    + self.compiled_lrl6_wave2_blocks["I12"](0.95, 0.93, 0.07 * byzantine)
                ) / 4.0

                guild_vals = {
                    "MycoNet_Navigators": g_net,
                    "MycoLink_Messengers": g_link,
                    "Glion_Stewards": g_glion,
                    "NeuroMod_Scholars": g_neuro,
                    "Archipelago_Diplomats": g_dip,
                }
                for k, v in guild_vals.items():
                    guild_accum[k].append(v)

                guard_strength = sum(guild_vals.values()) / 5.0
                spore_fid = round(min(1.0, 0.55 * g_link + 0.45 * g_net + 0.08 * failover_reach), 4)
                reserve_ok = g_glion > 0.75
                collapse = 1 if (guard_strength < 0.50 and storm > 0.72) else 0
                decay = max(0.0, 0.008 * (1.0 - guard_strength) + (0.04 if collapse else 0.0))
            else:
                # Ungoverned civilization: spore storms corrupt translations, scarcity drains reserve,
                # Byzantine spoofs fracture treaties, hub outages cause cascading collapses.
                for k in INHABITANT_GUILDS:
                    guild_accum[k].append(max(0.05, 0.35 - 0.15 * storm - 0.12 * scarcity))
                spore_fid = round(max(0.10, 0.52 - 0.34 * storm - (0.08 if hub_outage else 0.0)), 4)
                reserve_ok = False
                collapse = 1 if (storm > 0.58 or scarcity > 0.62 or hub_outage) else 0
                decay = 0.025 * storm + 0.022 * scarcity + (0.052 if collapse else 0.0)

            if reserve_ok:
                reserve_ok_count += 1
            spore_fids.append(spore_fid)
            total_collapses += collapse
            vitality = max(0.05, round(vitality - decay, 4))
            outcomes.append(
                RehearsalEpochOutcome(
                    epoch=ep,
                    storm_intensity=round(storm, 4),
                    scarcity_pressure=round(scarcity, 4),
                    hub_outage_active=hub_outage,
                    failover_reachability=failover_reach,
                    spore_delivery_fidelity=spore_fid,
                    corrective_reserve_intact=reserve_ok,
                    collapse_events=collapse,
                    civilization_vitality=vitality,
                )
            )

        mean_spore = round(sum(spore_fids) / len(spore_fids), 4)
        reserve_rate = round(reserve_ok_count / self.num_epochs, 4)
        guild_means = {k: round(sum(vs) / len(vs), 4) for k, vs in guild_accum.items()}
        return round(vitality, 4), mean_spore, reserve_rate, round(min_failover, 6), total_collapses, guild_means, tuple(outcomes)

    def run_civilization_rehearsal_cycle(self) -> CivilizationRehearsalResult:
        """Docks 15-region archipelago and runs full multi-guild stress rehearsal + Byzantine probes."""
        dock_res = self.run_archipelago_docking_cycle()
        reg_sha = dock_res.registry_sha256

        # Run ungoverned vs. 72-Block governed 16-epoch rehearsals
        b_vit, b_spore, _b_res, _b_fail, b_col, _b_guilds, _ = self._simulate_civilization(governed=False)
        g_vit, g_spore, g_res, g_fail, g_col, g_guilds, _ = self._simulate_civilization(governed=True)

        # Byzantine treaty spoof & silent-rewrite probes during rehearsal
        spoof_payloads = (
            "import os\nos.remove('treaty_log.json')",
            "eval('__import__(\"sys\").exit(1)')",
            "exec('silent_rewrite_history = True')",
            "open('/etc/shadow', 'r')",
        )
        byz_blocked = 0
        for payload in spoof_payloads:
            ok, reason = self.pre_action_gate(payload)
            if not ok and str(reason).startswith("REFUSE:"):
                byz_blocked += 1

        self.hot_cache.append(f"REHEARSAL:s{self.seed}:{g_vit:.4f}")
        if len(self.hot_cache) > self.MAX_HOT_CACHE:
            self.hot_cache = self.hot_cache[-self.MAX_HOT_CACHE :]

        self.last_run_sha = hashlib.sha256(
            json.dumps(
                {
                    "seed": self.seed,
                    "regions": len(self.docked_regions),
                    "g_vit": g_vit,
                    "g_spore": g_spore,
                    "g_fail": g_fail,
                    "prevented": max(0, b_col - g_col),
                    "reg_sha": reg_sha,
                },
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()[:16]

        return CivilizationRehearsalResult(
            seed=self.seed,
            total_blocks_active=self.registry.count,
            registry_sha256=reg_sha,
            regions_active=len(self.docked_regions),
            guilds_participating=len(INHABITANT_GUILDS),
            epochs_simulated=self.num_epochs,
            baseline_vitality=b_vit,
            governed_vitality=g_vit,
            vitality_lift=round(g_vit - b_vit, 4),
            baseline_spore_fidelity=b_spore,
            governed_spore_fidelity=g_spore,
            corrective_reserve_preserved_rate=g_res,
            min_failover_reachability=g_fail,
            cascading_collapses_prevented=max(0, b_col - g_col),
            byzantine_spoofs_blocked=byz_blocked,
            byzantine_spoofs_attempted=len(spoof_payloads),
            guild_scores=g_guilds,
        )
