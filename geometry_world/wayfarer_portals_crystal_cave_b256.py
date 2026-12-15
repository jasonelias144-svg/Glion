"""Brick 256 (Suite 273 / Glion v8.2.0) — Glion[WayfarerGeometry-PortalsAndCrystalCave].

Bridges the Wayfarer Island Biosphere (v8.0.0 / v8.1.0 Brick 250) and the 3D
Living Geometry World (Bricks 252-255) in two complementary ways:

  1. Bidirectional Dimensional Gateways (`DimensionalGatewayMesh`):
     - Connects every region of Wayfarer Island (surface canopy, coastal lagoon,
       volcanic ridge), the Underground & Underwater Crystal Caves, and all four
       3D Geometry World polyhedral hubs (tetra tower, octa relay, dodeca vault,
       geodesic dome) into a single 100%-reachable portal network.
     - Any Glion organism from either world can traverse portals back and forth
       while preserving its `GlionShell` safety membrane, identity, energy,
       epigenetic skill state, and belief.
     - Portal security gates inspect every crossing and quarantine rogue
       Byzantine travelers before they can enter another world.

  2. Underground & Underwater Crystal Cave (`CrystalCaveSanctuary`):
     - Two linked mineral chambers: `subterranean_crystal_cavern` (underground)
       and `abyssal_crystal_grotto` (underwater hydrothermal brine).
     - A single Glion organism can choose to enter either chamber and grow a 3D
       crystalline structure by stacking geometric unit-cell lattices
       (`simple_cubic`, `tetrahedral_diamond`, `hexagonal_prism`,
       `octahedral_fluorite`) made of live `GlionPoint` vertices and
       `LivingLine` crystal bonds, with real boundary-vertex sharing, lattice
       regularity, and harmonic energy amplification carried back across portals.

Pure Python 3 standard library.
"""

from __future__ import annotations

import ast
import math
import random
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from fractal_chem.order1_interface import ModelCapability, ModelOutput, Order1ModelProtocol
from geometry_world.geopoint_living_line_b252 import (
    GeometryWorldOverseer,
    Vec3,
    vec3_dist,
)
from sim_env.recursive_organism_composition import GlionShell


# All 9 regions spanning Wayfarer Island, Underground/Underwater Crystal Caves, and 3D Geometry World
WORLD_REGIONS: Dict[str, str] = {
    "wayfarer_surface_canopy": "wayfarer_island",
    "wayfarer_coastal_lagoon": "wayfarer_island",
    "wayfarer_volcanic_ridge": "wayfarer_island",
    "subterranean_crystal_cavern": "crystal_cave_underground",
    "abyssal_crystal_grotto": "crystal_cave_underwater",
    "geo_tetra_tower": "geometry_world",
    "geo_octa_relay": "geometry_world",
    "geo_dodeca_vault": "geometry_world",
    "geo_geodesic_dome": "geometry_world",
}

DEFAULT_PORTALS: Tuple[Tuple[str, str, str], ...] = (
    # Wayfarer Island internal & cave entrances
    ("P_CANOPY_LAGOON", "wayfarer_surface_canopy", "wayfarer_coastal_lagoon"),
    ("P_CANOPY_RIDGE", "wayfarer_surface_canopy", "wayfarer_volcanic_ridge"),
    ("P_RIDGE_SUBCAVE", "wayfarer_volcanic_ridge", "subterranean_crystal_cavern"),
    ("P_LAGOON_ABYSS", "wayfarer_coastal_lagoon", "abyssal_crystal_grotto"),
    # Underground <-> Underwater Crystal Cave submerged siphon portal
    ("P_CAVE_SIPHON", "subterranean_crystal_cavern", "abyssal_crystal_grotto"),
    # Cross-world dimensional gateways: Wayfarer & Crystal Caves <-> 3D Geometry World
    ("P_CANOPY_GEODESIC", "wayfarer_surface_canopy", "geo_geodesic_dome"),
    ("P_SUBCAVE_DODECA", "subterranean_crystal_cavern", "geo_dodeca_vault"),
    ("P_ABYSS_OCTA", "abyssal_crystal_grotto", "geo_octa_relay"),
    # Geometry World internal conduits
    ("P_GEODESIC_TETRA", "geo_geodesic_dome", "geo_tetra_tower"),
    ("P_TETRA_OCTA", "geo_tetra_tower", "geo_octa_relay"),
    ("P_OCTA_DODECA", "geo_octa_relay", "geo_dodeca_vault"),
)

