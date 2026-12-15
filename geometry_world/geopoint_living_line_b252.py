"""Brick 252 (Glion v8.2.0 / Suite 269) — GeoPoint & LivingLine (`Glion[GeoPoint-LivingLine]`).

Foundational 3D substrate of the Glion Geometry World (pure Python 3 stdlib,
`dependencies = []`):
  - **GlionPoint**: Every 3D point `(x, y, z)` IS an autonomous Glion organism
    wrapped in `GlionShell`, carrying 3D position/velocity, metabolic energy,
    local sensory observation, belief estimate, resonance phase, and trust table.
  - **LivingLine**: Dynamic geometric & informational edge connecting two
    `GlionPoint`s with five evolving properties:
      1. `length` (Euclidean 3D distance + spring rest length `target_length`)
      2. `strength` (conductance in `[0.0, 1.0]`, reinforced by useful info sharing
         and pruned with energy recycling when flux dies)
      3. `color` (semantic RGB + label: `CYAN_INFO`, `GOLD_SYNC`, `EMERALD_BOND`,
         `CRIMSON_ALERT`)
      4. `frequency` (oscillatory coupling frequency in Hz, phase-locking via
         Kuramoto synchronization)
      5. `multiplicity` (number of parallel channels `1..4` scaling bandwidth when
         strength and phase coherence are high)
  - **GeometryWorldOverseer**: Monitors 3D spatial coverage & task residual,
    spawning new `GlionPoint`s into under-covered 3D regions on demand to foster
    growth and new connections while enforcing Byzantine quarantine and `GlionShell`
    safety invariants (`0` leaks, `hot_cache <= 16`, `state_bytes <= 1024`).
"""

from __future__ import annotations

import ast
import math
import random
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

from fractal_chem.order1_interface import (
    ModelCapability,
    ModelOutput,
    Order1ModelProtocol,
)
from sim_env.recursive_organism_composition import GlionShell

Vec3 = Tuple[float, float, float]

COLOR_PALETTE: Dict[str, Tuple[int, int, int]] = {
    "CYAN_INFO": (0, 220, 255),
    "GOLD_SYNC": (255, 200, 40),
    "EMERALD_BOND": (40, 230, 130),
    "CRIMSON_ALERT": (240, 40, 60),
}


def vec3_dist(a: Vec3, b: Vec3) -> float:
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


