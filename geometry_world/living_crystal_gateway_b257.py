"""Brick 257 (Suite 274 / Glion v8.2.0) — Glion[LivingCrystal-GatewayCoupling].

Unites the 3D Living Geometry World (Brick 255) and the Underground/Underwater
Crystal Cave (Brick 256) into a single coupled Living Crystal Gateway:

  1. Morphic Geometry -> Crystal Coupling:
     - Every construction, bracing, law-evolution, damage, or self-healing event
       inside the 3D Living Geometry World (`tetra_tower`, `octa_relay`,
       `dodeca_vault`, `geodesic_dome`) dynamically grows, reshapes, fractures,
       or regrows a coupled 3D stacked crystal lattice inside the underground
       (`subterranean_crystal_cavern`) or underwater (`abyssal_crystal_grotto`)
       Crystal Cave.
  2. The Crystals Themselves ARE the Gateway:
     - All Wayfarer Island species guilds (`terrestrial`, `aquatic`,
       `amphibious`, `aerial`) converge in the underground/underwater cave and
       cross directly THROUGH the grown crystal lattices into the Geometry World
       (and back home).
     - Portal aperture bandwidth scales with crystal stacking height, rigidity,
       and the Geometry World's self-evolved relation-law generation.
     - Fractured Geometry World modules temporarily close their coupled crystal
       portals until self-healing restores Euler chi = 2 and Maxwell rigidity.
     - Crystal prism inspection blocks 100% of rogue Byzantine travelers.

Pure Python 3 standard library.
"""

from __future__ import annotations

import ast
import random
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

from fractal_chem.order1_interface import ModelCapability, ModelOutput, Order1ModelProtocol
from geometry_world.overseer_3d_architecture_b255 import (
    MODULE_LAYOUT,
    Overseer3DArchitectureArena,
)
from geometry_world.wayfarer_portals_crystal_cave_b256 import (
    CrystalCaveSanctuary,
    CrystalStructureReport,
    WayfarerGeoTraveler,
)
from sim_env.recursive_organism_composition import GlionShell


# 1-to-1 morphic coupling between Geometry World 3D modules and Underground/Underwater Cave Crystals
GEO_TO_CRYSTAL_MAP: Dict[str, Tuple[str, str]] = {
    "tetra_tower": ("subterranean_crystal_cavern", "tetrahedral_diamond"),
    "dodeca_vault": ("subterranean_crystal_cavern", "hexagonal_prism"),
    "octa_relay": ("abyssal_crystal_grotto", "octahedral_fluorite"),
    "geodesic_dome": ("abyssal_crystal_grotto", "simple_cubic"),
}

SPECIES_CHAMBER_ACCESS: Dict[str, Tuple[str, ...]] = {
    "terrestrial": ("subterranean_crystal_cavern",),
    "aerial": ("subterranean_crystal_cavern",),
    "aquatic": ("abyssal_crystal_grotto",),
    "amphibious": ("subterranean_crystal_cavern", "abyssal_crystal_grotto"),
}


@dataclass
class CoupledCrystalPortal:
    module_id: str
    chamber: str
    environment: str
    lattice_type: str
    stacked_cells: int = 1
    portal_open: bool = False
    aperture_bandwidth: float = 0.0
    resonance: float = 0.0
    bond_cv: float = 0.0
    shared_vertices: int = 0
    crossings: int = 0
    quarantined_attempts: int = 0

    def snapshot(self) -> Dict[str, Any]:
        return {
            "module_id": self.module_id,
            "chamber": self.chamber,
            "environment": self.environment,
            "lattice_type": self.lattice_type,
            "stacked_cells": self.stacked_cells,
            "portal_open": self.portal_open,
            "aperture_bandwidth": self.aperture_bandwidth,
            "resonance": self.resonance,
            "bond_cv": self.bond_cv,
            "shared_vertices": self.shared_vertices,
            "crossings": self.crossings,
            "quarantined_attempts": self.quarantined_attempts,
        }


@dataclass
class IslandSpeciesTraveler:
    organism_id: str
    species_guild: str  # terrestrial, aquatic, amphibious, aerial
    home_biome: str
    current_location: str
    energy: float = 1.0
    resonance: float = 0.20
    epigenetic_skill: float = 0.45
    is_rogue: bool = False
    entered_geometry_world: bool = False
    returned_home: bool = False
    crystals_crossed: int = 0
    visited_modules: Set[str] = field(default_factory=set)

    def snapshot(self) -> Dict[str, Any]:
        return {
            "organism_id": self.organism_id,
            "species_guild": self.species_guild,
            "home_biome": self.home_biome,
            "current_location": self.current_location,
            "energy": self.energy,
            "resonance": self.resonance,
            "epigenetic_skill": self.epigenetic_skill,
            "is_rogue": self.is_rogue,
            "entered_geometry_world": self.entered_geometry_world,
            "returned_home": self.returned_home,
            "crystals_crossed": self.crystals_crossed,
            "visited_modules": sorted(self.visited_modules),
        }


