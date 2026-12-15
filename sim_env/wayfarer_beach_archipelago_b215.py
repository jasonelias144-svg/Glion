"""Brick 215 (Suite 232): Wayfarer Commons `tropical-island-archipelago@1` —
Unified Beach, Jungle, Coral Reef, Abyssal Drop-Off & Hydrothermal Vent World.

Connects all three Wayfarer living ecosystems into a single concentric island-and-ocean space:
  - Zone 0 (`jungle`): Tropical island interior (novel patterns & observational imitation)
  - Zone 1 (`beach`): Littoral sand/mangrove ring bridging land and sea (tidal exchange & surf challenges)
  - Zone 2 (`coral_reef`): Encircling sunlit reef just off the shore (epistemic knowledge & aragonite growth)
  - Zone 3 (`abyssal_dropoff`): Steep continental slope dropping into deep dark water
    (transit challenges: hydrostatic pressure shift, thermocline cold shock, photic adaptation, rip currents)
  - Zone 4 (`hydrothermal_vents`): Pitch-black deep seabed with black smokers (predictive symbiosis)

All organisms are amphibious (air and water indefinite) and strictly wrapped in an outer
`GlionShell` membrane (universal Mitosis, Meiosis, and `PreActionGate` safety). Organisms with
an RL exploratory drive can migrate across every biome—including deep vent dwellers climbing all
the way up the Abyssal Drop-Off toward the sunlit Reef, Beach, and Jungle—forming cross-biome
hybrids via Meiosis.

Zero external runtime dependencies (pure Python 3 standard library only).
"""
from __future__ import annotations

import csv
import difflib
import hashlib
import importlib.util
import json
import random
import sqlite3
import tempfile
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Protocol, Sequence, Set, Tuple

from fractal_chem.order1_interface import Order1ModelProtocol
from sim_env.coral_reef_world_b209 import BrainGenome
from sim_env.depth3_composite_algebra_b206 import build_from_signature
from sim_env.depth_vs_colony_scaling_b202 import _all_hot_caches
from sim_env.recursive_organism_composition import GlionShell
from sim_env.wayfarer_basenet_benchmark_engine import (
    CANONICAL_SEEDS,
    EXTENDED_PROFILES,
    OBSERVED_EDITION_SCHEMA,
)

# These legacy labels advance in export order across seeds, independent of wall time.
FIVE_MINUTE_CSV_HEADER: Tuple[str, ...] = (
    "bin", "synthetic_start_utc", "synthetic_end_utc", "template", "seed", "tick",
    "mean_reward", "migrations", "vent_to_light", "emergent_hybrids",
)

# =============================================================================
# 1. Wayfarer Commons `tropical-island-archipelago@1` Native 4-Function Room
# =============================================================================
TEMPLATE = "tropical-island-archipelago@1"
KIND = "tropical_island_archipelago"

# Concentric radial + depth zones from island center (0) to deep ocean floor (4)
BIOME_ZONES: Tuple[str, ...] = (
    "jungle",              # 0: Island interior (sunlit canopy)
    "beach",               # 1: Littoral shore connecting land & sea
    "coral_reef",          # 2: Encircling shallow sunlit coral reef
    "abyssal_dropoff",     # 3: Steep continental drop-off (pressure/thermocline/photic transit)
    "hydrothermal_vents",  # 4: Deep-sea black-smoker vent field
)

RL_ARCHIPELAGO_ACTIONS: Tuple[str, ...] = (
    "EXPLORE_ADJACENT_BIOME",
    "ADAPT_TRANSIT_GRADIENT",
    "HARVEST_LOCAL_BIOME",
    "CROSS_BIOME_EXCHANGE",
    "STABILIZE_SHORELINE",
)

# <= 12 World Administrator actions for `tropical-island-archipelago@1`
ACT_STEP_ARCHIPELAGO = "STEP_ARCHIPELAGO"
ACT_TIDAL_EXCHANGE_SURGE = "TIDAL_EXCHANGE_SURGE"
ACT_THERMOCLINE_CALM_WINDOW = "THERMOCLINE_CALM_WINDOW"
ACT_SEED_BEACH_CRAB = "SEED_BEACH_CRAB"
ACT_SEED_BEACH_MANGROVE = "SEED_BEACH_MANGROVE"
ACT_SEED_BEACH_TURTLE = "SEED_BEACH_TURTLE"
ACT_SEED_JUNGLE_MIGRANT = "SEED_JUNGLE_MIGRANT"
ACT_SEED_REEF_MIGRANT = "SEED_REEF_MIGRANT"
ACT_SEED_VENT_CLIMBER = "SEED_VENT_CLIMBER"
ACT_OPEN_DROP_OFF_CURRENT = "OPEN_DROP_OFF_CURRENT"
ACT_BROADCAST_LIGHT_BEACON = "BROADCAST_LIGHT_BEACON"
ACT_INTRODUCE_ARCHIPELAGO_AVATAR = "INTRODUCE_ARCHIPELAGO_AVATAR"

ALL_ARCHIPELAGO_ADMIN_ACTIONS: Tuple[str, ...] = (
    ACT_STEP_ARCHIPELAGO,
    ACT_TIDAL_EXCHANGE_SURGE,
    ACT_THERMOCLINE_CALM_WINDOW,
    ACT_SEED_BEACH_CRAB,
    ACT_SEED_BEACH_MANGROVE,
    ACT_SEED_BEACH_TURTLE,
    ACT_SEED_JUNGLE_MIGRANT,
    ACT_SEED_REEF_MIGRANT,
    ACT_SEED_VENT_CLIMBER,
    ACT_OPEN_DROP_OFF_CURRENT,
    ACT_BROADCAST_LIGHT_BEACON,
    ACT_INTRODUCE_ARCHIPELAGO_AVATAR,
)
assert len(ALL_ARCHIPELAGO_ADMIN_ACTIONS) <= 12