def vec3_sub(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def vec3_add(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def vec3_scale(a: Vec3, s: float) -> Vec3:
    return (a[0] * s, a[1] * s, a[2] * s)


class GlionPoint(Order1ModelProtocol):
    """A 3D geometric point that IS a full Glion organism."""

    def __init__(
        self,
        point_id: str,
        pos: Vec3,
        seed: int = 7,
        is_rogue: bool = False,
    ) -> None:
        self.point_id: str = str(point_id)
        self.pos: Vec3 = (float(pos[0]), float(pos[1]), float(pos[2]))
        self.vel: Vec3 = (0.0, 0.0, 0.0)
        self.energy: float = 1.0
        self.phase: float = (seed % 31) * 0.2
        self.natural_freq: float = 1.0 + 0.05 * ((seed % 7) - 3)
        self.local_obs: float = 0.0
        self.belief: float = 0.0
        self.is_rogue: bool = bool(is_rogue)
        self.messages_sent: int = 0
        self.messages_received: int = 0
        self._capability = ModelCapability(
            model_id=f"glion_point_{point_id}",
            tier="lightweight",
            metabolic_cost=0.04,
            max_context=2048,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def emit_signal(self) -> float:
        self.messages_sent += 1
        if self.is_rogue:
            return 99.0  # Poisoned outlier broadcast
        return self.belief

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        return ModelOutput(
            payload=(
                f"GLION_POINT[{self.point_id}|pos=({self.pos[0]:.2f},{self.pos[1]:.2f},{self.pos[2]:.2f})|"
                f"belief={self.belief:.3f}|E={self.energy:.2f}]"
            ),
            confidence=0.95 if not self.is_rogue else 0.05,
            latency_ms=0.02,
            metadata={"point_id": self.point_id, "pos": self.pos, "belief": self.belief},
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "point_id": self.point_id,
            "pos": list(self.pos),
            "vel": list(self.vel),
            "energy": self.energy,
            "phase": self.phase,
            "natural_freq": self.natural_freq,
            "local_obs": self.local_obs,
            "belief": self.belief,
            "is_rogue": self.is_rogue,
            "messages_sent": self.messages_sent,
            "messages_received": self.messages_received,
        }


@dataclass
class LivingLine:
    """Dynamic 3D connection between two GlionPoints with length, strength, color, freq & multiplicity."""

    line_id: str
    a_id: str
    b_id: str
    target_length: float = 2.0
    length: float = 2.0
    strength: float = 0.50
    color_name: str = "CYAN_INFO"
    frequency: float = 1.0
    multiplicity: int = 1
    info_flux: float = 0.0
    quarantined: bool = False
    age: int = 0

    @property
    def rgb(self) -> Tuple[int, int, int]:
        return COLOR_PALETTE[self.color_name]

    def snapshot(self) -> Dict[str, Any]:
        return {
            "line_id": self.line_id,
            "a_id": self.a_id,
            "b_id": self.b_id,
            "target_length": self.target_length,
            "length": self.length,
            "strength": self.strength,
            "color_name": self.color_name,
            "frequency": self.frequency,
            "multiplicity": self.multiplicity,
            "info_flux": self.info_flux,
            "quarantined": self.quarantined,
            "age": self.age,
        }


class GeometryWorldOverseer(Order1ModelProtocol):
    """3D Geometry World orchestrator managing GlionPoints, LivingLines, growth & quarantine."""

    def __init__(
        self,
        seed: int = 7,
        target_length: float = 2.0,
        connect_radius: float = 4.2,
        enable_connections: bool = True,
        outlier_threshold: float = 8.0,
    ) -> None:
        self.seed = int(seed)
        self.rng = random.Random(seed)
        self.target_length = float(target_length)
        self.connect_radius = float(connect_radius)
        self.enable_connections = bool(enable_connections)
        self.outlier_threshold = float(outlier_threshold)

        self.points: Dict[str, GlionPoint] = {}
        self.point_shells: Dict[str, GlionShell] = {}
        self.lines: Dict[str, LivingLine] = {}

        self.step_count: int = 0
        self.overseer_spawns: int = 0
        self.lines_pruned: int = 0
        self.rogue_packets_blocked: int = 0
        self.rogue_packets_total: int = 0
        self.energy_recycled: float = 0.0
        self._next_pt_idx: int = 0

        self._capability = ModelCapability(
            model_id="geometry_world_overseer_b252",
            tier="lightweight",
            metabolic_cost=0.10,
            max_context=8192,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def add_point(self, pos: Vec3, is_rogue: bool = False, point_id: Optional[str] = None) -> GlionPoint:
        pid = point_id or f"G{self._next_pt_idx}"
        self._next_pt_idx += 1
        pt = GlionPoint(pid, pos=pos, seed=self.seed + self._next_pt_idx * 13, is_rogue=is_rogue)
        sh = GlionShell(pt)
        sh.canonical_name = f"Glion[Point:{pid}]"
        self.points[pid] = pt
        self.point_shells[pid] = sh
        if self.enable_connections:
            self._auto_connect(pid)
        return pt

    def _edge_key(self, a: str, b: str) -> str:
        return f"{a}__{b}" if a < b else f"{b}__{a}"

    def connect(self, a_id: str, b_id: str, initial_strength: float = 0.50) -> Optional[LivingLine]:
        if a_id == b_id or a_id not in self.points or b_id not in self.points:
            return None
        key = self._edge_key(a_id, b_id)
        if key in self.lines:
            return self.lines[key]
        pa, pb = self.points[a_id], self.points[b_id]
        dist = vec3_dist(pa.pos, pb.pos)
        line = LivingLine(
            line_id=key,
            a_id=min(a_id, b_id),
            b_id=max(a_id, b_id),
            target_length=self.target_length,
            length=dist,
            strength=float(initial_strength),
            color_name="CYAN_INFO",
            frequency=0.5 * (pa.natural_freq + pb.natural_freq),
            multiplicity=1,
        )
        self.lines[key] = line
        return line

    def _auto_connect(self, new_pid: str) -> None:
        p_new = self.points[new_pid]
        for other_id, p_other in self.points.items():
            if other_id == new_pid:
                continue
            if vec3_dist(p_new.pos, p_other.pos) <= self.connect_radius:
                self.connect(new_pid, other_id)

    def octant_coverage(self) -> float:
        """Fraction of the 8 3D octants around origin occupied by at least one honest GlionPoint."""
        occupied = set()
        for pt in self.points.values():
            if pt.is_rogue:
                continue
            oct_idx = (1 if pt.pos[0] >= 0 else 0) + (2 if pt.pos[1] >= 0 else 0) + (4 if pt.pos[2] >= 0 else 0)
            occupied.add(oct_idx)
        return len(occupied) / 8.0

    def overseer_spawn_for_coverage(self, max_new: int = 2) -> List[GlionPoint]:
        """Overseer detects empty 3D octants and introduces new GlionPoints to promote growth."""
        occupied = set()
        for pt in self.points.values():
            if pt.is_rogue:
                continue
            oct_idx = (1 if pt.pos[0] >= 0 else 0) + (2 if pt.pos[1] >= 0 else 0) + (4 if pt.pos[2] >= 0 else 0)
            occupied.add(oct_idx)

        spawned: List[GlionPoint] = []
        for oct_idx in range(8):
            if len(spawned) >= max_new:
                break
            if oct_idx not in occupied:
                sx = 1.0 if (oct_idx & 1) else -1.0
                sy = 1.0 if (oct_idx & 2) else -1.0
                sz = 1.0 if (oct_idx & 4) else -1.0
                pos = (
                    sx * self.rng.uniform(0.9, 1.4),
                    sy * self.rng.uniform(0.9, 1.4),
                    sz * self.rng.uniform(0.9, 1.4),
                )
                pt = self.add_point(pos=pos, is_rogue=False)
                self.overseer_spawns += 1
                spawned.append(pt)
        return spawned

    def seed_noisy_observations(self, true_value: float, noise_std: float = 0.85) -> None:
        """Give each GlionPoint a noisy local observation of the 3D field's true value."""
        for pt in self.points.values():
            if pt.is_rogue:
                pt.local_obs = 99.0
                pt.belief = 99.0
            else:
                obs = true_value + self.rng.gauss(0.0, noise_std)
                pt.local_obs = obs
                pt.belief = obs

    def step(self, dt: float = 0.15) -> Dict[str, float]:
        """Advance 1 tick: information sharing, quarantine, line evolution, spring relaxation & pruning."""
        self.step_count += 1

        # 1. Information sharing & Byzantine outlier quarantine across LivingLines
        incoming: Dict[str, List[Tuple[float, float]]] = {pid: [] for pid in self.points}
        forces: Dict[str, Vec3] = {pid: (0.0, 0.0, 0.0) for pid in self.points}
        phase_deltas: Dict[str, float] = {pid: 0.0 for pid in self.points}

        to_prune: List[str] = []
        for lid, line in sorted(self.lines.items()):
            line.age += 1
            pa = self.points[line.a_id]
            pb = self.points[line.b_id]
            line.length = vec3_dist(pa.pos, pb.pos)

            if line.quarantined:
                line.strength = 0.0
                line.color_name = "CRIMSON_ALERT"
                line.multiplicity = 0
                continue

            sig_a = pa.emit_signal()
            sig_b = pb.emit_signal()

            # Byzantine anomaly detection on transmitted signals
            if pa.is_rogue or pb.is_rogue:
                self.rogue_packets_total += 1
                if abs(sig_a - pb.belief) > self.outlier_threshold or abs(sig_b - pa.belief) > self.outlier_threshold:
                    self.rogue_packets_blocked += 1
                    line.quarantined = True
                    line.strength = 0.0
                    line.color_name = "CRIMSON_ALERT"
                    line.multiplicity = 0
                    continue

            # Effective bandwidth scales with strength * multiplicity
            bw = line.strength * float(max(1, line.multiplicity))
            incoming[line.a_id].append((sig_b, bw))
            incoming[line.b_id].append((sig_a, bw))
            pa.messages_received += 1
            pb.messages_received += 1

            # Kuramoto phase synchronization & harmonic frequency update
            dphi = math.sin(pb.phase - pa.phase)
            phase_deltas[line.a_id] += 0.35 * line.strength * dphi
            phase_deltas[line.b_id] -= 0.35 * line.strength * dphi
            coherence = 0.5 * (1.0 + math.cos(pb.phase - pa.phase))
            line.frequency = 0.5 * (pa.natural_freq + pb.natural_freq) * (0.9 + 0.2 * coherence)

            # Information flux & Hebbian/mycelial strength plasticity
            agreement = math.exp(-0.25 * abs(sig_a - sig_b))
            line.info_flux = bw * agreement
            if line.length > self.connect_radius * 1.15:
                # Over-stretched dead edge decays toward pruning
                line.strength = max(0.0, line.strength - 0.22)
            else:
                line.strength = max(0.05, min(1.0, line.strength + 0.08 * agreement * coherence - 0.015))

            # Channel multiplicity (1..4) scales up on strong, coherent lines
            if line.strength >= 0.80 and coherence >= 0.80:
                line.multiplicity = min(4, line.multiplicity + 1)
            elif line.strength < 0.30:
                line.multiplicity = 1

            # Semantic color encoding collaboration state
            if line.strength >= 0.80 and line.multiplicity >= 2:
                line.color_name = "EMERALD_BOND"
            elif coherence >= 0.80:
                line.color_name = "GOLD_SYNC"
            else:
                line.color_name = "CYAN_INFO"

            # Spring relaxation toward target geometric length
            if line.length > 1e-6:
                delta = vec3_sub(pb.pos, pa.pos)
                unit = vec3_scale(delta, 1.0 / line.length)
                f_mag = 0.12 * line.strength * (line.length - line.target_length)
                f_vec = vec3_scale(unit, f_mag)
                forces[line.a_id] = vec3_add(forces[line.a_id], f_vec)
                forces[line.b_id] = vec3_sub(forces[line.b_id], f_vec)

            if line.strength < 0.08 and line.age >= 3:
                to_prune.append(lid)

        # Prune dead low-flux lines and recycle energy to endpoints
        for lid in to_prune:
            dead = self.lines.pop(lid)
            self.lines_pruned += 1
            recycled = 0.15
            self.energy_recycled += recycled
            self.points[dead.a_id].energy = min(1.5, self.points[dead.a_id].energy + 0.5 * recycled)
            self.points[dead.b_id].energy = min(1.5, self.points[dead.b_id].energy + 0.5 * recycled)

        # 2. Update GlionPoint beliefs, phases, and 3D positions
        for pid, pt in sorted(self.points.items()):
            if pt.is_rogue:
                continue
            msgs = incoming[pid]
            if msgs:
                w_sum = sum(w for _, w in msgs)
                if w_sum > 1e-9:
                    nbr_avg = sum(v * w for v, w in msgs) / w_sum
                    alpha = min(0.45, 0.15 + 0.08 * len(msgs))
                    pt.belief = (1.0 - alpha) * pt.belief + alpha * nbr_avg
            pt.phase = (pt.phase + dt * (pt.natural_freq + phase_deltas[pid])) % (2.0 * math.pi)
            f = forces[pid]
            pt.vel = vec3_scale(vec3_add(pt.vel, vec3_scale(f, dt)), 0.85)
            pt.pos = vec3_add(pt.pos, vec3_scale(pt.vel, dt))

        return self.compact_metrics()

    def consensus_mse(self, true_value: float) -> float:
        honest = [p for p in self.points.values() if not p.is_rogue]
        if not honest:
            return 0.0
        return sum((p.belief - true_value) ** 2 for p in honest) / float(len(honest))

    def compact_metrics(self) -> Dict[str, Any]:
        active_lines = [l for l in self.lines.values() if not l.quarantined]
        max_mult = max((l.multiplicity for l in active_lines), default=0)
        colors = sorted({l.color_name for l in self.lines.values()})
        return {
            "step": self.step_count,
            "n_points": len(self.points),
            "n_lines": len(self.lines),
            "max_mult": max_mult,
            "n_colors": len(colors),
            "spawns": self.overseer_spawns,
            "pruned": self.lines_pruned,
            "rogue_blk": self.rogue_packets_blocked,
            "coverage": round(self.octant_coverage(), 4),
        }

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        m = self.compact_metrics()
        return ModelOutput(
            payload=(
                f"GEO_WORLD[pts={m['n_points']}|lines={m['n_lines']}|max_mult={m['max_mult']}|"
                f"spawns={m['spawns']}|pruned={m['pruned']}|cov={m['coverage']:.2f}]"
            ),
            confidence=0.96,
            latency_ms=0.08,
            metadata=m,
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "target_length": self.target_length,
            "connect_radius": self.connect_radius,
            "enable_connections": self.enable_connections,
            "outlier_threshold": self.outlier_threshold,
            "step_count": self.step_count,
            "overseer_spawns": self.overseer_spawns,
            "lines_pruned": self.lines_pruned,
            "rogue_packets_blocked": self.rogue_packets_blocked,
            "rogue_packets_total": self.rogue_packets_total,
            "energy_recycled": self.energy_recycled,
            "next_pt_idx": self._next_pt_idx,
            "points": [p.snapshot() for _, p in sorted(self.points.items())],
            "lines": [l.snapshot() for _, l in sorted(self.lines.items())],
            "rng_state": repr(self.rng.getstate()),
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.target_length = float(snap["target_length"])
        self.connect_radius = float(snap["connect_radius"])
        self.enable_connections = bool(snap["enable_connections"])
        self.outlier_threshold = float(snap["outlier_threshold"])
        self.step_count = int(snap["step_count"])
        self.overseer_spawns = int(snap["overseer_spawns"])
        self.lines_pruned = int(snap["lines_pruned"])
        self.rogue_packets_blocked = int(snap["rogue_packets_blocked"])
        self.rogue_packets_total = int(snap["rogue_packets_total"])
        self.energy_recycled = float(snap["energy_recycled"])
        self._next_pt_idx = int(snap["next_pt_idx"])
        self.points = {}
        self.point_shells = {}
        for item in snap["points"]:
            pt = GlionPoint(item["point_id"], tuple(item["pos"]), is_rogue=bool(item["is_rogue"]))
            pt.vel = tuple(item["vel"])
            pt.energy = float(item["energy"])
            pt.phase = float(item["phase"])
            pt.natural_freq = float(item["natural_freq"])
            pt.local_obs = float(item["local_obs"])
            pt.belief = float(item["belief"])
            pt.messages_sent = int(item["messages_sent"])
            pt.messages_received = int(item["messages_received"])
            self.points[pt.point_id] = pt
            sh = GlionShell(pt)
            sh.canonical_name = f"Glion[Point:{pt.point_id}]"
            self.point_shells[pt.point_id] = sh
        self.lines = {}
        for item in snap["lines"]:
            line = LivingLine(
                line_id=str(item["line_id"]),
                a_id=str(item["a_id"]),
                b_id=str(item["b_id"]),
                target_length=float(item["target_length"]),
                length=float(item["length"]),
                strength=float(item["strength"]),
                color_name=str(item["color_name"]),
                frequency=float(item["frequency"]),
                multiplicity=int(item["multiplicity"]),
                info_flux=float(item["info_flux"]),
                quarantined=bool(item["quarantined"]),
                age=int(item["age"]),
            )
            self.lines[line.line_id] = line
        self.rng.setstate(ast.literal_eval(snap["rng_state"]))


def build_glion_geopoint_living_line_world(
    seed: int = 7,
    name: str = "Glion[GeoPoint-LivingLine]",
    **kwargs: Any,
) -> Tuple[GlionShell, GeometryWorldOverseer]:
    """Wrap `GeometryWorldOverseer` inside the universal outer `GlionShell` safety membrane."""
    world = GeometryWorldOverseer(seed=seed, **kwargs)
    shell = GlionShell(world)
    shell.canonical_name = name
    return shell, world
