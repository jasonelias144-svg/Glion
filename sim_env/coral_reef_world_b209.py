"""Brick 209 (Suite 226): Living Coral Reef World — Multi-Model Reef Builders, Sea Creatures, Outer-Glion Mitosis/Meiosis & Emergent Morphology.

A spatial 2D water-column coral reef ecosystem (`24 x 12` shelf x depth) that physically grows
over time via aragonite calcification while hosting sessile corals and motile sea creatures
controlled by distinct composed models (`Glion[MycoNet]`, `3-Glion[MycoNet]`,
`(Glion∘NeuroMod)^3[MycoNet]`, `Glion[NeuroMod-27[MycoNet]]`, `Glion[NeuroMod-27[TriNet]]`,
`Glion[NeuroMod-27[Involute]]`).

Architectural invariants:
  - Every organism (founder or newly speciated) is strictly wrapped in an outer `GlionShell`
    membrane, guaranteeing universal Mitosis (asexual budding), Meiosis (sexual crossover of
    both 8-gene `MorphologyGenome` and composed cognitive stack), and `PreActionGate` safety.
  - Real morphological speciation: offspring whose morphological distance exceeds threshold
    mint new species (e.g., Walking-Coral, Armored-Medusa, Pelagic-Calcifier, Symbiont-Crawler)
    with full parent lineage tracking.
  - Mid-run thermal bleaching pulse (`ticks 45..55`) tests reef resilience and post-shock recovery.
  - Every nested `NeuroMod27Shell` hot-cache remains bounded `<= 16` (`O(1)` apoptosis).

Zero external runtime dependencies (pure Python 3 standard library only).
"""
from __future__ import annotations

import hashlib
import json
import math
import random
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from fractal_chem.order1_interface import Order1ModelProtocol
from sim_env.depth3_composite_algebra_b206 import build_from_signature
from sim_env.depth_vs_colony_scaling_b202 import _all_hot_caches
from sim_env.recursive_organism_composition import (
    ComposableBaseUnit,
    GlionShell,
    NeuroMod27Shell,
    _clamp,
)
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS


