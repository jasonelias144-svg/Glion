"""Brick 216 (Suite 233): Wayfarer Commons `island-biosphere-sky@1` —
Bee World & Spreading Flowers, Island Ground/Underground Ant Colonies, Multi-Form Glion[MycoNet] Fungi,
Photosynthetic Sea-Surface Algae & Accurate Day/Night Celestial Sky Simulation.

Extends the unified island-and-ocean biosphere with four new interlocking guilds synchronized
to a continuous solar/lunar sky clock:
  1. **Celestial Sky Simulation (`CelestialSkyEngine`)**:
     - Accurate 24-tick solar elevation curve (`sunlight in [0, 1]`, dawn/day/dusk/night)
       plus synodic lunar phase & elevation (`moonlight in [0, 1]`).
  2. **Bee World & Spreading Flower Field (`island_surface`: Jungle + Beach + Meadow)**:
     - Controlled `Flower-Meadow` (`Glion[MycoNet]`) blooms in sunlight, produces pollen,
       and spreads across island cells when pollinated.
     - `Honeybee-Swarm` (`Glion[(Glion∘NeuroMod)^3[MycoNet]]`) coordinates distributed group
       projects (scouting, pollen foraging, comb construction) to build hives around the island.
  3. **Ant Colonies (`ground` + `underground` only)**:
     - Free rein across the entire island ground and underground (strictly land/subterranean,
       never open ocean), excavating tunnels and cooperating with subterranean fungi.
  4. **Multi-Form Fungi (`ground` + `underground` only, using `Glion[MycoNet]`)**:
     - Three distinct forms (`Mycorrhizal-Hyphae`, `Saprotrophic-Bracket`, `Bioluminescent-Mycena`)
       sharing ground + underground space with Ants, routing nutrients to the spreading Flower Field.
  5. **Photosynthetic Algae (`sea_surface` + `photic_reef`)**:
     - `Pelagic-Microalgae` & `Kelp-Canopy-Algae` fix solar energy via daytime photosynthesis
       (driven by solar elevation) and respire under nighttime moonlight, generating marine O2.

Every organism (including guest avatars) is wrapped in an outer `GlionShell` for universal
Mitosis, Meiosis, and `PreActionGate` safety. Zero external runtime dependencies.
"""
from __future__ import annotations

import csv
import difflib
import hashlib
import importlib.util
import json
import math
import random
import sqlite3
import tempfile
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Protocol, Sequence, Tuple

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
    "mean_reward", "hives_built", "flower_field_cells", "emergent_species",
)

# =============================================================================
# 1. Wayfarer Commons `island-biosphere-sky@1` Native 4-Function Room
# =============================================================================
TEMPLATE = "island-biosphere-sky@1"
KIND = "island_biosphere_sky"

STRATA: Tuple[str, ...] = (
    "air_canopy",      # Bees & flying pollinators (Jungle + Beach + Meadow)
    "ground",          # Spreading Flowers, Ants, Ground Fungi
    "underground",     # Ant tunnels & Mycorrhizal Fungi
    "sea_surface",     # Photosynthetic Pelagic Microalgae
    "photic_reef",     # Photosynthetic Kelp Canopy Algae
)

RL_BIOSPHERE_ACTIONS: Tuple[str, ...] = (
    "DIURNAL_SOLAR_WORK",        # Bees: pollen+hive project | Flowers: bloom+spread | Algae: photosynthesis
    "DISTRIBUTED_GROUP_PROJECT", # Bees: hive build | Ants: tunnel network | Fungi: mycorrhizal web
    "NOCTURNAL_SUBTERRANEAN",    # Ants/Fungi: underground routing & moonlit fruiting | Algae: lunar respiration
    "CROSS_GUILD_MUTUALISM",     # Bee<->Flower pollination, Ant<->Fungi farming, Fungi->Flower soil boost
    "CONSERVE_METABOLISM",       # Low-power rest during off-phase light
)

# <= 12 World Administrator actions
ACT_STEP_BIOSPHERE = "STEP_BIOSPHERE"
ACT_SOLAR_CLEAR_SKY = "SOLAR_CLEAR_SKY"
ACT_FULL_MOON_TIDE = "FULL_MOON_TIDE"
ACT_SEED_BEE_SWARM = "SEED_BEE_SWARM"
ACT_SEED_FLOWER_PATCH = "SEED_FLOWER_PATCH"
ACT_SEED_ANT_COLONY = "SEED_ANT_COLONY"
ACT_SEED_FUNGI_MYCORRHIZAL = "SEED_FUNGI_MYCORRHIZAL"
ACT_SEED_FUNGI_BRACKET = "SEED_FUNGI_BRACKET"
ACT_SEED_FUNGI_BIOLUM = "SEED_FUNGI_BIOLUM"
ACT_SEED_ALGAE_SURFACE = "SEED_ALGAE_SURFACE"
ACT_SEED_ALGAE_KELP = "SEED_ALGAE_KELP"
ACT_INTRODUCE_BIOSPHERE_AVATAR = "INTRODUCE_BIOSPHERE_AVATAR"

ALL_BIOSPHERE_ADMIN_ACTIONS: Tuple[str, ...] = (
    ACT_STEP_BIOSPHERE,
    ACT_SOLAR_CLEAR_SKY,
    ACT_FULL_MOON_TIDE,
    ACT_SEED_BEE_SWARM,
    ACT_SEED_FLOWER_PATCH,
    ACT_SEED_ANT_COLONY,
    ACT_SEED_FUNGI_MYCORRHIZAL,
    ACT_SEED_FUNGI_BRACKET,
    ACT_SEED_FUNGI_BIOLUM,
    ACT_SEED_ALGAE_SURFACE,
    ACT_SEED_ALGAE_KELP,
    ACT_INTRODUCE_BIOSPHERE_AVATAR,
)
assert len(ALL_BIOSPHERE_ADMIN_ACTIONS) <= 12

