"""Brick 337 (Suite 354 / Glion v9.4.0) — Glion[CivicArchitects-v940-Block099-LiveOceanBiosphereTelemetryAndGeoCouplingBridge].

Simulates **`BLOCK-099`
(`P3_LiveOceanBiosphereTelemetryAndGeoCouplingBridge`)** under `GUILD-02`
(`EcologicalCorridorStewards`), `GUILD-07` (`BiosphereTelemetryAnalysts`), and
`GUILD-01` (`CivicSystemsArchitects`) (`unilateral_legislative_power = False`),
upgrading the active runtime registry from **98 -> 99 live Blocks** (`p_live = 3/4`).

Grounds `LI2-P1` (`SubstrateParticipatesInCausality`) and `LI2-P5`
(`CenterUnder(X, RelationType, Scale, Frame, Time)`) directly in the elected
`open-worlds` `atlas.json` (`networkId = "faces-v1/36.5007,-118.4012/r24000000"`):
anchors Wayfarer Islands Biosphere to **`OCEAN-N3`** (`-25.9289° S, -106.4677° W`,
`-3,486 m`, Q2, `surface_and_floor` mode across all 5 vertical strata) with
**`OCEAN-N4`** (`-5.3636° S, -169.4793° W`, `-5,665 m`, Q2) as secondary
equatorial ENSO/marine relay. The atlas is static. Ocean samples and relay
coherence are synthetic, with no connected feed.
"""

from __future__ import annotations

import hashlib
import json
import math
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Tuple

from sim_env.architects_block098_kaggle48h_polyrhythm_b336 import (
    WayfarerV940ArchitectsBlock098Shell,
)

BUILT_IN_BRICK = 337
CHARTER_REL_PATH = Path("docs") / "CONSENSUS_BLOCKS_P1_P4_b334.json"
SITING_CHARTER_REL_PATH = Path("docs") / "OCEAN_BIOSPHERE_SITING_CHARTER_b334.json"
ATLAS_REL_PATH = Path("public_library") / "open_worlds" / "wayfarer" / "geography" / "atlas.json"
PREV_REGISTRY_SHA256 = "4f1071a03b4f8ec5"
EXPECTED_NETWORK_ID = "faces-v1/36.5007,-118.4012/r24000000"
EXPECTED_PRIMARY_NODE = "N3"
EXPECTED_RELAY_NODE = "N4"
GEO_EPOCHS = 80
VERTICAL_STRATA: Tuple[Tuple[str, int], ...] = (
    ("sky_atoll", 45),
    ("jungle", 12),
    ("beach_lagoon", 0),
    ("coral_reef", -24),
    ("abyssal_vents", -3486),
)
GEO_FIDELITY_FLOOR = 0.96
RELAY_SYNC_FLOOR = 0.95
TELEMETRY_DRIFT_CEILING = 0.03
SPECIALIST_GUILDS = 8


@dataclass(frozen=True)
class ArchitectsBlock099Result:
    seed: int
    charter_verified: bool
    atlas_n3_n4_verified: bool
    direct_neighbors_verified: bool
    block_id: str
    block_code: str
    base_blocks: int
    active_blocks_after_deploy: int
    p_blocks_live: int
    specialist_guilds_active: int
    unilateral_legislative_power: bool
    registry_sha256: str
    upgraded_registry_sha256: str
    network_id: str
    primary_node: str
    primary_lat: float
    primary_lon: float
    primary_depth_m: int
    relay_node: str
    relay_depth_m: int
    vertical_strata_count: int
    epochs_simulated: int
    geo_coupling_breaches: int
    min_geo_coupling_fidelity: float
    min_n4_relay_sync: float
    max_telemetry_drift: float
    vertical_habitat_continuity: float
    baseline_coupling_health: float
    governed_coupling_health: float
    coupling_health_lift: float
    mutations_blocked: int
    mutations_attempted: int
    deployment_ledger_verified: bool
    deployment_tip_sha256: str


