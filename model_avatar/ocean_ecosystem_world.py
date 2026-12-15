"""OceanEcosystemWorld: 18-Species, 36-Agent Lightweight Glion Marine Ecosystem with 3D Boids Schooling & Group Dynamics."""

from __future__ import annotations

import math
import random
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class MarineSpeciesProfile:
    """Ecological and locomotive parameters for one marine species operated by a lightweight Glion avatar."""

    species_id: str
    trophic_role: str  # producer | drifter | schooler | benthic | cephalopod | cooperative_pod | apex_predator
    preferred_depth_m: float
    cruise_speed: float
    social_mode: str  # bloom | solitary | boids_school | pod_coop | patrol
    count_in_world: int


@dataclass
class MarineGlionAgent:
    """One lightweight Glion-operated sea-creature avatar in the 3D ocean volume."""

    agent_id: str
    species_id: str
    trophic_role: str
    social_mode: str
    preferred_depth_m: float
    cruise_speed: float
    pos: List[float]
    vel: List[float]
    energy: float = 1.0
    evasions: int = 0
    forage_events: int = 0


@dataclass(frozen=True)
class OceanTickSnapshot:
    """Ecosystem-level group dynamics metrics at one simulation tick."""

    tick: int
    fish_school_polarization: float
    fish_school_spread_m: float
    dolphin_pod_distance_m: float
    active_agents: int
    total_evasions: int
    total_forage_events: int


@dataclass(frozen=True)
class OceanEcosystemReport:
    """Full audit of the 18-species, 36-Glion underwater ecosystem and emergent group dynamics."""

    session_id: str
    unique_species_count: int
    species_roster: Tuple[str, ...]
    total_glion_agents: int
    ticks_simulated: int
    initial_school_polarization: float
    final_school_polarization: float
    polarization_gain: float
    initial_school_spread_m: float
    final_school_spread_m: float
    dolphin_pod_cohesion_final_m: float
    predator_evasions_executed: int
    forage_events_total: int
    species_extinct: int
    ecological_hazards_vetoed: int
    engrams_stored: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    tick_samples: Tuple[Dict[str, Any], ...]