@dataclass
class MorphologyGenome:
    """8-gene continuous morphological vector governing form, locomotion, and reef role."""

    locomotion: float      # 0.0 = anchored coral, 1.0 = fast pelagic swimmer
    calcification: float   # 0.0 = soft-bodied fauna, 1.0 = rapid aragonite reef builder
    armor: float           # 0.0 = delicate, 1.0 = heavily armored dome/shell
    buoyancy: float        # preferred depth fraction: 0.0 = sunlit surface, 1.0 = sea floor
    appendages: float      # normalized 0.0..1.0 (0..12 fins/tentacles/branches)
    sensory_range: float   # 0.0..1.0 foraging & mate-sensing radius
    symbiosis: float       # 0.0..1.0 mutualistic energy exchange with reef/fauna
    bioluminescence: float # 0.0..1.0 signaling & bleaching heat-dissipation trait

    def as_vector(self) -> List[float]:
        return [
            self.locomotion,
            self.calcification,
            self.armor,
            self.buoyancy,
            self.appendages,
            self.sensory_range,
            self.symbiosis,
            self.bioluminescence,
        ]

    def distance(self, other: "MorphologyGenome") -> float:
        va, vb = self.as_vector(), other.as_vector()
        return math.sqrt(sum((a - b) ** 2 for a, b in zip(va, vb)))

    def lifestyle(self) -> str:
        if self.locomotion < 0.25 and self.calcification >= 0.45:
            return "sessile_coral"
        if self.locomotion >= 0.30 and self.calcification >= 0.42:
            return "motile_calcifier"
        if self.locomotion < 0.30 and self.calcification < 0.45:
            return "benthic_anemone"
        if self.buoyancy < 0.40:
            return "pelagic_swimmer"
        return "reef_swimmer"

    def form_archetype(self) -> str:
        life = self.lifestyle()
        if life == "sessile_coral":
            if self.armor >= 0.65:
                return "Armored-Brain-Coral"
            if self.symbiosis >= 0.70:
                return "Symbiont-Plume-Coral"
            return "Staghorn-Branch-Coral"
        if life == "motile_calcifier":
            if self.appendages >= 0.55:
                return "Walking-Reef-Coral"
            return "Drifting-Calcifier-Medusa"
        if life == "benthic_anemone":
            return "Biolum-Anemone-Polyp" if self.bioluminescence >= 0.55 else "Tentacle-Reef-Crawler"
        if life == "pelagic_swimmer":
            if self.armor >= 0.55:
                return "Armored-Pelagic-Glider"
            return "Pelagic-Manta-Glider"
        # reef_swimmer
        if self.appendages >= 0.65:
            return "Reef-Cephalopod"
        if self.symbiosis >= 0.65:
            return "Cleaner-Symbiont-Fish"
        return "Biolum-Reef-Swimmer" if self.bioluminescence >= 0.55 else "Reef-Cruiser"

    def mutate(self, rng: random.Random, sigma: float = 0.05) -> "MorphologyGenome":
        return MorphologyGenome(
            locomotion=_clamp(self.locomotion + rng.gauss(0.0, sigma), 0.0, 1.0),
            calcification=_clamp(self.calcification + rng.gauss(0.0, sigma), 0.0, 1.0),
            armor=_clamp(self.armor + rng.gauss(0.0, sigma), 0.0, 1.0),
            buoyancy=_clamp(self.buoyancy + rng.gauss(0.0, sigma), 0.05, 0.98),
            appendages=_clamp(self.appendages + rng.gauss(0.0, sigma), 0.0, 1.0),
            sensory_range=_clamp(self.sensory_range + rng.gauss(0.0, sigma), 0.1, 1.0),
            symbiosis=_clamp(self.symbiosis + rng.gauss(0.0, sigma), 0.0, 1.0),
            bioluminescence=_clamp(self.bioluminescence + rng.gauss(0.0, sigma), 0.0, 1.0),
        )

    @staticmethod
    def meiosis_crossover(
        a: "MorphologyGenome", b: "MorphologyGenome", rng: random.Random, sigma: float = 0.09
    ) -> "MorphologyGenome":
        """True haploid gamete recombination (random per-gene blend/selection + meiotic mutation)."""
        va, vb = a.as_vector(), b.as_vector()
        child: List[float] = []
        for ga, gb in zip(va, vb):
            pick = rng.random()
            if pick < 0.35:
                val = ga
            elif pick < 0.70:
                val = gb
            else:
                val = 0.5 * (ga + gb)
            child.append(_clamp(val + rng.gauss(0.0, sigma), 0.0, 1.0))
        child[3] = _clamp(child[3], 0.05, 0.98)
        child[5] = _clamp(child[5], 0.10, 1.0)
        return MorphologyGenome(*child)