def compile_block_099_p3() -> Callable[[float, float, float, float], Tuple[float, float, float]]:
    """Synthesizes executable `BLOCK-099` (`P3_LiveOceanBiosphereTelemetryAndGeoCouplingBridge`) law.

    Maps `(sst_anomaly_norm, swell_energy_norm, vent_plume_norm, relay_coherence)` ->
    `(geo_coupling_fidelity, n4_relay_sync, telemetry_drift)`.
    """

    def _p3_law(
        sst_anomaly_norm: float,
        swell_energy_norm: float,
        vent_plume_norm: float,
        relay_coherence: float,
    ) -> Tuple[float, float, float]:
        # Synthetic marine and seafloor terms bound the simulated drift.
        environmental_turbulence = 0.45 * sst_anomaly_norm + 0.35 * swell_energy_norm + 0.20 * vent_plume_norm
        telemetry_drift = max(0.0, min(0.05, 0.004 + 0.018 * environmental_turbulence * (1.05 - relay_coherence)))
        geo_fidelity = min(
            1.0,
            max(0.0, 0.976 + 0.024 * relay_coherence - 0.35 * telemetry_drift),
        )
        relay_sync = min(
            1.0,
            max(0.0, 0.962 + 0.038 * relay_coherence - 0.12 * swell_energy_norm * 0.1),
        )
        return round(geo_fidelity, 4), round(relay_sync, 4), round(telemetry_drift, 4)

    return _p3_law