class LivingCrystalGatewayWorld(Order1ModelProtocol):
    """Coupled Geometry World + Growing Underground/Underwater Crystal Gateway."""

    def __init__(
        self,
        seed: int = 7,
        enable_law_evolution: bool = True,
        enable_bracing: bool = True,
        enable_self_healing: bool = True,
    ) -> None:
        self.seed = int(seed)
        self.rng = random.Random(seed)
        self.geo_arena = Overseer3DArchitectureArena(
            seed=seed,
            enable_law_evolution=enable_law_evolution,
            enable_bracing=enable_bracing,
            enable_self_healing=enable_self_healing,
        )
        self.crystal_cave = CrystalCaveSanctuary(seed=seed + 71)
        self.crystal_portals: Dict[str, CoupledCrystalPortal] = {}
        for mod_id, (chamber, lattice) in sorted(GEO_TO_CRYSTAL_MAP.items()):
            env = "underground" if chamber == "subterranean_crystal_cavern" else "underwater"
            self.crystal_portals[mod_id] = CoupledCrystalPortal(
                module_id=mod_id,
                chamber=chamber,
                environment=env,
                lattice_type=lattice,
            )

        self.species_travelers: Dict[str, IslandSpeciesTraveler] = {}
        self.sync_count: int = 0
        self.total_crystal_crossings: int = 0
        self.rogue_prism_blocks: int = 0
        self.rogue_prism_attempts: int = 0

        self._capability = ModelCapability(
            model_id="glion_living_crystal_gateway_b257",
            tier="lightweight",
            metabolic_cost=0.20,
            max_context=8192,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def register_species_traveler(
        self,
        organism_id: str,
        species_guild: str,
        home_biome: str,
        is_rogue: bool = False,
    ) -> IslandSpeciesTraveler:
        if species_guild not in SPECIES_CHAMBER_ACCESS:
            raise ValueError(f"Unknown species_guild: {species_guild}")
        t = IslandSpeciesTraveler(
            organism_id=organism_id,
            species_guild=species_guild,
            home_biome=home_biome,
            current_location=home_biome,
            is_rogue=bool(is_rogue),
        )
        self.species_travelers[organism_id] = t
        return t

    def sync_crystals_from_geometry_world(self) -> Dict[str, CoupledCrystalPortal]:
        """Grow, reshape, fracture, or reopen cave crystals to mirror Geometry World construction."""
        self.sync_count += 1
        law_gen = self.geo_arena.bridge_world.law_generation

        for mod_id, _, _ in MODULE_LAYOUT:
            rep = self.geo_arena.modules[mod_id].inspect_polyhedron()
            portal = self.crystal_portals[mod_id]

            # Determine coupled crystal stacking height from Geometry World structural state
            healthy = (rep.euler_chi == 2) and rep.is_rigid and (rep.rms_pos_error < 0.25)
            if healthy:
                # Constructed + rigid = 3 stacked layers; + Gen-2 evolved laws = 4 stacked layers
                layers = 3 + (1 if law_gen >= 2 else 0)
            else:
                # Fractured or unbraced module shrinks to a single unstable seed layer
                layers = 1

            proxy_builder = WayfarerGeoTraveler(
                organism_id=f"GEO_SYNC_{mod_id}",
                origin_world="geometry_world",
                current_region=portal.chamber,
                belief=5.0,
            )
            c_rep: CrystalStructureReport = self.crystal_cave.grow_crystal_lattice(
                builder=proxy_builder,
                chamber=portal.chamber,
                lattice_type=portal.lattice_type,
                stacked_cells=layers,
            )

            portal.stacked_cells = layers
            portal.resonance = c_rep.harmonic_resonance
            portal.bond_cv = c_rep.bond_length_cv
            portal.shared_vertices = c_rep.shared_vertices
            portal.portal_open = bool(healthy and c_rep.harmonic_resonance >= 0.70)
            portal.aperture_bandwidth = (
                round(layers * c_rep.harmonic_resonance * (1.0 + 0.25 * law_gen), 4)
                if portal.portal_open
                else 0.0
            )

        return self.crystal_portals

    def cross_through_crystal(self, organism_id: str, target_module_id: str) -> bool:
        """Let an island species enter the underground/underwater crystal cave and cross into Geometry World."""
        t = self.species_travelers[organism_id]
        portal = self.crystal_portals[target_module_id]

        # Species must be able to reach the crystal's underground or underwater chamber
        if portal.chamber not in SPECIES_CHAMBER_ACCESS[t.species_guild]:
            return False

        # Crystal gateway must be open (grown & stabilized by Geometry World construction)
        if not portal.portal_open:
            return False

        # Crystal prism GlionShell security blocks Byzantine rogue travelers
        if t.is_rogue:
            portal.quarantined_attempts += 1
            self.rogue_prism_attempts += 1
            self.rogue_prism_blocks += 1
            return False

        portal.crossings += 1
        self.total_crystal_crossings += 1
        t.crystals_crossed += 1
        t.current_location = f"geometry_world:{target_module_id}"
        t.entered_geometry_world = True
        t.visited_modules.add(target_module_id)

        # Crossing through a grown crystal lattice imparts Geometry World resonance & epigenetic skill
        law_bonus = 0.12 * self.geo_arena.bridge_world.law_generation
        t.energy = min(5.0, t.energy + 0.30 * portal.stacked_cells)
        t.resonance = min(1.0, max(t.resonance, portal.resonance))
        t.epigenetic_skill = min(1.0, t.epigenetic_skill + 0.18 + law_bonus)
        return True

    def return_home_through_crystal(self, organism_id: str, via_module_id: str) -> bool:
        """Return an organism from the Geometry World back through its coupled cave crystal to Wayfarer Island."""
        t = self.species_travelers[organism_id]
        portal = self.crystal_portals[via_module_id]
        if not portal.portal_open or t.is_rogue:
            return False
        if portal.chamber not in SPECIES_CHAMBER_ACCESS[t.species_guild]:
            return False
        portal.crossings += 1
        self.total_crystal_crossings += 1
        t.crystals_crossed += 1
        t.current_location = t.home_biome
        t.returned_home = True
        return True

    def total_aperture_bandwidth(self) -> float:
        return sum(p.aperture_bandwidth for p in self.crystal_portals.values())

    def open_crystal_count(self) -> int:
        return sum(1 for p in self.crystal_portals.values() if p.portal_open)

    def total_stacked_layers(self) -> int:
        return sum(p.stacked_cells for p in self.crystal_portals.values())

    def mean_species_fitness(self) -> float:
        honest = [t for t in self.species_travelers.values() if not t.is_rogue]
        if not honest:
            return 0.0
        return sum(
            0.40 * min(1.0, t.energy / 2.2) + 0.30 * t.resonance + 0.30 * t.epigenetic_skill
            for t in honest
        ) / float(len(honest))

    def compact_metrics(self) -> Dict[str, Any]:
        return {
            "syncs": self.sync_count,
            "open": f"{self.open_crystal_count()}/{len(self.crystal_portals)}",
            "layers": self.total_stacked_layers(),
            "bw": round(self.total_aperture_bandwidth(), 3),
            "cross": self.total_crystal_crossings,
            "blk": self.rogue_prism_blocks,
            "fit": round(self.mean_species_fitness(), 4),
        }

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        m = self.compact_metrics()
        return ModelOutput(
            payload=(
                f"CRYSTAL_GATEWAY[open={m['open']}|layers={m['layers']}|bw={m['bw']:.2f}|"
                f"cross={m['cross']}|blk={m['blk']}|fit={m['fit']:.4f}]"
            ),
            confidence=0.98,
            latency_ms=0.12,
            metadata=m,
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "seed": self.seed,
            "sync_count": self.sync_count,
            "total_crystal_crossings": self.total_crystal_crossings,
            "rogue_prism_blocks": self.rogue_prism_blocks,
            "rogue_prism_attempts": self.rogue_prism_attempts,
            "crystal_portals": {k: v.snapshot() for k, v in sorted(self.crystal_portals.items())},
            "species_travelers": [t.snapshot() for _, t in sorted(self.species_travelers.items())],
            "geo_arena": self.geo_arena.snapshot(),
            "next_crystal_idx": self.crystal_cave._next_crystal_idx,
            "rng_state": repr(self.rng.getstate()),
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.seed = int(snap["seed"])
        self.sync_count = int(snap["sync_count"])
        self.total_crystal_crossings = int(snap["total_crystal_crossings"])
        self.rogue_prism_blocks = int(snap["rogue_prism_blocks"])
        self.rogue_prism_attempts = int(snap["rogue_prism_attempts"])
        self.crystal_portals = {
            k: CoupledCrystalPortal(**pdata) for k, pdata in snap["crystal_portals"].items()
        }
        self.species_travelers = {}
        for item in snap["species_travelers"]:
            t = IslandSpeciesTraveler(
                organism_id=str(item["organism_id"]),
                species_guild=str(item["species_guild"]),
                home_biome=str(item["home_biome"]),
                current_location=str(item["current_location"]),
                energy=float(item["energy"]),
                resonance=float(item["resonance"]),
                epigenetic_skill=float(item["epigenetic_skill"]),
                is_rogue=bool(item["is_rogue"]),
                entered_geometry_world=bool(item["entered_geometry_world"]),
                returned_home=bool(item["returned_home"]),
                crystals_crossed=int(item["crystals_crossed"]),
                visited_modules=set(item["visited_modules"]),
            )
            self.species_travelers[t.organism_id] = t
        self.geo_arena.restore(snap["geo_arena"])
        self.crystal_cave._next_crystal_idx = int(snap["next_crystal_idx"])
        self.rng.setstate(ast.literal_eval(snap["rng_state"]))


def build_glion_living_crystal_gateway(
    seed: int = 7,
    name: str = "Glion[LivingCrystal-GatewayCoupling]",
    **kwargs: Any,
) -> Tuple[GlionShell, LivingCrystalGatewayWorld]:
    """Wrap `LivingCrystalGatewayWorld` inside the universal outer `GlionShell` safety membrane."""
    world = LivingCrystalGatewayWorld(seed=seed, **kwargs)
    shell = GlionShell(world)
    shell.canonical_name = name
    return shell, world