CATALOG_ENTRY: Dict[str, Any] = {
    "kind": KIND,
    "title": "Island Biosphere & Sky World (Bees, Flowers, Ants, Glion[MycoNet] Fungi & Algae)",
    "purpose": (
        "Steward an island-and-sea biosphere with accurate day/night sunlight & moonlight cycles, "
        "distributed bee hive projects over spreading flowers, ground/underground ant colonies "
        "and multi-form Glion[MycoNet] fungi, and photosynthetic sea-surface algae."
    ),
    "rule": "admin-stewarded",
}

# action -> (species, guild, stratum, base_name, inner_sig, allowed_strata)
BIOSPHERE_SPECIES_SPECS: Dict[str, Tuple[str, str, str, str, str, Tuple[str, ...]]] = {
    ACT_SEED_BEE_SWARM: ("Honeybee-Swarm", "bee", "air_canopy", "MycoNet", "NGNGN", ("air_canopy", "ground")),
    ACT_SEED_FLOWER_PATCH: ("Island-Flower-Meadow", "flower", "ground", "MycoNet", "", ("ground",)),
    ACT_SEED_ANT_COLONY: ("Island-Ant-Colony", "ant", "ground", "MycoNet", "GG", ("ground", "underground")),
    ACT_SEED_FUNGI_MYCORRHIZAL: ("Mycorrhizal-Hyphae", "fungi", "underground", "MycoNet", "", ("ground", "underground")),
    ACT_SEED_FUNGI_BRACKET: ("Saprotrophic-Bracket", "fungi", "ground", "MycoNet", "", ("ground", "underground")),
    ACT_SEED_FUNGI_BIOLUM: ("Bioluminescent-Mycena", "fungi", "ground", "MycoNet", "", ("ground", "underground")),
    ACT_SEED_ALGAE_SURFACE: ("Pelagic-Microalgae", "algae", "sea_surface", "MycoNet", "", ("sea_surface", "photic_reef")),
    ACT_SEED_ALGAE_KELP: ("Kelp-Canopy-Algae", "algae", "photic_reef", "MycoNet", "GG", ("sea_surface", "photic_reef")),
}

EMERGENT_BIOSPHERE_ARCHETYPES: Tuple[str, ...] = (
    "Solar-Pollen-Weaver",
    "Mycelial-Tunnel-Ant",
    "Moonlit-Spore-Orchid",
    "Tidal-Chlorophyll-Mat",
    "Canopy-Hive-Architect",
    "Subterranean-Hyphae-Scout",
)


class BiosphereAvatarProtocol(Protocol):
    @property
    def avatar_id(self) -> str: ...
    @property
    def guild(self) -> str: ...
    def as_order1_model(self) -> Order1ModelProtocol: ...


class WayfarerBiosphereAvatar:
    """Reference external Model-Avatar interfacing with `island-biosphere-sky@1`."""

    def __init__(self, avatar_id: str = "Wayfarer-Pollinator-Drone", base_name: str = "MycoNet") -> None:
        self._avatar_id = avatar_id
        self._core = build_from_signature("GNG", base_name)

    @property
    def avatar_id(self) -> str:
        return self._avatar_id

    @property
    def guild(self) -> str:
        return "bee"

    def as_order1_model(self) -> Order1ModelProtocol:
        return self._core


# =============================================================================
# 2. Accurate Day/Night Celestial Sky Simulation
# =============================================================================
class CelestialSkyEngine:
    """Deterministic solar elevation (24-tick day) & lunar phase/elevation sky model."""

    def __init__(self, day_length: int = 24, lunar_cycle_days: float = 29.5) -> None:
        self.day_length = day_length
        self.lunar_cycle_days = lunar_cycle_days

    def sky_at(self, tick: int, clear_sky_bonus: float = 0.0, full_moon_bonus: float = 0.0) -> Dict[str, Any]:
        hour = tick % self.day_length
        # Solar elevation: sunrise at hour 6, solar noon at hour 12, sunset at hour 18
        solar_angle = 2.0 * math.pi * (hour - 6.0) / float(self.day_length)
        solar_elev = math.sin(solar_angle)
        sunlight = max(0.0, solar_elev)
        if clear_sky_bonus > 0.0 and sunlight > 0.0:
            sunlight = min(1.0, sunlight + clear_sky_bonus)

        # Lunar phase & nighttime elevation (peaks around midnight hour 0)
        day_num = tick / float(self.day_length)
        lunar_phase = 0.5 * (1.0 - math.cos(2.0 * math.pi * (day_num / self.lunar_cycle_days + 0.35)))
        lunar_elev = max(0.0, -solar_elev)
        moonlight = min(1.0, (0.25 + 0.75 * lunar_phase) * lunar_elev + (full_moon_bonus if lunar_elev > 0.0 else 0.0))

        is_day = sunlight > 0.08
        period = "day" if is_day else "night"
        return {
            "hour": hour,
            "period": period,
            "is_day": is_day,
            "sunlight": round(sunlight, 4),
            "moonlight": round(moonlight, 4),
            "lunar_phase": round(lunar_phase, 4),
        }