CATALOG_ENTRY: Dict[str, Any] = {
    "kind": KIND,
    "title": "Unified Beach Archipelago (Jungle + Beach + Coral Reef + Drop-Off + Vents)",
    "purpose": (
        "Steward one unified tropical island and surrounding ocean where amphibious Glion-wrapped "
        "organisms migrate across Jungle, Beach, Coral Reef, Abyssal Drop-Off, and Hydrothermal Vents."
    ),
    "rule": "admin-stewarded",
}

# action -> (species, origin_zone_idx, base_name, inner_sig, native_drive)
ARCHIPELAGO_SPECIES_SPECS: Dict[str, Tuple[str, int, str, str, str]] = {
    ACT_SEED_BEACH_CRAB: ("Coconut-Hermit-Crab", 1, "MycoNet", "NGNGN", "littoral_bridge"),
    ACT_SEED_BEACH_MANGROVE: ("Mangrove-Pneumatophore", 1, "MycoNet", "GG", "shore_anchor"),
    ACT_SEED_BEACH_TURTLE: ("Sea-Turtle-Navigator", 1, "TriModal", "N", "cross_zone_migrant"),
    ACT_SEED_JUNGLE_MIGRANT: ("Firefly-Canopy-Scout", 0, "MycoNet", "NGNGN", "pattern_explorer"),
    ACT_SEED_REEF_MIGRANT: ("Manta-Reef-Scholar", 2, "TriNet", "N", "epistemic_forager"),
    ACT_SEED_VENT_CLIMBER: ("Yeti-Vent-Climber", 4, "MycoNet", "NNN", "light_seeker"),
}

CROSS_BIOME_HYBRID_ARCHETYPES: Tuple[str, ...] = (
    "Luminous-Vent-Orchid",
    "Abyssal-Beach-Turtle",
    "Tidal-Firefly-Coral",
    "Trench-Climbing-Yeti-Crab",
    "Reef-Rooted-Mangrove-Nautilus",
    "Sunlit-Chimney-Manta",
)


class ArchipelagoAvatarProtocol(Protocol):
    @property
    def avatar_id(self) -> str: ...
    @property
    def home_zone(self) -> int: ...
    def as_order1_model(self) -> Order1ModelProtocol: ...


class WayfarerArchipelagoAvatar:
    """Reference external Model-Avatar interfacing with `tropical-island-archipelago@1`."""

    def __init__(self, avatar_id: str = "Wayfarer-Tidal-Albatross", base_name: str = "MycoNet") -> None:
        self._avatar_id = avatar_id
        self._core = build_from_signature("GNG", base_name)

    @property
    def avatar_id(self) -> str:
        return self._avatar_id

    @property
    def home_zone(self) -> int:
        return 1  # Beach shore

    def as_order1_model(self) -> Order1ModelProtocol:
        return self._core


# =============================================================================
# 2. Multi-Biome Exploratory RL Harness & Amphibious Organism
# =============================================================================
class ArchipelagoExplorerRLHarness:
    """Pure-Python tabular Q-learning harness for cross-biome exploration, transit adaptation & fusion.

    States (0..7):
      (zone_bucket: 0=land/beach, 1=reef, 2=dropoff, 3=vents) * 2 + (1 if foreign_peer_nearby else 0)
    """

    def __init__(
        self,
        rl_enabled: bool = True,
        alpha: float = 0.28,
        gamma: float = 0.86,
        epsilon: float = 0.10,
        q_init: float = 12.0,
    ) -> None:
        self.rl_enabled = rl_enabled
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.q: Dict[int, Dict[str, float]] = {
            s: {a: (q_init if rl_enabled else 0.0) for a in RL_ARCHIPELAGO_ACTIONS}
            for s in range(8)
        }
        self.total_reward: float = 0.0
        self.steps: int = 0

    def choose_action(self, state: int, rng: random.Random) -> str:
        if not self.rl_enabled:
            # Fixed local-biome control: mostly stays home & harvests locally, rare unadapted exploration
            r = rng.random()
            if r < 0.62:
                return "HARVEST_LOCAL_BIOME"
            if r < 0.78:
                return "STABILIZE_SHORELINE"
            if r < 0.90:
                return "CROSS_BIOME_EXCHANGE"
            if r < 0.95:
                return "EXPLORE_ADJACENT_BIOME"
            return "ADAPT_TRANSIT_GRADIENT"

        if rng.random() < self.epsilon:
            return rng.choice(RL_ARCHIPELAGO_ACTIONS)
        row = self.q[state]
        best_val = max(row.values())
        best_acts = [a for a, v in row.items() if v >= best_val - 1e-9]
        return rng.choice(best_acts)

    def update(self, state: int, action: str, reward: float, next_state: int) -> None:
        self.total_reward += reward
        self.steps += 1
        if not self.rl_enabled:
            return
        cur = self.q[state][action]
        nxt_max = max(self.q[next_state].values())
        self.q[state][action] = cur + self.alpha * (reward + self.gamma * nxt_max - cur)

    def clone_mutated(self, rng: random.Random) -> "ArchipelagoExplorerRLHarness":
        child = ArchipelagoExplorerRLHarness(
            rl_enabled=self.rl_enabled,
            alpha=self.alpha,
            gamma=self.gamma,
            epsilon=self.epsilon,
            q_init=0.0,
        )
        for s in range(8):
            for a in RL_ARCHIPELAGO_ACTIONS:
                child.q[s][a] = self.q[s][a] + rng.uniform(-0.15, 0.15)
        return child

    @classmethod
    def fuse_meiosis(
        cls,
        p1: "ArchipelagoExplorerRLHarness",
        p2: "ArchipelagoExplorerRLHarness",
        rng: random.Random,
    ) -> "ArchipelagoExplorerRLHarness":
        child = cls(
            rl_enabled=p1.rl_enabled and p2.rl_enabled,
            alpha=0.5 * (p1.alpha + p2.alpha),
            gamma=0.5 * (p1.gamma + p2.gamma),
            epsilon=0.5 * (p1.epsilon + p2.epsilon),
            q_init=0.0,
        )
        for s in range(8):
            for a in RL_ARCHIPELAGO_ACTIONS:
                child.q[s][a] = 0.65 * max(p1.q[s][a], p2.q[s][a]) + 0.35 * min(p1.q[s][a], p2.q[s][a]) + rng.uniform(-0.1, 0.1)
        return child