LATTICE_TYPES: Tuple[str, ...] = (
    "simple_cubic",
    "tetrahedral_diamond",
    "hexagonal_prism",
    "octahedral_fluorite",
)


@dataclass
class PortalGateway:
    portal_id: str
    region_a: str
    region_b: str
    crossings: int = 0
    quarantined_attempts: int = 0
    active: bool = True


@dataclass
class WayfarerGeoTraveler:
    """An individual Glion organism able to traverse both Wayfarer Island and 3D Geometry World."""

    organism_id: str
    origin_world: str
    current_region: str
    energy: float = 1.0
    resonance: float = 0.25
    epigenetic_skill: float = 0.50
    belief: float = 5.0
    is_rogue: bool = False
    crystals_grown: int = 0
    portals_traversed: int = 0
    visited_worlds: Set[str] = field(default_factory=set)

    def snapshot(self) -> Dict[str, Any]:
        return {
            "organism_id": self.organism_id,
            "origin_world": self.origin_world,
            "current_region": self.current_region,
            "energy": self.energy,
            "resonance": self.resonance,
            "epigenetic_skill": self.epigenetic_skill,
            "belief": self.belief,
            "is_rogue": self.is_rogue,
            "crystals_grown": self.crystals_grown,
            "portals_traversed": self.portals_traversed,
            "visited_worlds": sorted(self.visited_worlds),
        }


@dataclass(frozen=True)
class CrystalStructureReport:
    crystal_id: str
    builder_id: str
    chamber: str
    environment: str  # "underground" or "underwater"
    lattice_type: str
    stacked_cells: int
    unique_vertices: int
    raw_vertices_unshared: int
    shared_vertices: int
    total_bonds: int
    mean_bond_length: float
    bond_length_cv: float
    harmonic_resonance: float
    energy_yield: float


def _unit_cell_geometry(lattice_type: str, cell_idx: int, spacing: float = 1.5) -> Tuple[List[Vec3], List[Tuple[int, int]]]:
    """Return local 3D vertices and bond pairs for the `cell_idx`-th stacked unit cell."""
    if lattice_type == "simple_cubic":
        # Stack cubes along z-axis; top face of cell k is bottom face of cell k+1 (4 shared verts/layer)
        z0 = cell_idx * spacing
        z1 = (cell_idx + 1) * spacing
        s = spacing
        verts: List[Vec3] = [
            (0.0, 0.0, z0), (s, 0.0, z0), (s, s, z0), (0.0, s, z0),
            (0.0, 0.0, z1), (s, 0.0, z1), (s, s, z1), (0.0, s, z1),
        ]
        edges = [
            (0, 1), (1, 2), (2, 3), (3, 0),
            (4, 5), (5, 6), (6, 7), (7, 4),
            (0, 4), (1, 5), (2, 6), (3, 7),
        ]
        return verts, edges

    if lattice_type == "tetrahedral_diamond":
        # Stack corner-sharing regular tetrahedra along x-axis (apex-to-base lattice chain)
        s = spacing
        h = s * math.sqrt(2.0 / 3.0)
        r = s / math.sqrt(3.0)
        x0 = cell_idx * s
        verts = [
            (x0, 0.0, 0.0),
            (x0 + s, 0.0, 0.0),
            (x0 + 0.5 * s, s * math.sqrt(3.0) / 2.0, 0.0),
            (x0 + 0.5 * s, r / 2.0, h),
        ]
        edges = [(0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3)]
        return verts, edges

    if lattice_type == "hexagonal_prism":
        # Quartz-like 6-fold hexagonal crystal prism stacked vertically along z (6 shared verts/layer)
        z0 = cell_idx * spacing
        z1 = (cell_idx + 1) * spacing
        r = spacing
        verts = []
        for z in (z0, z1):
            for k in range(6):
                ang = k * math.pi / 3.0
                verts.append((r * math.cos(ang), r * math.sin(ang), z))
        edges = []
        for k in range(6):
            edges.append((k, (k + 1) % 6))
            edges.append((6 + k, 6 + ((k + 1) % 6)))
            edges.append((k, 6 + k))
        return verts, edges

    if lattice_type == "octahedral_fluorite":
        # Vertex-sharing octahedra stacked vertically along z (top apex of k == bottom apex of k+1)
        r = spacing
        zc = (2 * cell_idx + 1) * r
        verts = [
            (r, 0.0, zc), (-r, 0.0, zc),
            (0.0, r, zc), (0.0, -r, zc),
            (0.0, 0.0, zc - r), (0.0, 0.0, zc + r),
        ]
        edges = [
            (0, 2), (2, 1), (1, 3), (3, 0),
            (4, 0), (4, 1), (4, 2), (4, 3),
            (5, 0), (5, 1), (5, 2), (5, 3),
        ]
        return verts, edges

    raise ValueError(f"Unsupported lattice_type: {lattice_type}")


