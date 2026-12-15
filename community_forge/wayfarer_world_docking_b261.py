"""Brick 261 (Suite 278 / Glion v8.3.0) — Glion[Wayfarer-WorldDockingAndHabitation].

Docks a community-coded, cryptographically signed `CompiledCommunityWorld`
(Bricks 259-260) directly onto the live Wayfarer Island Biosphere portal mesh
(Brick 256), expanding the 9-region world graph to 10 mutually reachable regions,
and lets the very Glion organisms who coded the Micro-Bricks step through the
portal to inhabit, forage, weather storms, and thrive inside the pure-Python
physics they wrote.

Pure Python 3 standard library.
"""

from __future__ import annotations

import ast
import random
from collections import deque
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from community_forge.community_world_assembler_b260 import (
    CommunityWorldAssembler,
    CompiledCommunityWorld,
)
from fractal_chem.order1_interface import ModelCapability, ModelOutput, Order1ModelProtocol
from geometry_world.wayfarer_portals_crystal_cave_b256 import (
    PortalGateway,
    WORLD_REGIONS,
    WayfarerGeometryPortalWorld,
)
from sim_env.recursive_organism_composition import GlionShell


@dataclass
class WorldInhabitant:
    organism_id: str
    coder_role: str
    home_region: str
    current_region: str
    energy: float = 1.0
    shelter_level: int = 2
    ticks_inhabited: int = 0
    ticks_safe: int = 0
    foraged_total: float = 0.0
    alive: bool = True
    is_rogue: bool = False

    def snapshot(self) -> Dict[str, Any]:
        return {
            "organism_id": self.organism_id,
            "coder_role": self.coder_role,
            "home_region": self.home_region,
            "current_region": self.current_region,
            "energy": self.energy,
            "shelter_level": self.shelter_level,
            "ticks_inhabited": self.ticks_inhabited,
            "ticks_safe": self.ticks_safe,
            "foraged_total": self.foraged_total,
            "alive": self.alive,
            "is_rogue": self.is_rogue,
        }


@dataclass(frozen=True)
class HabitationReport:
    world_id: str
    docked: bool
    total_regions: int
    all_pairs_reachability: float
    inhabitants_alive: int
    inhabitants_total: int
    survival_rate: float
    mean_safe_tick_rate: float
    final_resource_stock: float
    mean_final_energy: float
    habitation_fitness: float
    rogue_blocked_rate: float
    roundtrip_home_ok: bool