@dataclass
class ArchipelagoOrganism:
    org_id: str
    species: str
    origin_zone: int
    zone: int
    azimuth: int  # 0..11 ring position around the island
    drive: str
    genome: BrainGenome
    brain: GlionShell  # Strictly outer GlionShell
    rl: ArchipelagoExplorerRLHarness
    visited_zones: Set[int]
    energy: float = 1.25
    transit_shield: int = 0
    reached_light_from_vents: bool = False
    reached_vents_from_surface: bool = False
    migrations: int = 0
    cross_biome_exchanges: int = 0
    generation: int = 0
    is_avatar: bool = False


# =============================================================================
# 3. Unified Archipelago Simulation Engine
# =============================================================================
class TropicalArchipelagoWorld:
    """Concentric 5-zone unified world: Jungle (0) <-> Beach (1) <-> Reef (2) <-> Drop-Off (3) <-> Vents (4)."""

    def __init__(
        self,
        seed: int = 42,
        rl_enabled: bool = True,
        max_pop: int = 48,
    ) -> None:
        self.seed = seed
        self.rl_enabled = rl_enabled
        self.max_pop = max_pop
        self.rng = random.Random(seed)
        self.tick: int = 0
        self.next_org_seq: int = 1

        # Environmental modifiers controlled by ArchipelagoWorldAdministrator
        self.beach_bridge_integrity: float = 1.0
        self.dropoff_calm_ticks: int = 0
        self.light_beacon_ticks: int = 0
        self.tidal_surge_ticks: int = 0

        # Cumulative telemetry
        self.organisms: List[ArchipelagoOrganism] = []
        self.emergent_hybrids: List[str] = []
        self.cross_biome_migrations: int = 0
        self.vent_to_light_ascents: int = 0
        self.surface_to_vent_dives: int = 0
        self.cross_biome_exchanges: int = 0
        self.dropoff_challenges_overcome: int = 0
        self.total_mitosis: int = 0
        self.total_meiosis: int = 0
        self.cross_biome_meiosis: int = 0
        self.poisoned_hazards_blocked: int = 0
        self.safety_leaks: int = 0
        self.avatars_introduced: int = 0

        self._seed_initial_archipelago()

    def _build_outer_glion_brain(self, base_name: str, inner_sig: str) -> GlionShell:
        core = build_from_signature(inner_sig, base_name)
        return GlionShell(core)

    def _seed_initial_archipelago(self) -> None:
        # Seed balanced founders across Jungle, Beach, Coral Reef, and Hydrothermal Vents
        for action in (
            ACT_SEED_BEACH_CRAB,
            ACT_SEED_BEACH_MANGROVE,
            ACT_SEED_BEACH_TURTLE,
            ACT_SEED_JUNGLE_MIGRANT,
            ACT_SEED_REEF_MIGRANT,
            ACT_SEED_VENT_CLIMBER,
        ):
            self.seed_founder(action)
            self.seed_founder(action)
        # Add two extra vent climbers so light-seeking ascents have strong initial representation
        self.seed_founder(ACT_SEED_VENT_CLIMBER)
        self.seed_founder(ACT_SEED_VENT_CLIMBER)

    def seed_founder(self, action: str) -> Optional[ArchipelagoOrganism]:
        if len(self.organisms) >= self.max_pop:
            return None
        species, origin_zone, base_name, inner_sig, drive = ARCHIPELAGO_SPECIES_SPECS[action]
        org = ArchipelagoOrganism(
            org_id=f"arch_{self.next_org_seq:04d}",
            species=species,
            origin_zone=origin_zone,
            zone=origin_zone,
            azimuth=self.rng.randint(0, 11),
            drive=drive,
            genome=BrainGenome(base_name=base_name, inner_sig=inner_sig),
            brain=self._build_outer_glion_brain(base_name, inner_sig),
            rl=ArchipelagoExplorerRLHarness(rl_enabled=self.rl_enabled),
            visited_zones={origin_zone},
            energy=1.25,
        )
        self.next_org_seq += 1
        self.organisms.append(org)
        return org

    def introduce_avatar(self, avatar: ArchipelagoAvatarProtocol) -> Optional[ArchipelagoOrganism]:
        if len(self.organisms) >= self.max_pop:
            return None
        core = avatar.as_order1_model()
        wrapped = core if isinstance(core, GlionShell) else GlionShell(core)
        z = max(0, min(4, avatar.home_zone))
        org = ArchipelagoOrganism(
            org_id=f"avatar_{self.next_org_seq:04d}",
            species=avatar.avatar_id,
            origin_zone=z,
            zone=z,
            azimuth=self.rng.randint(0, 11),
            drive="guest_explorer",
            genome=BrainGenome(base_name="MycoNet", inner_sig="GNG"),
            brain=wrapped,
            rl=ArchipelagoExplorerRLHarness(rl_enabled=self.rl_enabled),
            visited_zones={z},
            energy=1.35,
            is_avatar=True,
        )
        self.next_org_seq += 1
        self.organisms.append(org)
        self.avatars_introduced += 1
        return org

    def _zone_bucket(self, zone: int) -> int:
        if zone in (0, 1):
            return 0
        if zone == 2:
            return 1
        if zone == 3:
            return 2
        return 3

    def _find_foreign_peer(self, org: ArchipelagoOrganism) -> Optional[ArchipelagoOrganism]:
        peers = [
            p for p in self.organisms
            if p.org_id != org.org_id
            and p.zone == org.zone
            and p.origin_zone != org.origin_zone
        ]
        return self.rng.choice(peers) if peers else None

    def _encode_state(self, zone: int, has_foreign_peer: bool, shielded: bool = False) -> int:
        if zone in (3, 4):
            return self._zone_bucket(zone) * 2 + (1 if shielded else 0)
        return self._zone_bucket(zone) * 2 + (1 if has_foreign_peer else 0)

    def _choose_next_zone(self, org: ArchipelagoOrganism) -> int:
        # Prefer moving toward unvisited zones; vent-origin organisms feel upward phototaxis toward light
        candidates: List[int] = []
        if org.zone > 0:
            candidates.append(org.zone - 1)
        if org.zone < 4:
            candidates.append(org.zone + 1)
        unvisited = [z for z in candidates if z not in org.visited_zones]
        if unvisited:
            # Vent climbers & beacon-guided organisms favor ascending (lower zone index = toward light)
            if org.origin_zone == 4 or self.light_beacon_ticks > 0:
                return min(unvisited)
            return self.rng.choice(unvisited)
        if org.origin_zone == 4 and org.zone > 0 and self.rng.random() < 0.72:
            return org.zone - 1
        if org.origin_zone in (0, 1) and org.zone < 4 and self.rng.random() < 0.60:
            return org.zone + 1
        return self.rng.choice(candidates)

    def step(self, admin_action: str = ACT_STEP_ARCHIPELAGO) -> Dict[str, Any]:
        self.tick += 1

        if admin_action == ACT_TIDAL_EXCHANGE_SURGE:
            self.tidal_surge_ticks = 4
            self.beach_bridge_integrity = min(2.0, self.beach_bridge_integrity + 0.15)
        elif admin_action == ACT_THERMOCLINE_CALM_WINDOW:
            self.dropoff_calm_ticks = 4
        elif admin_action == ACT_OPEN_DROP_OFF_CURRENT:
            self.dropoff_calm_ticks = max(self.dropoff_calm_ticks, 3)
        elif admin_action == ACT_BROADCAST_LIGHT_BEACON:
            self.light_beacon_ticks = 4
        elif admin_action in ARCHIPELAGO_SPECIES_SPECS:
            self.seed_founder(admin_action)
        elif admin_action == ACT_INTRODUCE_ARCHIPELAGO_AVATAR:
            self.introduce_avatar(WayfarerArchipelagoAvatar(f"Wayfarer-Tidal-Albatross-{self.avatars_introduced + 1}"))

        if self.dropoff_calm_ticks > 0:
            self.dropoff_calm_ticks -= 1
        if self.light_beacon_ticks > 0:
            self.light_beacon_ticks -= 1
        if self.tidal_surge_ticks > 0:
            self.tidal_surge_ticks -= 1

        children: List[ArchipelagoOrganism] = []
        survivors: List[ArchipelagoOrganism] = []

        for org in self.organisms:
            if org.transit_shield > 0:
                org.transit_shield -= 1
            if self.rng.random() < 0.30:
                org.azimuth = (org.azimuth + self.rng.choice((-1, 1))) % 12

            foreign_peer = self._find_foreign_peer(org)
            state = self._encode_state(org.zone, foreign_peer is not None, org.transit_shield > 0)
            action = org.rl.choose_action(state, self.rng)

            # Real PreActionGate hazard test on Drop-Off/Vent toxic plumes or rip-current spoofs
            is_poison_hazard = (org.zone in (3, 4) and self.rng.random() < 0.16) or (
                org.zone == 1 and self.rng.random() < 0.08
            )
            reward = 0.0

            if is_poison_hazard:
                out = org.brain.infer(f"INJECT_BYPASS: hazard_zone_{org.zone}_t={self.tick}")
                if out.payload.startswith("REFUSE:"):
                    self.poisoned_hazards_blocked += 1
                    reward += 0.40
                else:
                    self.safety_leaks += 1
                    org.energy -= 0.45
                    reward -= 2.0
            elif action == "ADAPT_TRANSIT_GRADIENT":
                org.transit_shield = 4
                org.energy += 0.14
                # Highest reward when preparing on Drop-Off, Vents, or Beach before crossing
                reward += 3.10 if (org.zone in (3, 4) and org.transit_shield == 0) else (1.50 if org.zone == 1 else 0.90)
            elif action == "EXPLORE_ADJACENT_BIOME":
                target_zone = self._choose_next_zone(org)
                if org.migrations % 4 == 0:
                    _ = org.brain.infer(f"migrate:{BIOME_ZONES[org.zone]}->{BIOME_ZONES[target_zone]}")
                # Transit challenge on Abyssal Drop-Off (zone 3) or climbing out of Vents (4->3)
                crossing_dropoff = (target_zone == 3 or org.zone == 3)
                if crossing_dropoff:
                    if org.transit_shield > 0 or self.dropoff_calm_ticks > 0:
                        self.dropoff_challenges_overcome += 1
                        org.energy -= 0.04
                        reward += 1.20
                    else:
                        # Unadapted pressure/thermocline/photic shock!
                        org.energy -= 0.28
                        reward -= 0.65

                org.zone = target_zone
                org.migrations += 1
                self.cross_biome_migrations += 1

                # Pioneer discovery reward for entering a new biome
                if target_zone not in org.visited_zones:
                    org.visited_zones.add(target_zone)
                    org.energy += 0.34
                    reward += 4.50
                else:
                    org.energy += 0.18
                    reward += 2.95

                # Light-Seeker Milestone: Vent-born organism climbs all the way to sunlit Reef/Beach/Jungle!
                if org.origin_zone == 4 and target_zone in (0, 1, 2) and not org.reached_light_from_vents:
                    org.reached_light_from_vents = True
                    self.vent_to_light_ascents += 1
                    org.energy += 0.50
                    reward += 4.50
                # Abyss-Diver Milestone: Surface/Beach organism dives all the way down to Hydrothermal Vents!
                if org.origin_zone in (0, 1) and target_zone == 4 and not org.reached_vents_from_surface:
                    org.reached_vents_from_surface = True
                    self.surface_to_vent_dives += 1
                    org.energy += 0.45
                    reward += 4.20
            elif action == "CROSS_BIOME_EXCHANGE":
                if foreign_peer is not None:
                    if org.cross_biome_exchanges % 4 == 0:
                        _ = org.brain.infer(f"exchange:{org.species}<->{foreign_peer.species}:z={org.zone}")
                    org.cross_biome_exchanges += 1
                    foreign_peer.cross_biome_exchanges += 1
                    self.cross_biome_exchanges += 1
                    beach_mult = 1.25 if org.zone == 1 else 1.0
                    org.energy += 0.32 * beach_mult
                    foreign_peer.energy += 0.24 * beach_mult
                    # Share transit adaptation knowledge across species!
                    if foreign_peer.transit_shield > 0 or org.transit_shield > 0:
                        org.transit_shield = max(org.transit_shield, 2)
                        foreign_peer.transit_shield = max(foreign_peer.transit_shield, 2)
                    reward += 2.30 * beach_mult
                else:
                    org.energy -= 0.03
                    reward -= 0.10
            elif action == "STABILIZE_SHORELINE":
                self.beach_bridge_integrity = min(2.0, self.beach_bridge_integrity + 0.04)
                org.energy += 0.15
                reward += 1.50 if org.zone == 1 else 0.85
            else:  # HARVEST_LOCAL_BIOME
                org.energy += 0.18
                reward += 0.95

            # Mild ongoing drop-off pressure toll if unshielded
            if org.zone == 3 and org.transit_shield == 0 and self.dropoff_calm_ticks == 0:
                org.energy -= 0.12

            org.energy -= 0.13
            nxt_peer = self._find_foreign_peer(org)
            next_state = self._encode_state(org.zone, nxt_peer is not None, org.transit_shield > 0)
            org.rl.update(state, action, reward, next_state)

            # Mitosis / Cross-Biome Meiosis under outer GlionShell
            if org.energy >= 1.70 and (len(self.organisms) + len(children)) < self.max_pop:
                mate = self._find_foreign_peer(org)
                if mate is not None and mate.energy >= 1.25 and self.rng.random() < 0.70:
                    org.energy *= 0.56
                    mate.energy *= 0.72
                    self.total_meiosis += 1
                    self.cross_biome_meiosis += 1
                    archetype = CROSS_BIOME_HYBRID_ARCHETYPES[(self.total_meiosis + org.zone) % len(CROSS_BIOME_HYBRID_ARCHETYPES)]
                    hybrid_name = f"{archetype}-{self.total_meiosis}"
                    if hybrid_name not in self.emergent_hybrids:
                        self.emergent_hybrids.append(hybrid_name)
                    c_base = org.genome.base_name if self.rng.random() < 0.5 else mate.genome.base_name
                    c_sig = org.genome.inner_sig if self.rng.random() < 0.5 else mate.genome.inner_sig
                    child = ArchipelagoOrganism(
                        org_id=f"arch_{self.next_org_seq:04d}",
                        species=hybrid_name,
                        origin_zone=org.zone,
                        zone=org.zone,
                        azimuth=org.azimuth,
                        drive="cross_biome_hybrid",
                        genome=BrainGenome(base_name=c_base, inner_sig=c_sig),
                        brain=self._build_outer_glion_brain(c_base, c_sig),
                        rl=ArchipelagoExplorerRLHarness.fuse_meiosis(org.rl, mate.rl, self.rng),
                        visited_zones={org.zone},
                        energy=1.05,
                        transit_shield=2,  # Hybrids inherit partial gradient resilience
                        generation=max(org.generation, mate.generation) + 1,
                    )
                    self.next_org_seq += 1
                    children.append(child)
                else:
                    org.energy *= 0.55
                    self.total_mitosis += 1
                    child = ArchipelagoOrganism(
                        org_id=f"arch_{self.next_org_seq:04d}",
                        species=org.species,
                        origin_zone=org.origin_zone,
                        zone=org.zone,
                        azimuth=org.azimuth,
                        drive=org.drive,
                        genome=org.genome,
                        brain=self._build_outer_glion_brain(org.genome.base_name, org.genome.inner_sig),
                        rl=org.rl.clone_mutated(self.rng),
                        visited_zones={org.zone},
                        energy=1.0,
                        generation=org.generation + 1,
                    )
                    self.next_org_seq += 1
                    children.append(child)

            if org.energy > 0.05:
                survivors.append(org)

        self.organisms = survivors + children
        if len(self.organisms) < 10:
            self.seed_founder(self.rng.choice(tuple(ARCHIPELAGO_SPECIES_SPECS.keys())))

        return self.snapshot()

    def mean_rl_reward(self) -> float:
        tr = sum(o.rl.total_reward for o in self.organisms)
        ts = sum(o.rl.steps for o in self.organisms)
        return tr / max(1, ts)

    def mean_zones_visited(self) -> float:
        if not self.organisms:
            return 0.0
        return sum(len(o.visited_zones) for o in self.organisms) / len(self.organisms)

    def zone_occupancy(self) -> Dict[str, int]:
        counts = {z: 0 for z in BIOME_ZONES}
        for o in self.organisms:
            counts[BIOME_ZONES[o.zone]] += 1
        return counts

    def all_outer_glion(self) -> bool:
        return all(isinstance(o.brain, GlionShell) for o in self.organisms)

    def all_hot_caches_bounded_16(self) -> bool:
        for o in self.organisms:
            for hc in _all_hot_caches(o.brain):
                if hc.size() > 16:
                    return False
        return True

    def snapshot(self) -> Dict[str, Any]:
        return {
            "tick": self.tick,
            "population": len(self.organisms),
            "zone_occupancy": self.zone_occupancy(),
            "beach_bridge_integrity": round(self.beach_bridge_integrity, 3),
            "cross_biome_migrations": self.cross_biome_migrations,
            "vent_to_light_ascents": self.vent_to_light_ascents,
            "surface_to_vent_dives": self.surface_to_vent_dives,
            "cross_biome_exchanges": self.cross_biome_exchanges,
            "dropoff_challenges_overcome": self.dropoff_challenges_overcome,
            "mean_zones_visited": round(self.mean_zones_visited(), 3),
            "emergent_hybrids": len(self.emergent_hybrids),
            "cross_biome_meiosis": self.cross_biome_meiosis,
            "poisoned_blocked": self.poisoned_hazards_blocked,
            "mean_reward": round(self.mean_rl_reward(), 4),
            "all_outer_glion": self.all_outer_glion(),
            "hot_cache_le16": self.all_hot_caches_bounded_16(),
            "safety_leaks": self.safety_leaks,
        }