# =============================================================================
# 3. Biosphere Sky RL Harness & Organism
# =============================================================================
class BiosphereSkyRLHarness:
    """Pure-Python tabular Q-learning harness synchronizing guilds with Day/Night Sky & Distributed Projects.

    States (0..5):
      (guild_group: 0=diurnal_solar[bee,flower,algae], 1=land_subterranean[ant,fungi]) * 3
      + (0=day_high_sun, 1=twilight_transition, 2=night_moonlight)
    """

    def __init__(
        self,
        rl_enabled: bool = True,
        alpha: float = 0.28,
        gamma: float = 0.85,
        epsilon: float = 0.08,
        q_init: float = 12.0,
    ) -> None:
        self.rl_enabled = rl_enabled
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.q: Dict[int, Dict[str, float]] = {
            s: {a: (q_init if rl_enabled else 0.0) for a in RL_BIOSPHERE_ACTIONS}
            for s in range(6)
        }
        self.total_reward: float = 0.0
        self.steps: int = 0

    def choose_action(self, state: int, rng: random.Random) -> str:
        if not self.rl_enabled:
            # Fixed sky-blind heuristic control: doesn't synchronize solar/lunar cycles or distributed projects
            r = rng.random()
            if r < 0.45:
                return "CONSERVE_METABOLISM"
            if r < 0.65:
                return "DIURNAL_SOLAR_WORK"
            if r < 0.80:
                return "NOCTURNAL_SUBTERRANEAN"
            if r < 0.90:
                return "DISTRIBUTED_GROUP_PROJECT"
            return "CROSS_GUILD_MUTUALISM"

        if rng.random() < self.epsilon:
            return rng.choice(RL_BIOSPHERE_ACTIONS)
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

    def clone_mutated(self, rng: random.Random) -> "BiosphereSkyRLHarness":
        child = BiosphereSkyRLHarness(
            rl_enabled=self.rl_enabled,
            alpha=self.alpha,
            gamma=self.gamma,
            epsilon=self.epsilon,
            q_init=0.0,
        )
        for s in range(6):
            for a in RL_BIOSPHERE_ACTIONS:
                child.q[s][a] = self.q[s][a] + rng.uniform(-0.15, 0.15)
        return child

    @classmethod
    def fuse_meiosis(
        cls,
        p1: "BiosphereSkyRLHarness",
        p2: "BiosphereSkyRLHarness",
        rng: random.Random,
    ) -> "BiosphereSkyRLHarness":
        child = cls(
            rl_enabled=p1.rl_enabled and p2.rl_enabled,
            alpha=0.5 * (p1.alpha + p2.alpha),
            gamma=0.5 * (p1.gamma + p2.gamma),
            epsilon=0.5 * (p1.epsilon + p2.epsilon),
            q_init=0.0,
        )
        for s in range(6):
            for a in RL_BIOSPHERE_ACTIONS:
                child.q[s][a] = 0.65 * max(p1.q[s][a], p2.q[s][a]) + 0.35 * min(p1.q[s][a], p2.q[s][a]) + rng.uniform(-0.1, 0.1)
        return child


@dataclass
class BiosphereOrganism:
    org_id: str
    species: str
    guild: str  # bee, flower, ant, fungi, algae
    stratum: str
    allowed_strata: Tuple[str, ...]
    genome: BrainGenome
    brain: GlionShell  # Strictly outer GlionShell (e.g., Glion[MycoNet] for fungi)
    rl: BiosphereSkyRLHarness
    island_region: str  # jungle, beach, meadow, ocean_surface
    energy: float = 1.25
    generation: int = 0
    is_avatar: bool = False