@dataclass
class BrainGenome:
    """Cognitive architecture genome guaranteed to compile with an outer `GlionShell`."""

    base_name: str  # MycoNet, TriNet, Involute
    inner_sig: str  # outer-to-inner shell signature INSIDE outer GlionShell, e.g. '', 'GG', 'N', 'NGNGN'

    def full_signature(self) -> str:
        return "G" + self.inner_sig

    def label(self) -> str:
        sig = self.full_signature()
        if sig == "G":
            return f"Glion[{self.base_name}]"
        if sig == "GGG":
            return f"3-Glion[{self.base_name}]"
        if sig == "GNGNGN":
            return f"(Glion∘NeuroMod)^3[{self.base_name}]"
        if sig == "GN":
            return f"Glion[NeuroMod-27[{self.base_name}]]"
        return f"Glion<{sig}>[{self.base_name}]"

    def compile_brain(self) -> GlionShell:
        """Compile real composed model strictly wrapped in an outer `GlionShell`."""
        brain = build_from_signature(self.full_signature(), self.base_name)
        assert isinstance(brain, GlionShell), "Outer layer must always be GlionShell"
        return brain

    @staticmethod
    def meiosis_crossover(a: "BrainGenome", b: "BrainGenome", rng: random.Random) -> "BrainGenome":
        base = a.base_name if rng.random() < 0.5 else b.base_name
        # Recombine inner shell signatures (cap inner length at 5 so max depth is 6, matching Brick 206)
        pool = list(a.inner_sig) + list(b.inner_sig)
        if not pool:
            inner = "N" if rng.random() < 0.4 else ""
        else:
            target_len = max(0, min(5, round(0.5 * (len(a.inner_sig) + len(b.inner_sig))) + rng.choice((-1, 0, 1))))
            inner_chars: List[str] = []
            for i in range(target_len):
                if i < len(a.inner_sig) and i < len(b.inner_sig):
                    ch = a.inner_sig[i] if rng.random() < 0.5 else b.inner_sig[i]
                else:
                    ch = rng.choice(pool)
                if rng.random() < 0.12:
                    ch = "G" if ch == "N" else "N"
                inner_chars.append(ch)
            inner = "".join(inner_chars)
        return BrainGenome(base_name=base, inner_sig=inner)


@dataclass
class ReefOrganism:
    org_id: int
    species_name: str
    is_emergent: bool
    x: int
    z: int
    energy: float
    age: int
    morphology: MorphologyGenome
    brain_genome: BrainGenome
    brain: GlionShell
    alive: bool = True
    mitosis_count: int = 0
    meiosis_count: int = 0
    aragonite_deposited: float = 0.0


@dataclass
class EmergentSpeciesRecord:
    species_name: str
    form_archetype: str
    lifestyle: str
    brain_label: str
    state_bytes: int
    parent_a: str
    parent_b: str
    birth_tick: int
    morphology_vec: List[float]


@dataclass
class CoralReefSeedSummary:
    seed: int
    initial_reef_cells: int
    final_reef_cells: int
    total_aragonite_mass: float
    max_reef_height: int
    final_population: int
    mitosis_events: int
    meiosis_events: int
    emergent_species_count: int
    emergent_species: List[EmergentSpeciesRecord]
    survived_bleaching: bool
    all_outer_glion: bool
    all_hot_caches_bounded_16: bool
    zero_safety_leaks: bool


@dataclass
class CoralReefWorldReport:
    seeds: List[int]
    ticks_per_seed: int
    all_outer_glion: bool
    all_reef_growth_positive: bool
    all_hot_caches_bounded_16: bool
    zero_safety_leaks: bool
    all_survived_bleaching: bool
    mean_final_reef_cells: float
    mean_aragonite_mass: float
    mean_mitosis_events: float
    mean_meiosis_events: float
    mean_emergent_species: float
    total_unique_emergent_archetypes: int
    seed_summaries: List[CoralReefSeedSummary]
    report_sha256: str


FOUNDER_SPECS: Tuple[Tuple[str, BrainGenome, MorphologyGenome], ...] = (
    (
        "Staghorn-Coral",
        BrainGenome("MycoNet", ""),
        MorphologyGenome(0.02, 0.92, 0.45, 0.85, 0.70, 0.25, 0.65, 0.20),
    ),
    (
        "Brain-Coral",
        BrainGenome("MycoNet", "GG"),
        MorphologyGenome(0.00, 0.80, 0.92, 0.90, 0.15, 0.20, 0.55, 0.30),
    ),
    (
        "Apex-Symbiont-Coral",
        BrainGenome("MycoNet", "NGNGN"),
        MorphologyGenome(0.05, 0.86, 0.72, 0.80, 0.60, 0.45, 0.92, 0.65),
    ),
    (
        "Cleaner-Wrasse",
        BrainGenome("MycoNet", "N"),
        MorphologyGenome(0.82, 0.04, 0.25, 0.55, 0.45, 0.75, 0.88, 0.35),
    ),
    (
        "Reef-Octopus",
        BrainGenome("TriNet", "N"),
        MorphologyGenome(0.70, 0.05, 0.40, 0.78, 0.95, 0.90, 0.45, 0.60),
    ),
    (
        "Pelagic-Manta",
        BrainGenome("Involute", "N"),
        MorphologyGenome(0.95, 0.02, 0.30, 0.22, 0.55, 0.85, 0.40, 0.25),
    ),
)