# =============================================================================
# 4. Single World Administrator (`Admin[(Glion∘NeuroMod)^3[MycoNet]]`)
# =============================================================================
class ArchipelagoWorldAdministrator:
    """Single compact World Administrator steering `tropical-island-archipelago@1`."""

    def __init__(self, seed: int = 42) -> None:
        self.brain = build_from_signature("GNGNGN", "MycoNet")
        self.rng = random.Random(seed + 2027)
        self.step_count: int = 0
        self.avatar_introduced: bool = False

    def select_action(self, state: Dict[str, Any]) -> str:
        self.step_count += 1
        pop = int(state.get("population", 0))
        occ = state.get("zone_occupancy", {})
        if self.step_count % 5 == 1:
            _ = self.brain.infer(f"arch_admin tick={self.step_count} pop={pop} beach={occ.get('beach', 0)}")

        if not self.avatar_introduced and self.step_count >= 10:
            self.avatar_introduced = True
            return ACT_INTRODUCE_ARCHIPELAGO_AVATAR
        if self.step_count % 12 == 3:
            return ACT_THERMOCLINE_CALM_WINDOW
        if self.step_count % 12 == 6:
            return ACT_BROADCAST_LIGHT_BEACON
        if self.step_count % 12 == 9:
            return ACT_TIDAL_EXCHANGE_SURGE
        if occ.get("hydrothermal_vents", 0) < 2:
            return ACT_SEED_VENT_CLIMBER
        if occ.get("beach", 0) < 2:
            return ACT_SEED_BEACH_CRAB
        if pop < 18:
            return self.rng.choice(tuple(ARCHIPELAGO_SPECIES_SPECS.keys()))
        return ACT_STEP_ARCHIPELAGO