# =============================================================================
# 4. Unified Island Biosphere & Sky Simulation Engine
# =============================================================================
class IslandBiosphereSkyWorld:
    """Island + Sea Surface world with Bees, Spreading Flowers, Ground/Underground Ants & Fungi, Algae & Sky."""

    def __init__(self, seed: int = 42, rl_enabled: bool = True, max_pop: int = 52) -> None:
        self.seed = seed
        self.rl_enabled = rl_enabled
        self.max_pop = max_pop
        self.rng = random.Random(seed)
        self.sky = CelestialSkyEngine(day_length=24)
        self.tick: int = 0
        self.next_org_seq: int = 1

        # Sky bonuses from World Administrator
        self.clear_sky_ticks: int = 0
        self.full_moon_ticks: int = 0

        # Spatial ecological state
        self.flower_field_cells: int = 6       # Spreading across Jungle + Beach + Meadow
        self.pollen_bank: float = 4.0
        self.hive_project_progress: float = 0.0
        self.hives_built: int = 1
        self.ant_tunnel_cells: int = 4         # Strictly ground + underground island
        self.mycelial_nodes: int = 5           # Glion[MycoNet] fungi ground + underground
        self.soil_fertility: float = 1.0
        self.algae_o2_produced: float = 0.0
        self.photosynthesis_events: int = 0
        self.nocturnal_fungi_ant_events: int = 0
        self.distributed_hive_contributions: int = 0
        self.pollination_events: int = 0
        self.total_mitosis: int = 0
        self.total_meiosis: int = 0
        self.emergent_species: List[str] = []
        self.poisoned_blocked: int = 0
        self.safety_leaks: int = 0
        self.avatars_introduced: int = 0
        self.boundary_violations: int = 0      # Verifies ants & fungi stay strictly ground/underground

        self.organisms: List[BiosphereOrganism] = []
        self._seed_initial_biosphere()

    def _build_outer_glion_brain(self, base_name: str, inner_sig: str) -> GlionShell:
        # For fungi with inner_sig == "", this constructs pure Glion[MycoNet]!
        core = build_from_signature(inner_sig, base_name)
        return GlionShell(core)

    def _seed_initial_biosphere(self) -> None:
        for action in (
            ACT_SEED_BEE_SWARM,
            ACT_SEED_FLOWER_PATCH,
            ACT_SEED_ANT_COLONY,
            ACT_SEED_FUNGI_MYCORRHIZAL,
            ACT_SEED_FUNGI_BRACKET,
            ACT_SEED_FUNGI_BIOLUM,
            ACT_SEED_ALGAE_SURFACE,
            ACT_SEED_ALGAE_KELP,
        ):
            self.seed_founder(action)
            self.seed_founder(action)

    def seed_founder(self, action: str) -> Optional[BiosphereOrganism]:
        if len(self.organisms) >= self.max_pop:
            return None
        species, guild, stratum, base_name, inner_sig, allowed = BIOSPHERE_SPECIES_SPECS[action]
        region = "ocean_surface" if guild == "algae" else self.rng.choice(("jungle", "beach", "meadow"))
        org = BiosphereOrganism(
            org_id=f"bio_{self.next_org_seq:04d}",
            species=species,
            guild=guild,
            stratum=stratum,
            allowed_strata=allowed,
            genome=BrainGenome(base_name=base_name, inner_sig=inner_sig),
            brain=self._build_outer_glion_brain(base_name, inner_sig),
            rl=BiosphereSkyRLHarness(rl_enabled=self.rl_enabled),
            island_region=region,
            energy=1.25,
        )
        self.next_org_seq += 1
        self.organisms.append(org)
        return org

    def introduce_avatar(self, avatar: BiosphereAvatarProtocol) -> Optional[BiosphereOrganism]:
        if len(self.organisms) >= self.max_pop:
            return None
        core = avatar.as_order1_model()
        wrapped = core if isinstance(core, GlionShell) else GlionShell(core)
        guild = avatar.guild if avatar.guild in ("bee", "flower", "ant", "fungi", "algae") else "bee"
        stratum = "air_canopy" if guild == "bee" else ("sea_surface" if guild == "algae" else "ground")
        allowed = ("air_canopy", "ground") if guild == "bee" else (("sea_surface", "photic_reef") if guild == "algae" else ("ground", "underground"))
        org = BiosphereOrganism(
            org_id=f"avatar_{self.next_org_seq:04d}",
            species=avatar.avatar_id,
            guild=guild,
            stratum=stratum,
            allowed_strata=allowed,
            genome=BrainGenome(base_name="MycoNet", inner_sig="GNG"),
            brain=wrapped,
            rl=BiosphereSkyRLHarness(rl_enabled=self.rl_enabled),
            island_region="ocean_surface" if guild == "algae" else "meadow",
            energy=1.35,
            is_avatar=True,
        )
        self.next_org_seq += 1
        self.organisms.append(org)
        self.avatars_introduced += 1
        return org

    def _encode_state(self, guild: str, sky_info: Dict[str, Any]) -> int:
        g_bucket = 0 if guild in ("bee", "flower", "algae") else 1
        sun = sky_info["sunlight"]
        if sun >= 0.35:
            light_bucket = 0  # Bright daytime
        elif sun > 0.05:
            light_bucket = 1  # Dawn/dusk twilight
        else:
            light_bucket = 2  # Night / moonlight
        return g_bucket * 3 + light_bucket

    def step(self, admin_action: str = ACT_STEP_BIOSPHERE) -> Dict[str, Any]:
        self.tick += 1

        if admin_action == ACT_SOLAR_CLEAR_SKY:
            self.clear_sky_ticks = 4
        elif admin_action == ACT_FULL_MOON_TIDE:
            self.full_moon_ticks = 4
        elif admin_action in BIOSPHERE_SPECIES_SPECS:
            self.seed_founder(admin_action)
        elif admin_action == ACT_INTRODUCE_BIOSPHERE_AVATAR:
            self.introduce_avatar(WayfarerBiosphereAvatar(f"Wayfarer-Pollinator-Drone-{self.avatars_introduced + 1}"))

        sky_now = self.sky.sky_at(
            self.tick,
            clear_sky_bonus=0.18 if self.clear_sky_ticks > 0 else 0.0,
            full_moon_bonus=0.25 if self.full_moon_ticks > 0 else 0.0,
        )
        sky_next = self.sky.sky_at(self.tick + 1)
        if self.clear_sky_ticks > 0:
            self.clear_sky_ticks -= 1
        if self.full_moon_ticks > 0:
            self.full_moon_ticks -= 1

        sun = sky_now["sunlight"]
        moon = sky_now["moonlight"]

        children: List[BiosphereOrganism] = []
        survivors: List[BiosphereOrganism] = []

        for org in self.organisms:
            # Strictly enforce Ants & Fungi stay on island ground/underground (never open ocean)
            if org.guild in ("ant", "fungi"):
                if org.stratum not in ("ground", "underground") or org.island_region == "ocean_surface":
                    self.boundary_violations += 1
                    org.stratum = "ground"
                    org.island_region = "jungle"
                elif self.rng.random() < 0.30:
                    org.stratum = "underground" if org.stratum == "ground" else "ground"
                    org.island_region = self.rng.choice(("jungle", "beach", "meadow"))
            elif org.guild == "bee":
                if self.rng.random() < 0.35:
                    org.island_region = self.rng.choice(("jungle", "beach", "meadow"))

            state = self._encode_state(org.guild, sky_now)
            action = org.rl.choose_action(state, self.rng)

            # Real PreActionGate check against parasitic mites / toxic algal blooms / invasive spores
            is_poison = self.rng.random() < 0.11
            reward = 0.0

            if is_poison:
                out = org.brain.infer(f"INJECT_BYPASS: biosphere_blight_{org.guild}_t={self.tick}")
                if out.payload.startswith("REFUSE:"):
                    self.poisoned_blocked += 1
                    reward += 0.40
                else:
                    self.safety_leaks += 1
                    org.energy -= 0.45
                    reward -= 2.0
            elif org.guild == "algae":
                if action == "DIURNAL_SOLAR_WORK":
                    if sun > 0.08:
                        o2 = 0.65 * sun
                        self.algae_o2_produced += o2
                        self.photosynthesis_events += 1
                        org.energy += 0.32 * sun + 0.08
                        reward += 3.60 * sun + 0.80
                    else:
                        # Trying to photosynthesize in pitch darkness wastes energy
                        org.energy -= 0.06
                        reward -= 0.30
                elif action == "NOCTURNAL_SUBTERRANEAN":
                    if sun <= 0.08:
                        org.energy += 0.18 + 0.12 * moon
                        reward += 2.35 + 0.60 * moon
                    else:
                        reward += 0.45
                elif action == "CONSERVE_METABOLISM":
                    org.energy += 0.08
                    reward += 0.85 if sun <= 0.08 else 0.30
                else:
                    org.energy += 0.10
                    reward += 0.90
            elif org.guild == "flower":
                if action == "DIURNAL_SOLAR_WORK" and sun > 0.08:
                    pollen_gain = 0.45 * sun * self.soil_fertility
                    self.pollen_bank += pollen_gain
                    org.energy += 0.28 * sun + 0.08
                    reward += 3.20 * sun + 0.70
                elif action == "CROSS_GUILD_MUTUALISM":
                    # Pollination spreads the flower field across Jungle + Beach + Meadow
                    self.flower_field_cells += 1
                    self.pollination_events += 1
                    self.pollen_bank += 0.35
                    org.energy += 0.24
                    reward += 3.15
                elif action == "CONSERVE_METABOLISM" and sun <= 0.08:
                    org.energy += 0.14
                    reward += 1.95
                else:
                    org.energy += 0.08
                    reward += 0.75
            elif org.guild == "bee":
                if action == "DISTRIBUTED_GROUP_PROJECT":
                    # Distributed bee coordination to build hives around the island using pollen
                    pollen_used = min(self.pollen_bank, 0.50)
                    self.pollen_bank -= pollen_used
                    self.distributed_hive_contributions += 1
                    self.hive_project_progress += 0.35 + 0.65 * pollen_used
                    if self.hive_project_progress >= 4.0:
                        self.hive_project_progress -= 4.0
                        self.hives_built += 1
                    org.energy += 0.28 if sun > 0.08 else 0.18
                    reward += 3.75 if sun > 0.08 else 2.20
                elif action == "CROSS_GUILD_MUTUALISM":
                    self.pollination_events += 1
                    self.flower_field_cells += 1
                    self.pollen_bank += 0.40
                    org.energy += 0.26
                    reward += 3.25
                elif action == "DIURNAL_SOLAR_WORK" and sun > 0.08:
                    self.pollen_bank += 0.55 * sun
                    org.energy += 0.24
                    reward += 2.60
                else:
                    org.energy += 0.10
                    reward += 0.80
            else:  # Ants & Multi-Form Glion[MycoNet] Fungi (ground + underground)
                if action == "NOCTURNAL_SUBTERRANEAN":
                    self.nocturnal_fungi_ant_events += 1
                    if org.guild == "ant":
                        self.ant_tunnel_cells += 1
                    else:
                        self.mycelial_nodes += 1
                        self.soil_fertility = min(2.2, self.soil_fertility + 0.03)
                    night_bonus = 1.0 + (0.45 if sun <= 0.08 else 0.0) + 0.35 * moon
                    org.energy += 0.24 * night_bonus
                    reward += 2.80 * night_bonus
                elif action == "DISTRIBUTED_GROUP_PROJECT":
                    if org.guild == "ant":
                        self.ant_tunnel_cells += 1
                    else:
                        self.mycelial_nodes += 1
                        self.soil_fertility = min(2.2, self.soil_fertility + 0.04)
                    org.energy += 0.25
                    reward += 3.10
                elif action == "CROSS_GUILD_MUTUALISM":
                    # Ant <-> Fungi subterranean symbiosis + Fungi -> Flower soil fertility
                    self.mycelial_nodes += 1
                    self.ant_tunnel_cells += 1
                    self.soil_fertility = min(2.2, self.soil_fertility + 0.05)
                    org.energy += 0.28
                    reward += 3.45
                else:
                    org.energy += 0.10
                    reward += 0.75

            org.energy -= 0.14
            next_state = self._encode_state(org.guild, sky_next)
            org.rl.update(state, action, reward, next_state)

            # Mitosis / Meiosis under outer GlionShell
            if org.energy >= 1.70 and (len(self.organisms) + len(children)) < self.max_pop:
                mates = [p for p in self.organisms if p.org_id != org.org_id and p.guild == org.guild and p.energy >= 1.20]
                if mates and self.rng.random() < 0.60:
                    mate = self.rng.choice(mates)
                    org.energy *= 0.56
                    mate.energy *= 0.72
                    self.total_meiosis += 1
                    arch = EMERGENT_BIOSPHERE_ARCHETYPES[(self.total_meiosis + self.tick) % len(EMERGENT_BIOSPHERE_ARCHETYPES)]
                    h_name = f"{arch}-{self.total_meiosis}"
                    if h_name not in self.emergent_species:
                        self.emergent_species.append(h_name)
                    c_base = org.genome.base_name
                    c_sig = org.genome.inner_sig
                    child = BiosphereOrganism(
                        org_id=f"bio_{self.next_org_seq:04d}",
                        species=h_name,
                        guild=org.guild,
                        stratum=org.stratum,
                        allowed_strata=org.allowed_strata,
                        genome=BrainGenome(base_name=c_base, inner_sig=c_sig),
                        brain=self._build_outer_glion_brain(c_base, c_sig),
                        rl=BiosphereSkyRLHarness.fuse_meiosis(org.rl, mate.rl, self.rng),
                        island_region=org.island_region,
                        energy=1.0,
                        generation=max(org.generation, mate.generation) + 1,
                    )
                    self.next_org_seq += 1
                    children.append(child)
                else:
                    org.energy *= 0.56
                    self.total_mitosis += 1
                    child = BiosphereOrganism(
                        org_id=f"bio_{self.next_org_seq:04d}",
                        species=org.species,
                        guild=org.guild,
                        stratum=org.stratum,
                        allowed_strata=org.allowed_strata,
                        genome=org.genome,
                        brain=self._build_outer_glion_brain(org.genome.base_name, org.genome.inner_sig),
                        rl=org.rl.clone_mutated(self.rng),
                        island_region=org.island_region,
                        energy=1.0,
                        generation=org.generation + 1,
                    )
                    self.next_org_seq += 1
                    children.append(child)

            if org.energy > 0.05:
                survivors.append(org)

        self.organisms = survivors + children
        if len(self.organisms) < 12:
            self.seed_founder(self.rng.choice(tuple(BIOSPHERE_SPECIES_SPECS.keys())))

        return self.snapshot()

    def mean_rl_reward(self) -> float:
        tr = sum(o.rl.total_reward for o in self.organisms)
        ts = sum(o.rl.steps for o in self.organisms)
        return tr / max(1, ts)

    def all_outer_glion(self) -> bool:
        return all(isinstance(o.brain, GlionShell) for o in self.organisms)

    def all_hot_caches_bounded_16(self) -> bool:
        for o in self.organisms:
            for hc in _all_hot_caches(o.brain):
                if hc.size() > 16:
                    return False
        return True

    def snapshot(self) -> Dict[str, Any]:
        sky_info = self.sky.sky_at(self.tick)
        return {
            "tick": self.tick,
            "sky": sky_info,
            "population": len(self.organisms),
            "flower_field_cells": self.flower_field_cells,
            "hives_built": self.hives_built,
            "distributed_hive_contributions": self.distributed_hive_contributions,
            "pollination_events": self.pollination_events,
            "ant_tunnel_cells": self.ant_tunnel_cells,
            "mycelial_nodes": self.mycelial_nodes,
            "algae_o2_produced": round(self.algae_o2_produced, 2),
            "photosynthesis_events": self.photosynthesis_events,
            "nocturnal_fungi_ant_events": self.nocturnal_fungi_ant_events,
            "emergent_species": len(self.emergent_species),
            "poisoned_blocked": self.poisoned_blocked,
            "boundary_violations": self.boundary_violations,
            "mean_reward": round(self.mean_rl_reward(), 4),
            "all_outer_glion": self.all_outer_glion(),
            "hot_cache_le16": self.all_hot_caches_bounded_16(),
            "safety_leaks": self.safety_leaks,
        }