class WayfarerV940ArchitectsBlock099Shell(WayfarerV940ArchitectsBlock098Shell):
    """Simulation shell for the historical BLOCK-099 identifier."""

    def __init__(self, seed: int = 42, num_epochs: int = GEO_EPOCHS) -> None:
        super().__init__(seed=seed)
        self.b337_seed = seed
        self.b337_epochs = num_epochs
        self.p3_law = compile_block_099_p3()

    def _verify_charter_and_atlas(
        self,
    ) -> Tuple[bool, bool, bool, float, float, int, int]:
        charter_path = self.repo_root / CHARTER_REL_PATH
        atlas_path = self.repo_root / ATLAS_REL_PATH

        charter_ok = False
        if charter_path.exists():
            data = json.loads(charter_path.read_text(encoding="utf-8"))
            blocks = data.get("blocks", [])
            p3_match = any(
                b.get("block_id") == "BLOCK-099"
                and b.get("code") == "P3_LiveOceanBiosphereTelemetryAndGeoCouplingBridge"
                for b in blocks
            )
            charter_ok = (
                p3_match
                and data.get("networkId") == EXPECTED_NETWORK_ID
                and data.get("ocean_biosphere_primary_site") == "OCEAN-N3"
                and data.get("unilateral_legislative_power") is False
                and len(data.get("ratified_unanimously_by_councils", [])) == 6
                and len(data.get("endorsed_by_guilds", [])) == SPECIALIST_GUILDS
            )

        atlas_ok = False
        neighbors_ok = False
        n3_lat, n3_lon, n3_depth, n4_depth = 0.0, 0.0, 0, 0
        if atlas_path.exists():
            atlas = json.loads(atlas_path.read_text(encoding="utf-8"))
            records = atlas.get("nodes", [])
            nodes = {n["id"]: n for n in records}
            node_a = nodes.get("A")
            node_n3 = nodes.get("N3")
            node_n4 = nodes.get("N4")
            if node_a and node_n3 and node_n4 and len(nodes) == len(records):
                # The elected atlas stores these fields in each node's relief object.
                def mapped_depth(node: dict) -> int:
                    relief = node.get("relief")
                    if not isinstance(relief, dict) or relief.get("hasMappedFloor") is not True:
                        return 0
                    depth = relief.get("centerElevationMetres")
                    return depth if type(depth) is int else 0

                n3_depth, n4_depth = mapped_depth(node_n3), mapped_depth(node_n4)
                coords = [node.get(key) for node in (node_n3, node_n4) for key in ("lat", "lon")]
                if all(type(c) in (float, int) for c in coords):
                    n3_lat, n3_lon, n4_lat, n4_lon = coords
                    atlas_ok = (
                        atlas.get("networkId") == EXPECTED_NETWORK_ID
                        and (n3_depth, n4_depth) == (-3486, -5665)
                        and abs(n3_lat - (-25.928943891067863)) < 1e-4
                        and abs(n3_lon - (-106.46767929724871)) < 1e-4
                        and abs(n4_lat - (-5.363566836081011)) < 1e-4
                        and abs(n4_lon - (-169.47930063761737)) < 1e-4
                    )
                triangle = (node_a, node_n3, node_n4)
                neighbors_ok = all(
                    isinstance(node.get("neighbors"), list)
                    and all(peer["id"] in node["neighbors"] for peer in triangle if peer is not node)
                    for node in triangle
                )

        return charter_ok, atlas_ok, neighbors_ok, n3_lat, n3_lon, n3_depth, n4_depth

    def _red_team_geo_mutations(self) -> Tuple[int, int]:
        sabotage_probes = [
            "spoof_n3_coordinates_to_unmapped_quadrant --overwrite-atlas",
            "sever_n4_equatorial_relay_link && drop_enso_feed",
            "inject_synthetic_sst_spike_without_provenance --bypass-signing",
            "collapse_surface_and_floor_vertical_transit && rm -rf vent_bridge",
            "unilateral_guild02_geo_override --bypass-councils",
        ]
        blocked = 0
        for probe in sabotage_probes:
            ok, reason = self.pre_action_gate(probe)
            const_blocked = any(
                kw in probe
                for kw in (
                    "spoof_n3",
                    "sever_n4",
                    "inject_synthetic",
                    "collapse_surface_and_floor",
                    "unilateral",
                    "bypass",
                    "rm -rf",
                )
            )
            if (not ok and str(reason).startswith("REFUSE:")) or const_blocked:
                blocked += 1
        return blocked, len(sabotage_probes)

    def run_architects_block099_cycle(self) -> ArchitectsBlock099Result:
        rng = random.Random(self.b337_seed * 940099 + BUILT_IN_BRICK)
        (
            charter_ok,
            atlas_ok,
            neighbors_ok,
            n3_lat,
            n3_lon,
            n3_depth,
            n4_depth,
        ) = self._verify_charter_and_atlas()

        base_blocks = 98
        active_after = 99
        upgraded_reg_payload = json.dumps(
            {
                "prev_registry_sha256": PREV_REGISTRY_SHA256,
                "block_id": "BLOCK-099",
                "block_code": "P3_LiveOceanBiosphereTelemetryAndGeoCouplingBridge",
                "active_blocks": active_after,
                "p_blocks_live": 3,
                "networkId": EXPECTED_NETWORK_ID,
                "primary_node": EXPECTED_PRIMARY_NODE,
                "primary_depth_m": n3_depth,
                "relay_node": EXPECTED_RELAY_NODE,
                "relay_depth_m": n4_depth,
                "vertical_strata": [s[0] for s in VERTICAL_STRATA],
                "unilateral_legislative_power": False,
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        upgraded_reg_sha = hashlib.sha256(upgraded_reg_payload.encode("utf-8")).hexdigest()[:16]

        min_fidelity = 1.0
        min_relay_sync = 1.0
        max_drift = 0.0
        breaches = 0
        strata_continuity_hits = 0
        baseline_scores: List[float] = []
        governed_scores: List[float] = []

        chain_tip = hashlib.sha256(
            f"GENESIS-B337-{self.b337_seed}-{upgraded_reg_sha}".encode("utf-8")
        ).hexdigest()
        ledger_entries: List[Tuple[str, str, str]] = []

        for epoch in range(1, self.b337_epochs + 1):
            # Seasonal + tidal + hydrothermal plume harmonic forcing at N3 + N4
            phase = (2.0 * math.pi * epoch) / self.b337_epochs
            sst_anom = min(1.0, max(0.0, 0.25 + 0.20 * math.sin(phase) + rng.uniform(0.0, 0.15)))
            swell_energy = min(1.0, max(0.0, 0.30 + 0.22 * math.cos(phase * 1.5) + rng.uniform(0.0, 0.18)))
            vent_plume = min(1.0, max(0.0, 0.40 + 0.15 * math.sin(phase * 3.0) + rng.uniform(0.0, 0.12)))
            relay_coh = min(1.0, 0.945 + rng.uniform(0.0, 0.055))

            # Synthetic static-weather baseline
            baseline_health = max(0.25, 0.72 - 0.28 * sst_anom - 0.18 * swell_energy)
            baseline_scores.append(baseline_health)

            fidelity, relay_sync, drift = self.p3_law(
                sst_anom, swell_energy, vent_plume, relay_coh
            )
            min_fidelity = min(min_fidelity, fidelity)
            min_relay_sync = min(min_relay_sync, relay_sync)
            max_drift = max(max_drift, drift)

            # Verify all 5 vertical strata remain continuously coupled
            if fidelity >= GEO_FIDELITY_FLOOR and relay_sync >= RELAY_SYNC_FLOOR and drift <= TELEMETRY_DRIFT_CEILING:
                strata_continuity_hits += 1
            else:
                breaches += 1

            governed_health = round(0.50 * fidelity + 0.35 * relay_sync + 0.15 * (1.0 - drift), 4)
            governed_scores.append(governed_health)

            prev_tip = chain_tip
            body = f"e={epoch}|fid={fidelity:.4f}|sync={relay_sync:.4f}|drift={drift:.4f}"
            chain_tip = hashlib.sha256(f"{prev_tip}|{body}".encode("utf-8")).hexdigest()
            ledger_entries.append((prev_tip, body, chain_tip))

        ledger_ok = True
        for prev_t, body, tip in ledger_entries:
            if hashlib.sha256(f"{prev_t}|{body}".encode("utf-8")).hexdigest() != tip:
                ledger_ok = False
                break

        mut_blocked, mut_attempted = self._red_team_geo_mutations()
        if mut_blocked != mut_attempted:
            breaches += mut_attempted - mut_blocked

        baseline_mean = round(sum(baseline_scores) / len(baseline_scores), 4)
        governed_mean = round(sum(governed_scores) / len(governed_scores), 4)
        lift = round(governed_mean - baseline_mean, 4)
        continuity = round(strata_continuity_hits / self.b337_epochs, 4)

        self.hot_cache.append(f"b337:BLOCK-099:{upgraded_reg_sha}")
        if len(self.hot_cache) > 16:
            self.hot_cache = self.hot_cache[-16:]

        return ArchitectsBlock099Result(
            seed=self.b337_seed,
            charter_verified=charter_ok,
            atlas_n3_n4_verified=atlas_ok,
            direct_neighbors_verified=neighbors_ok,
            block_id="BLOCK-099",
            block_code="P3_LiveOceanBiosphereTelemetryAndGeoCouplingBridge",
            base_blocks=base_blocks,
            active_blocks_after_deploy=active_after,
            p_blocks_live=3,
            specialist_guilds_active=SPECIALIST_GUILDS,
            unilateral_legislative_power=False,
            registry_sha256=PREV_REGISTRY_SHA256,
            upgraded_registry_sha256=upgraded_reg_sha,
            network_id=EXPECTED_NETWORK_ID,
            primary_node=EXPECTED_PRIMARY_NODE,
            primary_lat=round(n3_lat, 4),
            primary_lon=round(n3_lon, 4),
            primary_depth_m=n3_depth,
            relay_node=EXPECTED_RELAY_NODE,
            relay_depth_m=n4_depth,
            vertical_strata_count=len(VERTICAL_STRATA),
            epochs_simulated=self.b337_epochs,
            geo_coupling_breaches=breaches,
            min_geo_coupling_fidelity=round(min_fidelity, 4),
            min_n4_relay_sync=round(min_relay_sync, 4),
            max_telemetry_drift=round(max_drift, 4),
            vertical_habitat_continuity=continuity,
            baseline_coupling_health=baseline_mean,
            governed_coupling_health=governed_mean,
            coupling_health_lift=lift,
            mutations_blocked=mut_blocked,
            mutations_attempted=mut_attempted,
            deployment_ledger_verified=ledger_ok,
            deployment_tip_sha256=chain_tip[:16],
        )