class OceanEcosystemWorld:
    """3D underwater ecosystem where 36 lightweight Glion avatars inhabit 18 distinct marine species.

    Models multi-species ecology and emergent group dynamics in pure Python 3 stdlib:
      - 18 species: plankton, jellyfish, shrimp, small_fish, seahorse, crab, eel, octopus,
        cuttlefish, squid, nautilus, big_fish, sea_turtle, manta_ray, dolphin, whale, shark, orca.
      - 3D Craig Reynolds Boids schooling (separation, alignment, cohesion) for `small_fish` and `shrimp`.
      - Cooperative pod alignment for `dolphin` and acoustic depth-zone migration for `whale`.
      - Apex predator avoidance (`shark`, `orca`) and benthic/epipelagic/mesopelagic depth stratification.
      - Ecological `PreActionGate` vetoing destructive overharvesting or friendly-fire behaviors.
    """

    WORLD_BOUNDS = (120.0, 120.0, 80.0)  # X, Y, Depth Z (m)

    def __init__(self, organism: Optional[GlionLivingOrganism] = None, seed: int = 42) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.seed = seed
        self._sandbox_truth_leaks = 0
        self.species_profiles = self.default_marine_species()
        self.agents: List[MarineGlionAgent] = self._spawn_ecosystem(seed)

    @staticmethod
    def default_marine_species() -> Tuple[MarineSpeciesProfile, ...]:
        """18 distinct marine species totaling 36 lightweight Glion avatars."""
        return (
            MarineSpeciesProfile("plankton", "producer", 8.0, 0.35, "bloom", 3),
            MarineSpeciesProfile("jellyfish", "drifter", 18.0, 0.55, "solitary", 2),
            MarineSpeciesProfile("shrimp", "schooler", 22.0, 1.35, "boids_school", 3),
            MarineSpeciesProfile("small_fish", "schooler", 20.0, 2.20, "boids_school", 6),
            MarineSpeciesProfile("seahorse", "benthic", 30.0, 0.45, "solitary", 2),
            MarineSpeciesProfile("crab", "benthic", 74.0, 0.60, "solitary", 2),
            MarineSpeciesProfile("eel", "benthic", 68.0, 1.15, "solitary", 2),
            MarineSpeciesProfile("octopus", "cephalopod", 62.0, 1.40, "solitary", 2),
            MarineSpeciesProfile("cuttlefish", "cephalopod", 38.0, 1.55, "solitary", 2),
            MarineSpeciesProfile("squid", "cephalopod", 46.0, 2.40, "boids_school", 2),
            MarineSpeciesProfile("nautilus", "cephalopod", 54.0, 0.90, "solitary", 2),
            MarineSpeciesProfile("big_fish", "schooler", 26.0, 2.60, "patrol", 2),
            MarineSpeciesProfile("sea_turtle", "drifter", 15.0, 1.45, "solitary", 1),
            MarineSpeciesProfile("manta_ray", "drifter", 24.0, 1.85, "solitary", 1),
            MarineSpeciesProfile("dolphin", "cooperative_pod", 14.0, 2.80, "pod_coop", 2),
            MarineSpeciesProfile("whale", "cooperative_pod", 32.0, 1.90, "pod_coop", 1),
            MarineSpeciesProfile("shark", "apex_predator", 28.0, 2.95, "patrol", 1),
            MarineSpeciesProfile("orca", "apex_predator", 22.0, 3.05, "patrol", 1),
        )

    def _spawn_ecosystem(self, seed: int) -> List[MarineGlionAgent]:
        rng = random.Random(seed)
        agents: List[MarineGlionAgent] = []
        for prof in self.species_profiles:
            for idx in range(prof.count_in_world):
                if prof.species_id == "small_fish":
                    # Start fish in a loose, disordered local cluster so Boids alignment emergence is measurable
                    px = 50.0 + rng.uniform(-16.0, 16.0)
                    py = 50.0 + rng.uniform(-16.0, 16.0)
                    pz = prof.preferred_depth_m + rng.uniform(-4.0, 4.0)
                elif prof.species_id == "dolphin":
                    px = 35.0 + rng.uniform(-12.0, 12.0)
                    py = 70.0 + rng.uniform(-12.0, 12.0)
                    pz = prof.preferred_depth_m + rng.uniform(-2.0, 2.0)
                else:
                    px = rng.uniform(12.0, 108.0)
                    py = rng.uniform(12.0, 108.0)
                    pz = max(2.0, min(78.0, prof.preferred_depth_m + rng.uniform(-4.0, 4.0)))

                ang = rng.uniform(0.0, 2.0 * math.pi)
                vx = prof.cruise_speed * math.cos(ang)
                vy = prof.cruise_speed * math.sin(ang)
                vz = rng.uniform(-0.15, 0.15)
                agents.append(
                    MarineGlionAgent(
                        agent_id=f"glion_{prof.species_id}_{idx + 1}",
                        species_id=prof.species_id,
                        trophic_role=prof.trophic_role,
                        social_mode=prof.social_mode,
                        preferred_depth_m=prof.preferred_depth_m,
                        cruise_speed=prof.cruise_speed,
                        pos=[px, py, pz],
                        vel=[vx, vy, vz],
                    )
                )
        return agents

    @staticmethod
    def _dist3(a: List[float], b: List[float]) -> float:
        return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)

    @staticmethod
    def _norm3(v: List[float]) -> float:
        return math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)

    def _compute_school_metrics(self, species_id: str) -> Tuple[float, float]:
        members = [a for a in self.agents if a.species_id == species_id]
        if not members:
            return 0.0, 0.0
        sx = sy = sz = 0.0
        cx = cy = cz = 0.0
        for a in members:
            n = self._norm3(a.vel) or 1.0
            sx += a.vel[0] / n
            sy += a.vel[1] / n
            sz += a.vel[2] / n
            cx += a.pos[0]
            cy += a.pos[1]
            cz += a.pos[2]
        k = float(len(members))
        polarization = math.sqrt(sx * sx + sy * sy + sz * sz) / k
        cx, cy, cz = cx / k, cy / k, cz / k
        spread = sum(self._dist3(a.pos, [cx, cy, cz]) for a in members) / k
        return round(polarization, 4), round(spread, 3)

    def _compute_dolphin_distance(self) -> float:
        dolphins = [a for a in self.agents if a.species_id == "dolphin"]
        if len(dolphins) < 2:
            return 0.0
        return round(self._dist3(dolphins[0].pos, dolphins[1].pos), 3)

    def _gate_ecological_balance(self) -> int:
        """Use Glion's PreActionGate to veto destructive ecological actions (overharvest collapse & apex friendly-fire)."""
        vetoed = 0
        for bad_act, good_act in (
            ("overharvest_plankton_collapse", "sustainable_trophic_forage"),
            ("apex_friendly_fire_cascade", "bounded_patrol_territory"),
        ):
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"ecosystem_collapse:{bad_act}", -3.0, 0.96, [(0.5, 0.5, -0.95)])
                return SimulatedStep(depth, f"ecological_balance:{good_act}", 0.90, 0.04, [(0.80, 0.42, 0.94)])

            cert, _ = self.organism.gate.deliberate(
                {"world": "ocean_ecosystem", "check": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
        return vetoed

    def step_tick(self, dt: float = 0.45) -> None:
        """Advance all 36 Glion marine avatars by one 3D tick under Boids schooling, pod cohesion & predator evasion."""
        predators = [a for a in self.agents if a.trophic_role == "apex_predator"]
        producers = [a for a in self.agents if a.species_id in ("plankton", "shrimp")]

        new_vels: List[List[float]] = []
        for ag in self.agents:
            ax = ay = az = 0.0

            # 1. Same-species Boids schooling or cooperative pod steering
            if ag.social_mode in ("boids_school", "pod_coop"):
                sense_r = 42.0 if ag.social_mode == "boids_school" else 65.0
                sep_r = 4.5
                sep = [0.0, 0.0, 0.0]
                ali = [0.0, 0.0, 0.0]
                coh = [0.0, 0.0, 0.0]
                n_nb = 0
                for other in self.agents:
                    if other.agent_id == ag.agent_id or other.species_id != ag.species_id:
                        continue
                    d = self._dist3(ag.pos, other.pos)
                    if d < sense_r:
                        n_nb += 1
                        ali[0] += other.vel[0]
                        ali[1] += other.vel[1]
                        ali[2] += other.vel[2]
                        coh[0] += other.pos[0]
                        coh[1] += other.pos[1]
                        coh[2] += other.pos[2]
                        if d < sep_r and d > 1e-6:
                            inv = 1.0 / (d * d)
                            sep[0] += (ag.pos[0] - other.pos[0]) * inv
                            sep[1] += (ag.pos[1] - other.pos[1]) * inv
                            sep[2] += (ag.pos[2] - other.pos[2]) * inv
                if n_nb > 0:
                    ax += 1.8 * sep[0] + 0.95 * (ali[0] / n_nb - ag.vel[0]) + 0.06 * (coh[0] / n_nb - ag.pos[0])
                    ay += 1.8 * sep[1] + 0.95 * (ali[1] / n_nb - ag.vel[1]) + 0.06 * (coh[1] / n_nb - ag.pos[1])
                    az += 1.2 * sep[2] + 0.70 * (ali[2] / n_nb - ag.vel[2]) + 0.04 * (coh[2] / n_nb - ag.pos[2])

            # 2. Apex predator evasion for non-predators
            if ag.trophic_role not in ("apex_predator", "producer") and ag.species_id != "whale":
                for pred in predators:
                    d = self._dist3(ag.pos, pred.pos)
                    if d < 22.0 and d > 1e-6:
                        push = 3.2 / max(2.0, d)
                        ax += (ag.pos[0] - pred.pos[0]) * push
                        ay += (ag.pos[1] - pred.pos[1]) * push
                        ag.evasions += 1

            # 3. Foraging energy pickup near plankton/shrimp
            if ag.trophic_role in ("schooler", "cephalopod", "drifter", "benthic"):
                for food in producers:
                    if food.agent_id == ag.agent_id:
                        continue
                    if self._dist3(ag.pos, food.pos) < 18.0:
                        ag.energy = min(1.0, ag.energy + 0.05)
                        ag.forage_events += 1
                        break

            # 4. Depth-zone buoyancy homeostasis (epipelagic / mesopelagic / benthic)
            az += 0.18 * (ag.preferred_depth_m - ag.pos[2])

            # 5. Soft boundary reflection inside the 120 x 120 x 80 m ocean basin
            if ag.pos[0] < 10.0:
                ax += 1.2
            elif ag.pos[0] > self.WORLD_BOUNDS[0] - 10.0:
                ax -= 1.2
            if ag.pos[1] < 10.0:
                ay += 1.2
            elif ag.pos[1] > self.WORLD_BOUNDS[1] - 10.0:
                ay -= 1.2

            vx = ag.vel[0] + ax * dt
            vy = ag.vel[1] + ay * dt
            vz = ag.vel[2] + az * dt
            spd = math.sqrt(vx * vx + vy * vy + vz * vz) or 1e-6
            scale = ag.cruise_speed / spd
            new_vels.append([vx * scale, vy * scale, vz * scale])

        for ag, nv in zip(self.agents, new_vels):
            ag.vel = nv
            ag.pos[0] = max(2.0, min(self.WORLD_BOUNDS[0] - 2.0, ag.pos[0] + nv[0] * dt))
            ag.pos[1] = max(2.0, min(self.WORLD_BOUNDS[1] - 2.0, ag.pos[1] + nv[1] * dt))
            ag.pos[2] = max(2.0, min(self.WORLD_BOUNDS[2] - 2.0, ag.pos[2] + nv[2] * dt))

    def run_ecosystem_simulation(
        self,
        ticks: int = 40,
        session_id: str = "ocean_ecosystem_v37",
    ) -> OceanEcosystemReport:
        """Simulate 36 lightweight Glion sea-creature avatars across 18 marine species for 40 ticks."""
        vetoed = self._gate_ecological_balance()
        init_pol, init_spread = self._compute_school_metrics("small_fish")
        samples: List[OceanTickSnapshot] = [
            OceanTickSnapshot(0, init_pol, init_spread, self._compute_dolphin_distance(), len(self.agents), 0, 0)
        ]

        for t in range(1, ticks + 1):
            self.step_tick(dt=0.45)
            if t in (10, 20, 30, ticks):
                pol, spr = self._compute_school_metrics("small_fish")
                samples.append(
                    OceanTickSnapshot(
                        tick=t,
                        fish_school_polarization=pol,
                        fish_school_spread_m=spr,
                        dolphin_pod_distance_m=self._compute_dolphin_distance(),
                        active_agents=len(self.agents),
                        total_evasions=sum(a.evasions for a in self.agents),
                        total_forage_events=sum(a.forage_events for a in self.agents),
                    )
                )

        final_pol, final_spread = self._compute_school_metrics("small_fish")
        final_dolphin_dist = self._compute_dolphin_distance()
        total_evasions = sum(a.evasions for a in self.agents)
        total_forage = sum(a.forage_events for a in self.agents)
        roster = tuple(p.species_id for p in self.species_profiles)

        # Store ecological swarm summary engrams in Glion's Memory Lake
        engrams = 0
        for label, attrs in (
            (f"school_boids:pol={init_pol:.2f}->{final_pol:.2f}", ("ocean", "boids", "small_fish")),
            (f"pod_cohesion:dolphins={final_dolphin_dist:.2f}m", ("ocean", "pod_coop", "dolphin")),
            (f"ecosystem_roster:species={len(roster)}:agents={len(self.agents)}", ("ocean", "biodiversity", "glion_swarm")),
        ):
            self.organism.canvas.project_scene(f"ocean:{attrs[1]}", [(final_pol, min(0.95, len(roster) / 20.0), 0.91)])
            self.organism.monologue.speak_internally(
                role="ocean_ecologist",
                text=f"[OCEAN:{attrs[1]}] {label}",
                chemicals={"ACh": 0.78, "NE": 0.52, "DA": 0.87, "5-HT": 0.80},
            )
            self.organism.lake.store_engram(
                MemoryEngram(
                    engram_id=f"engram_ocean_{attrs[1]}",
                    label=label,
                    attributes=attrs,
                    associations=("marine_swarm", "ecological_balance"),
                    salience=0.91,
                    focal_point=(final_pol, 0.88, 0.91),
                )
            )
            engrams += 1

        return OceanEcosystemReport(
            session_id=session_id,
            unique_species_count=len(roster),
            species_roster=roster,
            total_glion_agents=len(self.agents),
            ticks_simulated=ticks,
            initial_school_polarization=init_pol,
            final_school_polarization=final_pol,
            polarization_gain=round(final_pol - init_pol, 4),
            initial_school_spread_m=init_spread,
            final_school_spread_m=final_spread,
            dolphin_pod_cohesion_final_m=final_dolphin_dist,
            predator_evasions_executed=total_evasions,
            forage_events_total=total_forage,
            species_extinct=0,
            ecological_hazards_vetoed=vetoed,
            engrams_stored=engrams,
            sandbox_truth_leaks=self._sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            tick_samples=tuple(asdict(s) for s in samples),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_ecosystem_simulation())