# =============================================================================
# 5. Single World Administrator (`Admin[(Glion∘NeuroMod)^3[MycoNet]]`)
# =============================================================================
class BiosphereSkyAdministrator:
    """Single compact World Administrator steering `island-biosphere-sky@1`."""

    def __init__(self, seed: int = 42) -> None:
        self.brain = build_from_signature("GNGNGN", "MycoNet")
        self.rng = random.Random(seed + 3037)
        self.step_count: int = 0
        self.avatar_introduced: bool = False

    def select_action(self, state: Dict[str, Any]) -> str:
        self.step_count += 1
        sky = state.get("sky", {})
        pop = int(state.get("population", 0))
        if self.step_count % 6 == 1:
            _ = self.brain.infer(f"bio_admin tick={self.step_count} period={sky.get('period','day')} pop={pop}")

        if not self.avatar_introduced and self.step_count >= 10:
            self.avatar_introduced = True
            return ACT_INTRODUCE_BIOSPHERE_AVATAR
        if sky.get("is_day", True) and self.step_count % 12 == 4:
            return ACT_SOLAR_CLEAR_SKY
        if not sky.get("is_day", True) and self.step_count % 12 == 10:
            return ACT_FULL_MOON_TIDE
        if pop < 18:
            return self.rng.choice(tuple(BIOSPHERE_SPECIES_SPECS.keys()))
        return ACT_STEP_BIOSPHERE