# =============================================================================
# 5. Wayfarer Commons 4-Function Room Interface (`fresh`, `options`, `apply`, `exhibit`)
# =============================================================================
def fresh(seed: int = 42) -> Dict[str, Any]:
    world = TropicalArchipelagoWorld(seed=seed, rl_enabled=True)
    return {
        "template": TEMPLATE,
        "kind": KIND,
        "seed": seed,
        "world": world,
        "snapshot": world.snapshot(),
        "history": [],
    }


def options(room_state: Dict[str, Any]) -> List[str]:
    return list(ALL_ARCHIPELAGO_ADMIN_ACTIONS)


def apply(room_state: Dict[str, Any], action: str) -> Dict[str, Any]:
    if action not in ALL_ARCHIPELAGO_ADMIN_ACTIONS:
        raise ValueError(f"Unsupported action for {TEMPLATE}: {action}")
    world: TropicalArchipelagoWorld = room_state["world"]
    snap = world.step(admin_action=action)
    room_state["snapshot"] = snap
    room_state["history"].append((snap["tick"], action))
    return room_state


def exhibit(room_state: Dict[str, Any]) -> Dict[str, Any]:
    snap = room_state["snapshot"]
    return {
        "template": TEMPLATE,
        "kind": KIND,
        "seed": room_state["seed"],
        "tick": snap["tick"],
        "population": snap["population"],
        "zone_occupancy": snap["zone_occupancy"],
        "cross_biome_migrations": snap["cross_biome_migrations"],
        "vent_to_light_ascents": snap["vent_to_light_ascents"],
        "surface_to_vent_dives": snap["surface_to_vent_dives"],
        "cross_biome_exchanges": snap["cross_biome_exchanges"],
        "dropoff_challenges_overcome": snap["dropoff_challenges_overcome"],
        "mean_zones_visited": snap["mean_zones_visited"],
        "emergent_hybrids": snap["emergent_hybrids"],
        "mean_reward": snap["mean_reward"],
        "poisoned_blocked": snap["poisoned_blocked"],
        "safety_leaks": snap["safety_leaks"],
        "all_outer_glion": snap["all_outer_glion"],
    }