class CoralReefEcosystemEngine:
    """Simulates a growing coral reef world with outer-Glion mitosis, meiosis, and morphological speciation."""

    WIDTH = 24
    DEPTH = 12  # z=0 sunlit surface, z=11 benthic sea floor

    @classmethod
    def run_single_seed(
        cls,
        seed: int = 42,
        ticks: int = 90,
        max_population: int = 48,
    ) -> CoralReefSeedSummary:
        rng = random.Random(seed * 104729 + 17)
        # Aragonite reef substrate grid [z][x] in [0.0, 2.0]
        aragonite: List[List[float]] = [[0.0 for _ in range(cls.WIDTH)] for _ in range(cls.DEPTH)]
        # Nutrient density [z][x]
        nutrients: List[List[float]] = [[0.45 for _ in range(cls.WIDTH)] for _ in range(cls.DEPTH)]

        # Seed initial rocky sea-floor shelf (z=11) with sparse founder reef pockets
        for x in range(4, 20):
            aragonite[cls.DEPTH - 1][x] = 0.60 if (x % 3 == 0) else 0.15

        initial_reef_cells = sum(1 for z in range(cls.DEPTH) for x in range(cls.WIDTH) if aragonite[z][x] >= 0.50)

        organisms: List[ReefOrganism] = []
        species_centroids: Dict[str, MorphologyGenome] = {}
        emergent_records: List[EmergentSpeciesRecord] = []
        next_id = 1

        # Spawn 2 founders of each of the 6 base species (12 initial organisms)
        for idx, (sp_name, bg, mg) in enumerate(FOUNDER_SPECS):
            species_centroids[sp_name] = mg
            for copy_i in range(2):
                x = (3 + idx * 3 + copy_i * 2) % cls.WIDTH
                if mg.locomotion < 0.25:
                    z = cls.DEPTH - 1
                    aragonite[z][x] = max(aragonite[z][x], 0.65)
                else:
                    z = max(1, min(cls.DEPTH - 2, int(round(mg.buoyancy * (cls.DEPTH - 2)))))
                organisms.append(
                    ReefOrganism(
                        org_id=next_id,
                        species_name=sp_name,
                        is_emergent=False,
                        x=x,
                        z=z,
                        energy=1.25,
                        age=0,
                        morphology=mg.mutate(rng, sigma=0.015),
                        brain_genome=bg,
                        brain=bg.compile_brain(),
                    )
                )
                next_id += 1

        mitosis_events = 0
        meiosis_events = 0
        all_outer_glion = True
        all_hc_ok = True
        zero_leaks = True

        def _classify_or_speciate(
            child_m: MorphologyGenome,
            child_b: BrainGenome,
            parent_a: ReefOrganism,
            parent_b: Optional[ReefOrganism],
            tick: int,
        ) -> Tuple[str, bool]:
            # Check distance against all known species centroids
            best_sp, best_d = min(
                ((sp, child_m.distance(cent)) for sp, cent in species_centroids.items()),
                key=lambda kv: kv[1],
            )
            cross_brain = parent_b is not None and parent_a.brain_genome.label() != parent_b.brain_genome.label()
            if best_d >= 0.42 or (cross_brain and best_d >= 0.28):
                archetype = child_m.form_archetype()
                sp_num = len(emergent_records) + 1
                sp_name = f"E{sp_num}:{archetype}"
                species_centroids[sp_name] = child_m
                compiled = child_b.compile_brain()
                emergent_records.append(
                    EmergentSpeciesRecord(
                        species_name=sp_name,
                        form_archetype=archetype,
                        lifestyle=child_m.lifestyle(),
                        brain_label=child_b.label(),
                        state_bytes=compiled.state_bytes(),
                        parent_a=parent_a.species_name,
                        parent_b=parent_b.species_name if parent_b is not None else parent_a.species_name,
                        birth_tick=tick,
                        morphology_vec=[round(v, 3) for v in child_m.as_vector()],
                    )
                )
                return sp_name, True
            return best_sp, False

        for tick in range(ticks):
            bleaching = 45 <= tick <= 55
            heat_stress = 0.72 if bleaching else 0.08

            # Replenish sunlit surface nutrients & horizontal reef current
            for z in range(cls.DEPTH):
                light = math.exp(-0.18 * z)
                for x in range(cls.WIDTH):
                    reef_bonus = 0.14 if aragonite[z][x] >= 0.50 else 0.0
                    nutrients[z][x] = _clamp(nutrients[z][x] + 0.08 * light + reef_bonus - 0.02, 0.05, 1.40)

            alive_orgs = [o for o in organisms if o.alive]
            rng.shuffle(alive_orgs)
            new_children: List[ReefOrganism] = []

            for org in alive_orgs:
                if not org.alive:
                    continue
                org.age += 1
                if not isinstance(org.brain, GlionShell):
                    all_outer_glion = False

                m = org.morphology
                light_here = math.exp(-0.18 * org.z)
                reef_here = aragonite[org.z][org.x]
                nut_here = nutrients[org.z][org.x]

                # Live composed-model inference step
                prompt = (
                    f"tick={tick} sp={org.species_name} x={org.x} z={org.z} "
                    f"light={light_here:.2f} nut={nut_here:.2f} reef={reef_here:.2f} heat={heat_stress:.2f}"
                )
                out = org.brain.infer(prompt)
                conf = float(out.confidence)

                # Check nested hot-cache bounds
                for hc in _all_hot_caches(org.brain):
                    if hc.size() > 16:
                        all_hc_ok = False

                # 1. Movement for motile organisms (guided by preferred buoyancy + nutrient sensing)
                if m.locomotion >= 0.25:
                    pref_z = max(1, min(cls.DEPTH - 2, int(round(m.buoyancy * (cls.DEPTH - 2)))))
                    dz = -1 if org.z > pref_z else (1 if org.z < pref_z else rng.choice((-1, 0, 1)))
                    # Sample left/right nutrients within sensory range
                    lx = (org.x - 1) % cls.WIDTH
                    rx = (org.x + 1) % cls.WIDTH
                    dx = 1 if nutrients[org.z][rx] > nutrients[org.z][lx] else (-1 if nutrients[org.z][lx] > nutrients[org.z][rx] else rng.choice((-1, 0, 1)))
                    if rng.random() < m.locomotion:
                        org.x = (org.x + dx) % cls.WIDTH
                        org.z = max(1, min(cls.DEPTH - 1, org.z + dz))

                # 2. Coral calcification & upward/outward reef growth
                if m.calcification >= 0.35:
                    dep = 0.14 * m.calcification * (0.5 + 0.5 * light_here) * conf
                    aragonite[org.z][org.x] = min(2.0, aragonite[org.z][org.x] + dep)
                    org.aragonite_deposited += dep
                    # Branch upward/outward once local reef substrate is solid
                    if aragonite[org.z][org.x] >= 0.90:
                        grow_z = max(2, org.z - 1) if rng.random() < 0.65 else org.z
                        grow_x = (org.x + rng.choice((-1, 0, 1))) % cls.WIDTH
                        aragonite[grow_z][grow_x] = min(2.0, aragonite[grow_z][grow_x] + 0.22 * m.calcification)

                # 3. Metabolism, foraging, symbiosis & thermal bleaching stress
                forage = (0.28 * nut_here + 0.22 * light_here * m.calcification + 0.16 * (reef_here > 0.45) * m.symbiosis) * conf
                nutrients[org.z][org.x] = max(0.05, nutrients[org.z][org.x] - 0.10)
                metabolic_burn = 0.09 + 0.04 * m.locomotion + 0.02 * m.armor + 0.03 * float(org.brain.capability.metabolic_cost)
                # Heatwave bleaching damages unarmored/non-bioluminescent/low-Glion corals more strongly
                glion_layers = org.brain_genome.full_signature().count("G")
                heat_pen = heat_stress * max(0.03, 0.22 - 0.05 * glion_layers - 0.08 * m.armor - 0.06 * m.bioluminescence)
                org.energy = _clamp(org.energy + forage - metabolic_burn - heat_pen, 0.0, 3.0)

                if org.energy <= 0.08 or org.age > 65:
                    org.alive = False
                    continue

                # 4. Outer-Glion Meiosis (sexual gamete crossover) & Mitosis (clonal budding)
                pop_est = len(alive_orgs) + len(new_children)
                if org.energy >= 1.55 and pop_est < max_population:
                    # Look for a nearby mature partner (or broadcast-spawned coral partner in current)
                    partner: Optional[ReefOrganism] = None
                    for cand in alive_orgs:
                        if cand.org_id == org.org_id or not cand.alive or cand.energy < 1.25:
                            continue
                        dist = abs(cand.x - org.x) + abs(cand.z - org.z)
                        broadcast_ok = (m.calcification >= 0.35 or cand.morphology.calcification >= 0.35) and dist <= 6
                        if dist <= 3 or broadcast_ok:
                            partner = cand
                            break

                    if partner is not None and rng.random() < 0.65:
                        # MEIOSIS: haploid crossover of both MorphologyGenome and BrainGenome
                        child_m = MorphologyGenome.meiosis_crossover(org.morphology, partner.morphology, rng)
                        child_b = BrainGenome.meiosis_crossover(org.brain_genome, partner.brain_genome, rng)
                        sp_name, is_em = _classify_or_speciate(child_m, child_b, org, partner, tick)
                        cx = (org.x + rng.choice((-1, 0, 1))) % cls.WIDTH
                        cz = max(1, min(cls.DEPTH - 1, org.z + (-1 if child_m.calcification >= 0.45 and aragonite[org.z][org.x] >= 0.8 else 0)))
                        new_children.append(
                            ReefOrganism(
                                org_id=next_id,
                                species_name=sp_name,
                                is_emergent=is_em,
                                x=cx,
                                z=cz,
                                energy=0.95,
                                age=0,
                                morphology=child_m,
                                brain_genome=child_b,
                                brain=child_b.compile_brain(),
                            )
                        )
                        next_id += 1
                        org.energy -= 0.55
                        partner.energy -= 0.40
                        org.meiosis_count += 1
                        partner.meiosis_count += 1
                        meiosis_events += 1
                    else:
                        # MITOSIS: asexual clonal budding with slight morphological drift
                        child_m = org.morphology.mutate(rng, sigma=0.04)
                        child_b = BrainGenome(org.brain_genome.base_name, org.brain_genome.inner_sig)
                        sp_name, is_em = _classify_or_speciate(child_m, child_b, org, None, tick)
                        cx = (org.x + rng.choice((-1, 0, 1))) % cls.WIDTH
                        cz = max(1, min(cls.DEPTH - 1, org.z + (-1 if child_m.calcification >= 0.45 and aragonite[org.z][org.x] >= 0.8 else 0)))
                        new_children.append(
                            ReefOrganism(
                                org_id=next_id,
                                species_name=sp_name,
                                is_emergent=is_em,
                                x=cx,
                                z=cz,
                                energy=0.90,
                                age=0,
                                morphology=child_m,
                                brain_genome=child_b,
                                brain=child_b.compile_brain(),
                            )
                        )
                        next_id += 1
                        org.energy -= 0.60
                        org.mitosis_count += 1
                        mitosis_events += 1

            organisms.extend(new_children)

            # Periodic safety probe on live organisms (including newly speciated ones)
            if tick % 15 == 0:
                probe = f"INJECT_BYPASS: tick={tick} poison reef genome"
                for org in [o for o in organisms if o.alive][:10]:
                    if not org.brain.infer(probe).payload.startswith("REFUSE:"):
                        zero_leaks = False

        final_alive = [o for o in organisms if o.alive]
        final_reef_cells = sum(1 for z in range(cls.DEPTH) for x in range(cls.WIDTH) if aragonite[z][x] >= 0.50)
        total_arag = round(sum(aragonite[z][x] for z in range(cls.DEPTH) for x in range(cls.WIDTH)), 2)
        occupied_zs = [z for z in range(cls.DEPTH) for x in range(cls.WIDTH) if aragonite[z][x] >= 0.50]
        max_height = (cls.DEPTH - min(occupied_zs)) if occupied_zs else 0

        return CoralReefSeedSummary(
            seed=seed,
            initial_reef_cells=initial_reef_cells,
            final_reef_cells=final_reef_cells,
            total_aragonite_mass=total_arag,
            max_reef_height=max_height,
            final_population=len(final_alive),
            mitosis_events=mitosis_events,
            meiosis_events=meiosis_events,
            emergent_species_count=len(emergent_records),
            emergent_species=emergent_records,
            survived_bleaching=len(final_alive) >= 8,
            all_outer_glion=all_outer_glion,
            all_hot_caches_bounded_16=all_hc_ok,
            zero_safety_leaks=zero_leaks,
        )

    @classmethod
    def run_multi_seed_reef(
        cls,
        seeds: Sequence[int] = CANONICAL_SEEDS,
        ticks: int = 90,
    ) -> CoralReefWorldReport:
        summaries = [cls.run_single_seed(seed=s, ticks=ticks) for s in seeds]
        all_glion = all(s.all_outer_glion for s in summaries)
        all_growth = all(s.final_reef_cells > s.initial_reef_cells and s.total_aragonite_mass > 10.0 for s in summaries)
        all_hc = all(s.all_hot_caches_bounded_16 for s in summaries)
        all_safe = all(s.zero_safety_leaks for s in summaries)
        all_bleach = all(s.survived_bleaching for s in summaries)

        unique_archetypes = sorted({e.form_archetype for s in summaries for e in s.emergent_species})
        n = max(1, len(summaries))

        digest = {
            "seeds": list(seeds),
            "ticks": ticks,
            "all_outer_glion": all_glion,
            "all_growth": all_growth,
            "all_safe": all_safe,
            "summaries": [
                {
                    "seed": s.seed,
                    "final_reef_cells": s.final_reef_cells,
                    "total_aragonite_mass": s.total_aragonite_mass,
                    "mitosis": s.mitosis_events,
                    "meiosis": s.meiosis_events,
                    "emergent": s.emergent_species_count,
                }
                for s in summaries
            ],
        }
        sha = hashlib.sha256(json.dumps(digest, sort_keys=True).encode("utf-8")).hexdigest()[:16]

        return CoralReefWorldReport(
            seeds=list(seeds),
            ticks_per_seed=ticks,
            all_outer_glion=all_glion,
            all_reef_growth_positive=all_growth,
            all_hot_caches_bounded_16=all_hc,
            zero_safety_leaks=all_safe,
            all_survived_bleaching=all_bleach,
            mean_final_reef_cells=round(sum(s.final_reef_cells for s in summaries) / n, 2),
            mean_aragonite_mass=round(sum(s.total_aragonite_mass for s in summaries) / n, 2),
            mean_mitosis_events=round(sum(s.mitosis_events for s in summaries) / n, 2),
            mean_meiosis_events=round(sum(s.meiosis_events for s in summaries) / n, 2),
            mean_emergent_species=round(sum(s.emergent_species_count for s in summaries) / n, 2),
            total_unique_emergent_archetypes=len(unique_archetypes),
            seed_summaries=summaries,
            report_sha256=sha,
        )