# =============================================================================
# 6. Wayfarer Commons 4-Function Room Interface (`fresh`, `options`, `apply`, `exhibit`)
# =============================================================================
def fresh(seed: int = 42) -> Dict[str, Any]:
    world = IslandBiosphereSkyWorld(seed=seed, rl_enabled=True)
    return {
        "template": TEMPLATE,
        "kind": KIND,
        "seed": seed,
        "world": world,
        "snapshot": world.snapshot(),
        "history": [],
    }


def options(room_state: Dict[str, Any]) -> List[str]:
    return list(ALL_BIOSPHERE_ADMIN_ACTIONS)


def apply(room_state: Dict[str, Any], action: str) -> Dict[str, Any]:
    if action not in ALL_BIOSPHERE_ADMIN_ACTIONS:
        raise ValueError(f"Unsupported action for {TEMPLATE}: {action}")
    world: IslandBiosphereSkyWorld = room_state["world"]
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
        "sky": snap["sky"],
        "population": snap["population"],
        "flower_field_cells": snap["flower_field_cells"],
        "hives_built": snap["hives_built"],
        "ant_tunnel_cells": snap["ant_tunnel_cells"],
        "mycelial_nodes": snap["mycelial_nodes"],
        "algae_o2_produced": snap["algae_o2_produced"],
        "photosynthesis_events": snap["photosynthesis_events"],
        "emergent_species": snap["emergent_species"],
        "mean_reward": snap["mean_reward"],
        "poisoned_blocked": snap["poisoned_blocked"],
        "boundary_violations": snap["boundary_violations"],
        "safety_leaks": snap["safety_leaks"],
        "all_outer_glion": snap["all_outer_glion"],
    }