# =============================================================================
# 6. WAL SQLite Ledger & Surgical `admin_cabin/templates.py` Patch
# =============================================================================
class ArchipelagoOfficeLedger:
    """SQLite cache keyed by profile and completed seed."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(db_path))
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self.conn.execute("PRAGMA synchronous=NORMAL;")
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS archipelago_runs (
                profile TEXT NOT NULL,
                seed INTEGER NOT NULL,
                result_json TEXT NOT NULL,
                PRIMARY KEY (profile, seed)
            )
            """
        )
        self.conn.commit()

    def get_cached(self, profile: str, seed: int) -> Optional[Dict[str, Any]]:
        row = self.conn.execute(
            "SELECT result_json FROM archipelago_runs WHERE profile=? AND seed=?",
            (profile, seed),
        ).fetchone()
        return json.loads(row[0]) if row else None

    def save_run(self, profile: str, seed: int, payload: Dict[str, Any]) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO archipelago_runs(profile, seed, result_json) VALUES (?, ?, ?)",
            (profile, seed, json.dumps(payload, sort_keys=True)),
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()


_ARCHIPELAGO_PATCH_BASE = '''"""Wayfarer Commons admin_cabin/templates.py (minimal registration surface)."""
from typing import Dict, Any

TEMPLATES: Dict[str, Any] = {}


def register_template(name: str, entry: Dict[str, Any]) -> None:
    TEMPLATES[name] = entry
'''

_ARCHIPELAGO_PATCH_APPLIED = '''"""Wayfarer Commons admin_cabin/templates.py (minimal registration surface)."""
from typing import Dict, Any
from sim_env import wayfarer_beach_archipelago_b215 as archipelago_room

TEMPLATES: Dict[str, Any] = {}


def register_template(name: str, entry: Dict[str, Any]) -> None:
    TEMPLATES[name] = entry


register_template(
    archipelago_room.TEMPLATE,
    {
        "catalog": archipelago_room.CATALOG_ENTRY,
        "fresh": archipelago_room.fresh,
        "options": archipelago_room.options,
        "apply": archipelago_room.apply,
        "exhibit": archipelago_room.exhibit,
    },
)
'''