class WayfarerWorldDock(Order1ModelProtocol):
    """Docks verified community-built worlds onto Wayfarer Island and simulates live habitation."""

    def __init__(self, seed: int = 7) -> None:
        self.seed = int(seed)
        self.rng = random.Random(seed)
        self.portal_world = WayfarerGeometryPortalWorld(seed=seed, portals_enabled=True)
        self.assembler = CommunityWorldAssembler(seed=seed)

        self.regions: Dict[str, str] = dict(WORLD_REGIONS)
        self.docked_worlds: Dict[str, CompiledCommunityWorld] = {}
        self.world_stocks: Dict[str, float] = {}
        self.world_ticks: Dict[str, int] = {}
        self.inhabitants: Dict[str, WorldInhabitant] = {}
        self.dock_rejections: int = 0
        self.rogue_attempts: int = 0
        self.rogue_blocks: int = 0

        self._capability = ModelCapability(
            model_id="glion_wayfarer_world_dock_b261",
            tier="lightweight",
            metabolic_cost=0.18,
            max_context=8192,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def dock_community_world(
        self,
        compiled_world: CompiledCommunityWorld,
        anchor_regions: Sequence[str] = ("wayfarer_coastal_lagoon", "subterranean_crystal_cavern"),
        initial_stock: float = 6.0,
    ) -> bool:
        """Verify and dock a signed community-coded world onto Wayfarer Island's portal mesh."""
        if not self.assembler.verify_signed_world(compiled_world):
            self.dock_rejections += 1
            return False

        region_id = f"community_world:{compiled_world.world_id}"
        self.regions[region_id] = "community_built_world"
        self.docked_worlds[region_id] = compiled_world
        self.world_stocks[region_id] = float(initial_stock)
        self.world_ticks[region_id] = 0

        if region_id not in self.portal_world.adj:
            self.portal_world.adj[region_id] = []

        for idx, anchor in enumerate(anchor_regions):
            if anchor not in self.portal_world.adj:
                continue
            pid = f"P_DOCK_{compiled_world.world_id.upper()}_{idx}"
            if pid not in self.portal_world.portals:
                self.portal_world.portals[pid] = PortalGateway(
                    portal_id=pid,
                    region_a=anchor,
                    region_b=region_id,
                )
                self.portal_world.adj[anchor].append((region_id, pid))
                self.portal_world.adj[region_id].append((anchor, pid))
                self.portal_world.adj[anchor].sort()
                self.portal_world.adj[region_id].sort()
        return True

    def all_pairs_reachability(self) -> float:
        """BFS all-pairs reachability across all Wayfarer, Cave, Geometry & Docked Community regions."""
        rlist = sorted(self.regions.keys())
        total = len(rlist) * len(rlist)
        reachable = 0
        for ra in rlist:
            q: deque[str] = deque([ra])
            seen: Set[str] = {ra}
            while q:
                cur = q.popleft()
                for nxt, pid in self.portal_world.adj.get(cur, ()):
                    if self.portal_world.portals[pid].active and nxt not in seen:
                        seen.add(nxt)
                        q.append(nxt)
            reachable += len(seen)
        return reachable / float(max(1, total))

    def register_inhabitant(
        self,
        organism_id: str,
        coder_role: str,
        home_region: str = "wayfarer_surface_canopy",
        shelter_level: int = 2,
        is_rogue: bool = False,
    ) -> WorldInhabitant:
        inh = WorldInhabitant(
            organism_id=organism_id,
            coder_role=coder_role,
            home_region=home_region,
            current_region=home_region,
            shelter_level=int(shelter_level),
            is_rogue=bool(is_rogue),
        )
        self.inhabitants[organism_id] = inh
        return inh

    def enter_docked_world(self, organism_id: str, world_id: str) -> bool:
        """Move an organism through Wayfarer portals into the docked community world via its handshake."""
        inh = self.inhabitants[organism_id]
        region_id = f"community_world:{world_id}"
        if region_id not in self.docked_worlds:
            return False

        world = self.docked_worlds[region_id]
        origin_tag = self.regions.get(inh.current_region, "unknown")
        # Normalize crystal cave sub-tags to "crystal_cave" for the portal_dock Micro-Brick
        if origin_tag.startswith("crystal_cave"):
            origin_tag = "crystal_cave"

        # Execute the community's own compiled `portal_dock` Micro-Brick!
        tick_out = world.run_tick(
            tick=self.world_ticks[region_id],
            tide_amp=1.0,
            base_temp=22.0,
            stock=self.world_stocks[region_id],
            cap=10.0,
            energy=inh.energy,
            storm=0.0,
            shelter=inh.shelter_level,
            world_tag=origin_tag,
            is_rogue=inh.is_rogue,
        )
        docked_ok = bool(tick_out[0])
        if inh.is_rogue:
            self.rogue_attempts += 1
            if not docked_ok:
                self.rogue_blocks += 1
            return False
        if not docked_ok:
            return False

        inh.current_region = region_id
        return True

    def step_habitation_tick(self, world_id: str, storm_intensity: float = 0.85, base_temp: float = 23.0) -> None:
        """Run one live simulation tick inside the community-coded world for all current inhabitants."""
        region_id = f"community_world:{world_id}"
        world = self.docked_worlds[region_id]
        tick = self.world_ticks[region_id]
        stock = self.world_stocks[region_id]

        residents = [
            inh for _, inh in sorted(self.inhabitants.items())
            if inh.current_region == region_id and not inh.is_rogue and inh.alive
        ]
        if not residents:
            self.world_ticks[region_id] = tick + 1
            return

        # Execute the community's compiled physics for each resident
        for inh in residents:
            out = world.run_tick(
                tick=tick,
                tide_amp=1.0,
                base_temp=base_temp,
                stock=stock,
                cap=10.0,
                energy=inh.energy,
                storm=storm_intensity,
                shelter=inh.shelter_level,
                world_tag="wayfarer_island",
                is_rogue=False,
            )
            _, _, _, next_stock, next_energy, is_safe = out
            inh.ticks_inhabited += 1
            if float(next_energy) <= 0.05:
                stock = float(next_stock)
                inh.energy = float(next_energy)
                inh.alive = False
                continue
            # Sustainable foraging: harvest a small fraction of renewable surplus
            harvest = min(0.28, max(0.0, (float(next_stock) - 2.0) * 0.08))
            stock = max(1.0, float(next_stock) - harvest)
            inh.energy = min(2.0, float(next_energy) + harvest)
            inh.foraged_total += harvest
            if bool(is_safe):
                inh.ticks_safe += 1

        self.world_stocks[region_id] = stock
        self.world_ticks[region_id] = tick + 1

    def step_undocked_barren_tick(self, storm_intensity: float = 0.85) -> None:
        """Baseline: organisms stranded on storm-struck barren shore without community shelter/ecology."""
        for _, inh in sorted(self.inhabitants.items()):
            if inh.is_rogue or not inh.alive:
                continue
            inh.energy = max(0.0, inh.energy - 0.30 * storm_intensity)
            inh.ticks_inhabited += 1
            if inh.energy >= 0.40:
                inh.ticks_safe += 1
            if inh.energy <= 0.05:
                inh.alive = False

    def return_all_home(self, world_id: str) -> bool:
        """Verify all surviving inhabitants can traverse back out of their world to Wayfarer Island."""
        region_id = f"community_world:{world_id}"
        ok = True
        for _, inh in sorted(self.inhabitants.items()):
            if inh.is_rogue or not inh.alive:
                continue
            if inh.current_region == region_id:
                route = self.portal_world.find_portal_route(region_id, inh.home_region)
                if route is None:
                    ok = False
                else:
                    inh.current_region = inh.home_region
        return ok

    def inspect_habitation(self, world_id: str, roundtrip_home_ok: bool = True) -> HabitationReport:
        region_id = f"community_world:{world_id}"
        docked = region_id in self.docked_worlds
        honest = [inh for inh in self.inhabitants.values() if not inh.is_rogue]
        alive = sum(1 for inh in honest if inh.alive)
        surv = alive / float(max(1, len(honest)))
        safe_rate = sum(
            inh.ticks_safe / float(max(1, inh.ticks_inhabited)) for inh in honest
        ) / float(max(1, len(honest)))
        mean_e = sum(inh.energy for inh in honest) / float(max(1, len(honest)))
        stock = self.world_stocks.get(region_id, 0.0)
        q_rate = self.rogue_blocks / float(max(1, self.rogue_attempts)) if self.rogue_attempts > 0 else 1.0

        fit = 0.40 * surv + 0.30 * safe_rate + 0.30 * min(1.0, mean_e / 1.2)
        return HabitationReport(
            world_id=world_id,
            docked=docked,
            total_regions=len(self.regions),
            all_pairs_reachability=self.all_pairs_reachability(),
            inhabitants_alive=alive,
            inhabitants_total=len(honest),
            survival_rate=surv,
            mean_safe_tick_rate=safe_rate,
            final_resource_stock=stock,
            mean_final_energy=mean_e,
            habitation_fitness=fit,
            rogue_blocked_rate=q_rate,
            roundtrip_home_ok=roundtrip_home_ok,
        )

    def compact_metrics(self) -> Dict[str, Any]:
        honest = [inh for inh in self.inhabitants.values() if not inh.is_rogue]
        alive = sum(1 for inh in honest if inh.alive)
        return {
            "regions": len(self.regions),
            "docked": len(self.docked_worlds),
            "dock_rej": self.dock_rejections,
            "alive": f"{alive}/{len(honest)}",
            "rogue_blk": self.rogue_blocks,
            "reach": round(self.all_pairs_reachability(), 4),
        }

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        m = self.compact_metrics()
        return ModelOutput(
            payload=(
                f"WAYFARER_DOCK[regions={m['regions']}|docked={m['docked']}|"
                f"alive={m['alive']}|rogue_blk={m['rogue_blk']}|reach={m['reach']:.2f}]"
            ),
            confidence=0.98,
            latency_ms=0.11,
            metadata=m,
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "seed": self.seed,
            "regions": dict(sorted(self.regions.items())),
            "world_stocks": dict(sorted(self.world_stocks.items())),
            "world_ticks": dict(sorted(self.world_ticks.items())),
            "inhabitants": [inh.snapshot() for _, inh in sorted(self.inhabitants.items())],
            "dock_rejections": self.dock_rejections,
            "rogue_attempts": self.rogue_attempts,
            "rogue_blocks": self.rogue_blocks,
            "rng_state": repr(self.rng.getstate()),
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.seed = int(snap["seed"])
        self.regions = dict(snap["regions"])
        self.world_stocks = {k: float(v) for k, v in snap["world_stocks"].items()}
        self.world_ticks = {k: int(v) for k, v in snap["world_ticks"].items()}
        self.inhabitants = {
            item["organism_id"]: WorldInhabitant(**item) for item in snap["inhabitants"]
        }
        self.dock_rejections = int(snap["dock_rejections"])
        self.rogue_attempts = int(snap["rogue_attempts"])
        self.rogue_blocks = int(snap["rogue_blocks"])
        self.rng.setstate(ast.literal_eval(snap["rng_state"]))


def build_glion_wayfarer_world_dock(
    seed: int = 7,
    name: str = "Glion[Wayfarer-WorldDockingAndHabitation]",
) -> Tuple[GlionShell, WayfarerWorldDock]:
    """Wrap `WayfarerWorldDock` inside the universal outer `GlionShell` safety membrane."""
    dock = WayfarerWorldDock(seed=seed)
    shell = GlionShell(dock)
    shell.canonical_name = name
    return shell, dock