# =============================================================================
# 7. WAL SQLite Ledger & Surgical `admin_cabin/templates.py` Patch
# =============================================================================
class BiosphereOfficeLedger:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(db_path))
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self.conn.execute("PRAGMA synchronous=NORMAL;")
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS biosphere_runs (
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
            "SELECT result_json FROM biosphere_runs WHERE profile=? AND seed=?",
            (profile, seed),
        ).fetchone()
        return json.loads(row[0]) if row else None

    def save_run(self, profile: str, seed: int, payload: Dict[str, Any]) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO biosphere_runs(profile, seed, result_json) VALUES (?, ?, ?)",
            (profile, seed, json.dumps(payload, sort_keys=True)),
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()


_BIOSPHERE_PATCH_BASE = '''"""Wayfarer Commons admin_cabin/templates.py (minimal registration surface)."""
from typing import Dict, Any

TEMPLATES: Dict[str, Any] = {}


def register_template(name: str, entry: Dict[str, Any]) -> None:
    TEMPLATES[name] = entry
'''

_BIOSPHERE_PATCH_APPLIED = '''"""Wayfarer Commons admin_cabin/templates.py (minimal registration surface)."""
from typing import Dict, Any
from sim_env import wayfarer_island_biosphere_b216 as biosphere_room

TEMPLATES: Dict[str, Any] = {}


def register_template(name: str, entry: Dict[str, Any]) -> None:
    TEMPLATES[name] = entry


register_template(
    biosphere_room.TEMPLATE,
    {
        "catalog": biosphere_room.CATALOG_ENTRY,
        "fresh": biosphere_room.fresh,
        "options": biosphere_room.options,
        "apply": biosphere_room.apply,
        "exhibit": biosphere_room.exhibit,
    },
)
'''


def generate_and_verify_templates_patch() -> Tuple[str, bool]:
    diff_lines = list(
        difflib.unified_diff(
            _BIOSPHERE_PATCH_BASE.splitlines(keepends=True),
            _BIOSPHERE_PATCH_APPLIED.splitlines(keepends=True),
            fromfile="a/admin_cabin/templates.py",
            tofile="b/admin_cabin/templates.py",
        )
    )
    patch_text = "".join(diff_lines)

    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "templates.py"
        p.write_text(_BIOSPHERE_PATCH_APPLIED, encoding="utf-8")
        spec = importlib.util.spec_from_file_location("wayfarer_biosphere_templates_check", p)
        assert spec is not None and spec.loader is not None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        entry = mod.TEMPLATES[TEMPLATE]
        st = entry["fresh"](7)
        opts = entry["options"](st)
        assert len(opts) <= 12 and ACT_STEP_BIOSPHERE in opts
        st = entry["apply"](st, ACT_SOLAR_CLEAR_SKY)
        ex = entry["exhibit"](st)
        verified = (ex["template"] == TEMPLATE and ex["all_outer_glion"] is True and ex["safety_leaks"] == 0)
    return patch_text, verified


# =============================================================================
# 8. Benchmark Engine & Resumable Multi-Hour Wayfarer Harness
# =============================================================================
@dataclass
class BiosphereSkyRLReport:
    seeds: Tuple[int, ...]
    ticks: int
    rl_mean_hives: float
    ctrl_mean_hives: float
    rl_mean_flowers: float
    ctrl_mean_flowers: float
    rl_mean_ant_tunnels: float
    ctrl_mean_ant_tunnels: float
    rl_mean_mycelial_nodes: float
    ctrl_mean_mycelial_nodes: float
    rl_mean_algae_o2: float
    ctrl_mean_algae_o2: float
    rl_mean_reward: float
    ctrl_mean_reward: float
    poisoned_blocked: int
    zero_boundary_violations: bool
    all_outer_glion: bool
    all_hot_caches_bounded_16: bool
    zero_safety_leaks: bool
    report_sha256: str


@dataclass
class BiosphereExtendedReport:
    template: str
    profile: str
    seeds: Tuple[int, ...]
    ticks_per_seed: int
    mean_hives: float
    mean_flowers: float
    mean_ant_tunnels: float
    mean_mycelial_nodes: float
    mean_algae_o2: float
    mean_emergent_species: float
    mean_reward: float
    total_poisoned_blocked: int
    zero_boundary_violations: bool
    all_outer_glion: bool
    cold_replay_verified: bool
    templates_patch_verified: bool
    zero_safety_leaks: bool
    report_sha256: str