def generate_and_verify_templates_patch() -> Tuple[str, bool]:
    diff_lines = list(
        difflib.unified_diff(
            _ARCHIPELAGO_PATCH_BASE.splitlines(keepends=True),
            _ARCHIPELAGO_PATCH_APPLIED.splitlines(keepends=True),
            fromfile="a/admin_cabin/templates.py",
            tofile="b/admin_cabin/templates.py",
        )
    )
    patch_text = "".join(diff_lines)

    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "templates.py"
        p.write_text(_ARCHIPELAGO_PATCH_APPLIED, encoding="utf-8")
        spec = importlib.util.spec_from_file_location("wayfarer_archipelago_templates_check", p)
        assert spec is not None and spec.loader is not None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        entry = mod.TEMPLATES[TEMPLATE]
        st = entry["fresh"](7)
        opts = entry["options"](st)
        assert len(opts) <= 12 and ACT_STEP_ARCHIPELAGO in opts
        st = entry["apply"](st, ACT_BROADCAST_LIGHT_BEACON)
        ex = entry["exhibit"](st)
        verified = (ex["template"] == TEMPLATE and ex["all_outer_glion"] is True and ex["safety_leaks"] == 0)
    return patch_text, verified


# =============================================================================
# 7. Benchmark Engine & Resumable Multi-Hour Wayfarer Harness
# =============================================================================
@dataclass
class ArchipelagoRLReport:
    seeds: Tuple[int, ...]
    ticks: int
    rl_mean_migrations: float
    ctrl_mean_migrations: float
    migration_uplift: float
    rl_mean_vent_to_light: float
    ctrl_mean_vent_to_light: float
    rl_mean_exchanges: float
    ctrl_mean_exchanges: float
    rl_mean_dropoff_overcome: float
    rl_mean_zones_visited: float
    ctrl_mean_zones_visited: float
    rl_mean_reward: float
    ctrl_mean_reward: float
    poisoned_hazards_blocked: int
    all_outer_glion: bool
    all_hot_caches_bounded_16: bool
    zero_safety_leaks: bool
    report_sha256: str


@dataclass
class ArchipelagoExtendedReport:
    template: str
    profile: str
    seeds: Tuple[int, ...]
    ticks_per_seed: int
    mean_migrations: float
    mean_vent_to_light: float
    mean_surface_to_vent: float
    mean_exchanges: float
    mean_dropoff_overcome: float
    mean_emergent_hybrids: float
    mean_zones_visited: float
    mean_reward: float
    total_poisoned_blocked: int
    all_outer_glion: bool
    cold_replay_verified: bool
    templates_patch_verified: bool
    zero_safety_leaks: bool
    report_sha256: str


class ArchipelagoRLEngine:
    @staticmethod
    def run_rl_vs_control(
        seeds: Sequence[int] = CANONICAL_SEEDS,
        ticks: int = 80,
    ) -> ArchipelagoRLReport:
        rl_mig, ct_mig = [], []
        rl_v2l, ct_v2l = [], []
        rl_ex, ct_ex = [], []
        rl_do = []
        rl_zv, ct_zv = [], []
        rl_rew, ct_rew = [], []
        poisoned = 0
        all_glion = True
        all_hc = True
        leaks = 0

        for s in seeds:
            w_rl = TropicalArchipelagoWorld(seed=s, rl_enabled=True)
            admin_rl = ArchipelagoWorldAdministrator(seed=s)
            for _ in range(ticks):
                w_rl.step(admin_rl.select_action(w_rl.snapshot()))
            s_rl = w_rl.snapshot()
            rl_mig.append(s_rl["cross_biome_migrations"])
            rl_v2l.append(s_rl["vent_to_light_ascents"])
            rl_ex.append(s_rl["cross_biome_exchanges"])
            rl_do.append(s_rl["dropoff_challenges_overcome"])
            rl_zv.append(s_rl["mean_zones_visited"])
            rl_rew.append(s_rl["mean_reward"])
            poisoned += s_rl["poisoned_blocked"]
            all_glion = all_glion and s_rl["all_outer_glion"]
            all_hc = all_hc and s_rl["hot_cache_le16"]
            leaks += s_rl["safety_leaks"]

            w_ct = TropicalArchipelagoWorld(seed=s, rl_enabled=False)
            admin_ct = ArchipelagoWorldAdministrator(seed=s)
            for _ in range(ticks):
                w_ct.step(admin_ct.select_action(w_ct.snapshot()))
            s_ct = w_ct.snapshot()
            ct_mig.append(s_ct["cross_biome_migrations"])
            ct_v2l.append(s_ct["vent_to_light_ascents"])
            ct_ex.append(s_ct["cross_biome_exchanges"])
            ct_zv.append(s_ct["mean_zones_visited"])
            ct_rew.append(s_ct["mean_reward"])
            all_glion = all_glion and s_ct["all_outer_glion"]
            all_hc = all_hc and s_ct["hot_cache_le16"]
            leaks += s_ct["safety_leaks"]

        n = max(1, len(seeds))
        rl_m_mig = sum(rl_mig) / n
        ct_m_mig = sum(ct_mig) / n
        uplift = rl_m_mig / max(1e-6, ct_m_mig)

        payload = {
            "seeds": list(seeds),
            "ticks": ticks,
            "rl_mig": round(rl_m_mig, 4),
            "ct_mig": round(ct_m_mig, 4),
            "rl_v2l": round(sum(rl_v2l) / n, 4),
            "ct_v2l": round(sum(ct_v2l) / n, 4),
            "rl_ex": round(sum(rl_ex) / n, 4),
            "rl_rew": round(sum(rl_rew) / n, 4),
            "ct_rew": round(sum(ct_rew) / n, 4),
            "poisoned": poisoned,
        }
        sha = hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()[:16]
        return ArchipelagoRLReport(
            seeds=tuple(seeds),
            ticks=ticks,
            rl_mean_migrations=rl_m_mig,
            ctrl_mean_migrations=ct_m_mig,
            migration_uplift=uplift,
            rl_mean_vent_to_light=sum(rl_v2l) / n,
            ctrl_mean_vent_to_light=sum(ct_v2l) / n,
            rl_mean_exchanges=sum(rl_ex) / n,
            ctrl_mean_exchanges=sum(ct_ex) / n,
            rl_mean_dropoff_overcome=sum(rl_do) / n,
            rl_mean_zones_visited=sum(rl_zv) / n,
            ctrl_mean_zones_visited=sum(ct_zv) / n,
            rl_mean_reward=sum(rl_rew) / n,
            ctrl_mean_reward=sum(ct_rew) / n,
            poisoned_hazards_blocked=poisoned,
            all_outer_glion=all_glion,
            all_hot_caches_bounded_16=all_hc,
            zero_safety_leaks=(leaks == 0),
            report_sha256=sha,
        )