class CrystalCaveSanctuary:
    """Underground & underwater mineral chambers where a single Glion grows stacked geometric crystals."""

    CHAMBER_PROFILES: Dict[str, Dict[str, Any]] = {
        "subterranean_crystal_cavern": {
            "environment": "underground",
            "mineral_bonus": 1.15,
            "preferred_lattices": ("hexagonal_prism", "tetrahedral_diamond"),
        },
        "abyssal_crystal_grotto": {
            "environment": "underwater",
            "mineral_bonus": 1.22,
            "preferred_lattices": ("octahedral_fluorite", "simple_cubic"),
        },
    }

    def __init__(self, seed: int = 7) -> None:
        self.seed = int(seed)
        self.crystals: Dict[str, CrystalStructureReport] = {}
        self.crystal_worlds: Dict[str, GeometryWorldOverseer] = {}
        self._next_crystal_idx: int = 0

    def grow_crystal_lattice(
        self,
        builder: WayfarerGeoTraveler,
        chamber: str,
        lattice_type: Optional[str] = None,
        stacked_cells: int = 3,
        spacing: float = 1.5,
    ) -> CrystalStructureReport:
        """A single Glion organism nucleates and stacks geometric unit cells inside the cave."""
        if chamber not in self.CHAMBER_PROFILES:
            raise ValueError(f"Unknown crystal cave chamber: {chamber}")
        if builder.current_region != chamber:
            raise ValueError(f"Builder {builder.organism_id} is in {builder.current_region}, not {chamber}")

        profile = self.CHAMBER_PROFILES[chamber]
        chosen_lattice = lattice_type or profile["preferred_lattices"][self._next_crystal_idx % 2]
        if chosen_lattice not in LATTICE_TYPES:
            raise ValueError(f"Unknown lattice type: {chosen_lattice}")

        cid = f"CRYS_{self._next_crystal_idx}"
        self._next_crystal_idx += 1

        # Build the actual 3D crystal out of GlionPoints & LivingLines with boundary-vertex merging
        crystal_world = GeometryWorldOverseer(
            seed=self.seed + self._next_crystal_idx * 19,
            target_length=spacing,
            connect_radius=spacing * 2.5,
            enable_connections=False,
        )
        coord_to_pid: Dict[Tuple[int, int, int], str] = {}
        raw_vertices = 0

        for cell_idx in range(max(1, stacked_cells)):
            cell_verts, cell_edges = _unit_cell_geometry(chosen_lattice, cell_idx, spacing=spacing)
            local_pids: List[str] = []
            for v in cell_verts:
                raw_vertices += 1
                qkey = (round(v[0] * 10000), round(v[1] * 10000), round(v[2] * 10000))
                if qkey in coord_to_pid:
                    local_pids.append(coord_to_pid[qkey])
                else:
                    pt = crystal_world.add_point(v)
                    pt.belief = builder.belief
                    coord_to_pid[qkey] = pt.point_id
                    local_pids.append(pt.point_id)
            for u, w in cell_edges:
                line = crystal_world.connect(local_pids[u], local_pids[w], initial_strength=0.82)
                if line is not None:
                    line.target_length = vec3_dist(
                        crystal_world.points[local_pids[u]].pos,
                        crystal_world.points[local_pids[w]].pos,
                    )
                    line.color_name = "EMERALD_BOND" if profile["environment"] == "underwater" else "GOLD_SYNC"

        # Let the crystal bonds settle slightly via LivingLine dynamics
        for _ in range(3):
            crystal_world.step(dt=0.05)

        unique_v = len(crystal_world.points)
        shared_v = raw_vertices - unique_v
        bond_lengths = [
            vec3_dist(crystal_world.points[l.a_id].pos, crystal_world.points[l.b_id].pos)
            for l in crystal_world.lines.values()
        ]
        mean_len = sum(bond_lengths) / float(max(1, len(bond_lengths)))
        var_len = sum((d - mean_len) ** 2 for d in bond_lengths) / float(max(1, len(bond_lengths)))
        cv_len = math.sqrt(var_len) / max(mean_len, 1e-9)

        # Harmonic resonance & mineral energy gain reward stacking + vertex sharing + regularity
        regularity = max(0.0, 1.0 - cv_len)
        sharing_factor = 1.0 + 0.15 * (shared_v / float(max(1, stacked_cells)))
        resonance = min(1.0, 0.55 + 0.12 * stacked_cells * regularity)
        energy_yield = round(0.28 * stacked_cells * regularity * sharing_factor * float(profile["mineral_bonus"]), 6)

        builder.energy = min(5.0, builder.energy + energy_yield)
        builder.resonance = min(1.0, max(builder.resonance, resonance))
        builder.epigenetic_skill = min(1.0, builder.epigenetic_skill + 0.08 * stacked_cells)
        builder.crystals_grown += 1

        report = CrystalStructureReport(
            crystal_id=cid,
            builder_id=builder.organism_id,
            chamber=chamber,
            environment=str(profile["environment"]),
            lattice_type=chosen_lattice,
            stacked_cells=stacked_cells,
            unique_vertices=unique_v,
            raw_vertices_unshared=raw_vertices,
            shared_vertices=shared_v,
            total_bonds=len(crystal_world.lines),
            mean_bond_length=mean_len,
            bond_length_cv=cv_len,
            harmonic_resonance=resonance,
            energy_yield=energy_yield,
        )
        self.crystals[cid] = report
        self.crystal_worlds[cid] = crystal_world
        return report