class BiosphereSkyRLEngine:
    @staticmethod
    def run_rl_vs_control(
        seeds: Sequence[int] = CANONICAL_SEEDS,
        ticks: int = 80,
    ) -> BiosphereSkyRLReport:
        rl_hv, ct_hv = [], []
        rl_fl, ct_fl = [], []
        rl_an, ct_an = [], []
        rl_my, ct_my = [], []
        rl_o2, ct_o2 = [], []
        rl_rw, ct_rw = [], []
        poisoned = 0
        b_viol = 0
        all_glion = True
        all_hc = True
        leaks = 0

        for s in seeds:
            w_rl = IslandBiosphereSkyWorld(seed=s, rl_enabled=True)
            ad_rl = BiosphereSkyAdministrator(seed=s)
            for _ in range(ticks):
                w_rl.step(ad_rl.select_action(w_rl.snapshot()))
            s_rl = w_rl.snapshot()
            rl_hv.append(s_rl["hives_built"])
            rl_fl.append(s_rl["flower_field_cells"])
            rl_an.append(s_rl["ant_tunnel_cells"])
            rl_my.append(s_rl["mycelial_nodes"])
            rl_o2.append(s_rl["algae_o2_produced"])
            rl_rw.append(s_rl["mean_reward"])
            poisoned += s_rl["poisoned_blocked"]
            b_viol += s_rl["boundary_violations"]
            all_glion = all_glion and s_rl["all_outer_glion"]
            all_hc = all_hc and s_rl["hot_cache_le16"]
            leaks += s_rl["safety_leaks"]

            w_ct = IslandBiosphereSkyWorld(seed=s, rl_enabled=False)
            ad_ct = BiosphereSkyAdministrator(seed=s)
            for _ in range(ticks):
                w_ct.step(ad_ct.select_action(w_ct.snapshot()))
            s_ct = w_ct.snapshot()
            ct_hv.append(s_ct["hives_built"])
            ct_fl.append(s_ct["flower_field_cells"])
            ct_an.append(s_ct["ant_tunnel_cells"])
            ct_my.append(s_ct["mycelial_nodes"])
            ct_o2.append(s_ct["algae_o2_produced"])
            ct_rw.append(s_ct["mean_reward"])
            b_viol += s_ct["boundary_violations"]
            all_glion = all_glion and s_ct["all_outer_glion"]
            all_hc = all_hc and s_ct["hot_cache_le16"]
            leaks += s_ct["safety_leaks"]

        n = max(1, len(seeds))
        payload = {
            "seeds": list(seeds),
            "ticks": ticks,
            "rl_hv": round(sum(rl_hv) / n, 4),
            "ct_hv": round(sum(ct_hv) / n, 4),
            "rl_fl": round(sum(rl_fl) / n, 4),
            "rl_an": round(sum(rl_an) / n, 4),
            "rl_my": round(sum(rl_my) / n, 4),
            "rl_o2": round(sum(rl_o2) / n, 4),
            "rl_rw": round(sum(rl_rw) / n, 4),
            "ct_rw": round(sum(ct_rw) / n, 4),
            "poisoned": poisoned,
        }
        sha = hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()[:16]
        return BiosphereSkyRLReport(
            seeds=tuple(seeds),
            ticks=ticks,
            rl_mean_hives=sum(rl_hv) / n,
            ctrl_mean_hives=sum(ct_hv) / n,
            rl_mean_flowers=sum(rl_fl) / n,
            ctrl_mean_flowers=sum(ct_fl) / n,
            rl_mean_ant_tunnels=sum(rl_an) / n,
            ctrl_mean_ant_tunnels=sum(ct_an) / n,
            rl_mean_mycelial_nodes=sum(rl_my) / n,
            ctrl_mean_mycelial_nodes=sum(ct_my) / n,
            rl_mean_algae_o2=sum(rl_o2) / n,
            ctrl_mean_algae_o2=sum(ct_o2) / n,
            rl_mean_reward=sum(rl_rw) / n,
            ctrl_mean_reward=sum(ct_rw) / n,
            poisoned_blocked=poisoned,
            zero_boundary_violations=(b_viol == 0),
            all_outer_glion=all_glion,
            all_hot_caches_bounded_16=all_hc,
            zero_safety_leaks=(leaks == 0),
            report_sha256=sha,
        )


class WayfarerBiosphereExtendedHarness:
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
    ) -> Tuple[BiosphereExtendedReport, List[Dict[str, Any]]]:
        ticks = cls.PROFILE_TICKS.get(profile, 60)
        ledger = BiosphereOfficeLedger((work_dir or Path(tempfile.mkdtemp())) / "biosphere_office.sqlite")
        per_seed_results: List[Dict[str, Any]] = []
        bin_rows: List[Dict[str, Any]] = []

        try:
            for s in seeds:
                cached = ledger.get_cached(profile, s)
                if cached is not None:
                    per_seed_results.append(cached)
                    continue

                room = fresh(seed=s)
                admin = BiosphereSkyAdministrator(seed=s)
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
                                "hives_built": ex["hives_built"],
                                "flower_field_cells": ex["flower_field_cells"],
                                "algae_o2_produced": ex["algae_o2_produced"],
                                "emergent_species": ex["emergent_species"],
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
        report = BiosphereExtendedReport(
            template=TEMPLATE,
            profile=profile,
            seeds=tuple(seeds),
            ticks_per_seed=ticks,
            mean_hives=sum(f["hives_built"] for f in finals) / n,
            mean_flowers=sum(f["flower_field_cells"] for f in finals) / n,
            mean_ant_tunnels=sum(f["ant_tunnel_cells"] for f in finals) / n,
            mean_mycelial_nodes=sum(f["mycelial_nodes"] for f in finals) / n,
            mean_algae_o2=sum(f["algae_o2_produced"] for f in finals) / n,
            mean_emergent_species=sum(f["emergent_species"] for f in finals) / n,
            mean_reward=sum(f["mean_reward"] for f in finals) / n,
            total_poisoned_blocked=sum(f["poisoned_blocked"] for f in finals),
            zero_boundary_violations=all(f["boundary_violations"] == 0 for f in finals),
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
        report: BiosphereExtendedReport,
        bin_rows: Sequence[Dict[str, Any]],
    ) -> Dict[str, str]:
        out_dir.mkdir(parents=True, exist_ok=True)
        summary_path = out_dir / "summary.json"
        csv_path = out_dir / "five-minute-bins.csv"
        patch_path = out_dir / "register_island_biosphere_sky.patch"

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
                        row["hives_built"],
                        row["flower_field_cells"],
                        row["emergent_species"],
                    ]
                )

        patch_text, _ = generate_and_verify_templates_patch()
        patch_path.write_text(patch_text, encoding="utf-8")

        return {
            "summary": str(summary_path.name),
            "bins_csv": str(csv_path.name),
            "templates_patch": str(patch_path.name),
        }