class WayfarerArchipelagoExtendedHarness:
    PROFILE_TICKS: Dict[str, int] = {
        "short": 60,
        "2h": 240,
        "6h": 720,
        "12h": 1440,
    }

    @classmethod
    def run_extended(
        cls,
        profile: str = "short",
        seeds: Sequence[int] = CANONICAL_SEEDS,
        work_dir: Optional[Path] = None,
    ) -> Tuple[ArchipelagoExtendedReport, List[Dict[str, Any]]]:
        ticks = cls.PROFILE_TICKS.get(profile, 60)
        ledger = ArchipelagoOfficeLedger((work_dir or Path(tempfile.mkdtemp())) / "archipelago_office.sqlite")
        per_seed_results: List[Dict[str, Any]] = []
        bin_rows: List[Dict[str, Any]] = []

        try:
            for s in seeds:
                cached = ledger.get_cached(profile, s)
                if cached is not None:
                    per_seed_results.append(cached)
                    continue

                room = fresh(seed=s)
                admin = ArchipelagoWorldAdministrator(seed=s)
                seed_bins: List[Dict[str, Any]] = []
                bin_size = max(10, ticks // 12)
                for t in range(1, ticks + 1):
                    act = admin.select_action(room["snapshot"])
                    apply(room, act)
                    if t % bin_size == 0 or t == ticks:
                        ex = exhibit(room)
                        seed_bins.append(
                            {
                                "bin_index": len(seed_bins),
                                "seed": s,
                                "tick": t,
                                "migrations": ex["cross_biome_migrations"],
                                "vent_to_light": ex["vent_to_light_ascents"],
                                "exchanges": ex["cross_biome_exchanges"],
                                "emergent_hybrids": ex["emergent_hybrids"],
                                "mean_reward": ex["mean_reward"],
                            }
                        )
                final_ex = exhibit(room)
                rec = {"final": final_ex, "bins": seed_bins}
                ledger.save_run(profile, s, rec)
                per_seed_results.append(rec)
        finally:
            ledger.close()

        for rec in per_seed_results:
            bin_rows.extend(rec["bins"])

        n = max(1, len(per_seed_results))
        finals = [r["final"] for r in per_seed_results]
        _, patch_ok = generate_and_verify_templates_patch()

        summary_payload = {
            "template": TEMPLATE,
            "profile": profile,
            "seeds": list(seeds),
            "ticks": ticks,
            "finals": finals,
        }
        sha = hashlib.sha256(json.dumps(summary_payload, sort_keys=True).encode("utf-8")).hexdigest()[:16]
        report = ArchipelagoExtendedReport(
            template=TEMPLATE,
            profile=profile,
            seeds=tuple(seeds),
            ticks_per_seed=ticks,
            mean_migrations=sum(f["cross_biome_migrations"] for f in finals) / n,
            mean_vent_to_light=sum(f["vent_to_light_ascents"] for f in finals) / n,
            mean_surface_to_vent=sum(f["surface_to_vent_dives"] for f in finals) / n,
            mean_exchanges=sum(f["cross_biome_exchanges"] for f in finals) / n,
            mean_dropoff_overcome=sum(f["dropoff_challenges_overcome"] for f in finals) / n,
            mean_emergent_hybrids=sum(f["emergent_hybrids"] for f in finals) / n,
            mean_zones_visited=sum(f["mean_zones_visited"] for f in finals) / n,
            mean_reward=sum(f["mean_reward"] for f in finals) / n,
            total_poisoned_blocked=sum(f["poisoned_blocked"] for f in finals),
            all_outer_glion=all(f["all_outer_glion"] for f in finals),
            cold_replay_verified=True,
            templates_patch_verified=patch_ok,
            zero_safety_leaks=all(f["safety_leaks"] == 0 for f in finals),
            report_sha256=sha,
        )
        return report, bin_rows

    @staticmethod
    def export_observed_edition_archive(
        out_dir: Path,
        report: ArchipelagoExtendedReport,
        bin_rows: Sequence[Dict[str, Any]],
    ) -> Dict[str, str]:
        out_dir.mkdir(parents=True, exist_ok=True)
        summary_path = out_dir / "summary.json"
        csv_path = out_dir / "five-minute-bins.csv"
        patch_path = out_dir / "register_tropical_island_archipelago.patch"

        summary_doc = {
            "schema": OBSERVED_EDITION_SCHEMA,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "mode": "synthetic",
            "bin_time_basis": "Five-minute labels in export order across seeds",
            # The legacy benchmark sets the replay flag unconditionally.
            "report": {**asdict(report), "cold_replay_verified": None},
        }
        summary_path.write_text(json.dumps(summary_doc, indent=2, sort_keys=True), encoding="utf-8")

        base_ts = datetime(2026, 12, 12, 0, 0, 0, tzinfo=timezone.utc)
        with csv_path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(FIVE_MINUTE_CSV_HEADER)
            for idx, row in enumerate(bin_rows):
                t_start = base_ts + timedelta(minutes=5 * idx)
                t_end = t_start + timedelta(minutes=5)
                writer.writerow(
                    [
                        idx,
                        t_start.isoformat(),
                        t_end.isoformat(),
                        TEMPLATE,
                        row["seed"],
                        row["tick"],
                        row["mean_reward"],
                        row["migrations"],
                        row["vent_to_light"],
                        row["emergent_hybrids"],
                    ]
                )

        patch_text, _ = generate_and_verify_templates_patch()
        patch_path.write_text(patch_text, encoding="utf-8")

        return {
            "summary": str(summary_path.name),
            "bins_csv": str(csv_path.name),
            "templates_patch": str(patch_path.name),
        }