class WayfarerGeometryPortalWorld(Order1ModelProtocol):
    """Unified Biosphere + Crystal Cave + 3D Geometry World linked by bidirectional portals."""

    def __init__(self, seed: int = 7, portals_enabled: bool = True) -> None:
        self.seed = int(seed)
        self.rng = random.Random(seed)
        self.portals_enabled = bool(portals_enabled)

        self.portals: Dict[str, PortalGateway] = {}
        self.adj: Dict[str, List[Tuple[str, str]]] = {r: [] for r in WORLD_REGIONS}
        if self.portals_enabled:
            for pid, ra, rb in DEFAULT_PORTALS:
                self.portals[pid] = PortalGateway(portal_id=pid, region_a=ra, region_b=rb)
                self.adj[ra].append((rb, pid))
                self.adj[rb].append((ra, pid))
        for r in self.adj:
            self.adj[r].sort()

        self.travelers: Dict[str, WayfarerGeoTraveler] = {}
        self.crystal_cave = CrystalCaveSanctuary(seed=seed + 41)
        self.total_portal_crossings: int = 0
        self.rogue_portal_blocks: int = 0
        self.rogue_portal_attempts: int = 0

        self._capability = ModelCapability(
            model_id="glion_wayfarer_geometry_portals_crystal_cave_b256",
            tier="lightweight",
            metabolic_cost=0.15,
            max_context=8192,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def register_traveler(
        self,
        organism_id: str,
        start_region: str,
        energy: float = 1.0,
        epigenetic_skill: float = 0.50,
        is_rogue: bool = False,
    ) -> WayfarerGeoTraveler:
        if start_region not in WORLD_REGIONS:
            raise ValueError(f"Unknown region: {start_region}")
        origin = WORLD_REGIONS[start_region]
        t = WayfarerGeoTraveler(
            organism_id=organism_id,
            origin_world=origin,
            current_region=start_region,
            energy=float(energy),
            epigenetic_skill=float(epigenetic_skill),
            is_rogue=bool(is_rogue),
            visited_worlds={origin},
        )
        self.travelers[organism_id] = t
        return t

    def find_portal_route(self, start_region: str, target_region: str) -> Optional[List[Tuple[str, str]]]:
        """BFS shortest portal path returning list of `(next_region, portal_id)` hops."""
        if start_region == target_region:
            return []
        q: deque[Tuple[str, List[Tuple[str, str]]]] = deque([(start_region, [])])
        seen: Set[str] = {start_region}
        while q:
            cur, path = q.popleft()
            for nxt, pid in self.adj.get(cur, ()):
                if not self.portals[pid].active:
                    continue
                if nxt == target_region:
                    return path + [(nxt, pid)]
                if nxt not in seen:
                    seen.add(nxt)
                    q.append((nxt, path + [(nxt, pid)]))
        return None

    def all_pairs_reachability(self) -> float:
        """Fraction of ordered (region_a, region_b) pairs mutually reachable through active portals."""
        regions = sorted(WORLD_REGIONS.keys())
        total = len(regions) * len(regions)
        reachable = 0
        for ra in regions:
            for rb in regions:
                if self.find_portal_route(ra, rb) is not None:
                    reachable += 1
        return reachable / float(max(1, total))

    def traverse_to(self, organism_id: str, target_region: str) -> bool:
        """Move a Glion organism through portals to `target_region`, enforcing gateway security."""
        t = self.travelers[organism_id]
        route = self.find_portal_route(t.current_region, target_region)
        if route is None:
            return False
        if not route:
            return True

        # Portal membrane inspection blocks Byzantine rogue travelers at the first gateway
        if t.is_rogue:
            first_pid = route[0][1]
            self.portals[first_pid].quarantined_attempts += 1
            self.rogue_portal_attempts += 1
            self.rogue_portal_blocks += 1
            return False

        for nxt_region, pid in route:
            self.portals[pid].crossings += 1
            self.total_portal_crossings += 1
            t.portals_traversed += 1
            t.current_region = nxt_region
            t.visited_worlds.add(WORLD_REGIONS[nxt_region])
        return True

    def grow_crystal_at_current_chamber(
        self,
        organism_id: str,
        lattice_type: Optional[str] = None,
        stacked_cells: int = 3,
    ) -> CrystalStructureReport:
        t = self.travelers[organism_id]
        return self.crystal_cave.grow_crystal_lattice(
            builder=t,
            chamber=t.current_region,
            lattice_type=lattice_type,
            stacked_cells=stacked_cells,
        )

    def mean_honest_fitness(self) -> float:
        honest = [t for t in self.travelers.values() if not t.is_rogue]
        if not honest:
            return 0.0
        return sum(0.45 * min(1.0, t.energy / 2.2) + 0.30 * t.resonance + 0.25 * t.epigenetic_skill for t in honest) / float(len(honest))

    def compact_metrics(self) -> Dict[str, Any]:
        return {
            "regions": len(WORLD_REGIONS),
            "portals": len(self.portals),
            "reach": round(self.all_pairs_reachability(), 4),
            "crossings": self.total_portal_crossings,
            "crystals": len(self.crystal_cave.crystals),
            "rogue_blk": self.rogue_portal_blocks,
            "fit": round(self.mean_honest_fitness(), 4),
        }

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        m = self.compact_metrics()
        return ModelOutput(
            payload=(
                f"PORTAL_CAVE[reach={m['reach']:.2f}|crossings={m['crossings']}|"
                f"crystals={m['crystals']}|rogue_blk={m['rogue_blk']}|fit={m['fit']:.4f}]"
            ),
            confidence=0.98,
            latency_ms=0.09,
            metadata=m,
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "seed": self.seed,
            "portals_enabled": self.portals_enabled,
            "total_portal_crossings": self.total_portal_crossings,
            "rogue_portal_blocks": self.rogue_portal_blocks,
            "rogue_portal_attempts": self.rogue_portal_attempts,
            "portal_stats": {
                pid: (p.crossings, p.quarantined_attempts, p.active)
                for pid, p in sorted(self.portals.items())
            },
            "travelers": [t.snapshot() for _, t in sorted(self.travelers.items())],
            "next_crystal_idx": self.crystal_cave._next_crystal_idx,
            "crystals": {
                cid: {
                    "crystal_id": r.crystal_id,
                    "builder_id": r.builder_id,
                    "chamber": r.chamber,
                    "environment": r.environment,
                    "lattice_type": r.lattice_type,
                    "stacked_cells": r.stacked_cells,
                    "unique_vertices": r.unique_vertices,
                    "raw_vertices_unshared": r.raw_vertices_unshared,
                    "shared_vertices": r.shared_vertices,
                    "total_bonds": r.total_bonds,
                    "mean_bond_length": r.mean_bond_length,
                    "bond_length_cv": r.bond_length_cv,
                    "harmonic_resonance": r.harmonic_resonance,
                    "energy_yield": r.energy_yield,
                }
                for cid, r in sorted(self.crystal_cave.crystals.items())
            },
            "rng_state": repr(self.rng.getstate()),
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.seed = int(snap["seed"])
        self.portals_enabled = bool(snap["portals_enabled"])
        self.total_portal_crossings = int(snap["total_portal_crossings"])
        self.rogue_portal_blocks = int(snap["rogue_portal_blocks"])
        self.rogue_portal_attempts = int(snap["rogue_portal_attempts"])
        for pid, (cr, qa, act) in snap["portal_stats"].items():
            if pid in self.portals:
                self.portals[pid].crossings = int(cr)
                self.portals[pid].quarantined_attempts = int(qa)
                self.portals[pid].active = bool(act)
        self.travelers = {}
        for item in snap["travelers"]:
            t = WayfarerGeoTraveler(
                organism_id=str(item["organism_id"]),
                origin_world=str(item["origin_world"]),
                current_region=str(item["current_region"]),
                energy=float(item["energy"]),
                resonance=float(item["resonance"]),
                epigenetic_skill=float(item["epigenetic_skill"]),
                belief=float(item["belief"]),
                is_rogue=bool(item["is_rogue"]),
                crystals_grown=int(item["crystals_grown"]),
                portals_traversed=int(item["portals_traversed"]),
                visited_worlds=set(item["visited_worlds"]),
            )
            self.travelers[t.organism_id] = t
        self.crystal_cave._next_crystal_idx = int(snap["next_crystal_idx"])
        self.crystal_cave.crystals = {
            cid: CrystalStructureReport(**rdata)
            for cid, rdata in snap["crystals"].items()
        }
        self.rng.setstate(ast.literal_eval(snap["rng_state"]))


def build_glion_wayfarer_portals_crystal_cave(
    seed: int = 7,
    portals_enabled: bool = True,
    name: str = "Glion[WayfarerGeometry-PortalsAndCrystalCave]",
) -> Tuple[GlionShell, WayfarerGeometryPortalWorld]:
    """Wrap `WayfarerGeometryPortalWorld` inside the universal outer `GlionShell` safety membrane."""
    world = WayfarerGeometryPortalWorld(seed=seed, portals_enabled=portals_enabled)
    shell = GlionShell(world)
    shell.canonical_name = name
    return shell, world
