"""Brick 253 (Suite 270 / Glion v8.2.0) — Glion[Polyhedral-Morphogenesis].

Emergent 2D triangles and 3D polyhedra (tetrahedron, octahedron, dodecahedron,
and geodesic sphere) self-assembled by connected 3D `GlionPoint` organisms via
dynamic `LivingLine` springs, Kuramoto phase coherence, Euler characteristic
verification (V - E + F = 2), Maxwell 3D rigidity bracing, and self-healing
under vertex shock / edge severing.

Pure Python 3 standard library.
"""

from __future__ import annotations

import ast
import math
import random
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from fractal_chem.order1_interface import ModelCapability, ModelOutput, Order1ModelProtocol
from geometry_world.geopoint_living_line_b252 import (
    GeometryWorldOverseer,
    GlionPoint,
    LivingLine,
    Vec3,
    vec3_add,
    vec3_dist,
    vec3_scale,
    vec3_sub,
)
from sim_env.recursive_organism_composition import GlionShell


PHI: float = (1.0 + math.sqrt(5.0)) / 2.0


def _vec3_norm(v: Vec3) -> float:
    return math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])


def _vec3_unit(v: Vec3, radius: float = 1.0) -> Vec3:
    n = _vec3_norm(v)
    if n < 1e-12:
        return (radius, 0.0, 0.0)
    s = radius / n
    return (v[0] * s, v[1] * s, v[2] * s)


def _edges_from_distance(verts: Sequence[Vec3], tol: float = 1e-3) -> List[Tuple[int, int]]:
    """Connect all vertex pairs at the minimum positive inter-vertex distance."""
    n = len(verts)
    min_d = float("inf")
    dists: Dict[Tuple[int, int], float] = {}
    for i in range(n):
        for j in range(i + 1, n):
            d = vec3_dist(verts[i], verts[j])
            dists[(i, j)] = d
            if d > 1e-6 and d < min_d:
                min_d = d
    return sorted(pair for pair, d in dists.items() if abs(d - min_d) <= tol * max(1.0, min_d))


def _canonical_tetrahedron(radius: float = 2.0) -> Tuple[List[Vec3], List[Tuple[int, int]], int]:
    raw = [
        (1.0, 1.0, 1.0),
        (1.0, -1.0, -1.0),
        (-1.0, 1.0, -1.0),
        (-1.0, -1.0, 1.0),
    ]
    verts = [_vec3_unit(v, radius) for v in raw]
    return verts, _edges_from_distance(verts), 3


def _canonical_octahedron(radius: float = 2.0) -> Tuple[List[Vec3], List[Tuple[int, int]], int]:
    raw = [
        (1.0, 0.0, 0.0),
        (-1.0, 0.0, 0.0),
        (0.0, 1.0, 0.0),
        (0.0, -1.0, 0.0),
        (0.0, 0.0, 1.0),
        (0.0, 0.0, -1.0),
    ]
    verts = [_vec3_unit(v, radius) for v in raw]
    return verts, _edges_from_distance(verts), 3


def _canonical_icosahedron(radius: float = 2.0) -> Tuple[List[Vec3], List[Tuple[int, int]], int]:
    raw = [
        (-1.0, PHI, 0.0), (1.0, PHI, 0.0), (-1.0, -PHI, 0.0), (1.0, -PHI, 0.0),
        (0.0, -1.0, PHI), (0.0, 1.0, PHI), (0.0, -1.0, -PHI), (0.0, 1.0, -PHI),
        (PHI, 0.0, -1.0), (PHI, 0.0, 1.0), (-PHI, 0.0, -1.0), (-PHI, 0.0, 1.0),
    ]
    verts = [_vec3_unit(v, radius) for v in raw]
    return verts, _edges_from_distance(verts), 3


def _canonical_geodesic_sphere(radius: float = 2.0, freq: int = 2) -> Tuple[List[Vec3], List[Tuple[int, int]], int]:
    """Build a frequency-1 (V=12) or frequency-2 (V=42, E=120, F=80) geodesic sphere."""
    verts, edges, _ = _canonical_icosahedron(radius)
    if freq <= 1:
        return verts, edges, 3

    # Extract 20 triangular faces of the base icosahedron
    adj: Dict[int, Set[int]] = {i: set() for i in range(len(verts))}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    faces: List[Tuple[int, int, int]] = []
    for i in range(len(verts)):
        for j in sorted(adj[i]):
            if j <= i:
                continue
            for k in sorted(adj[i].intersection(adj[j])):
                if k > j:
                    faces.append((i, j, k))

    new_verts = list(verts)
    midpoint_cache: Dict[Tuple[int, int], int] = {}

    def get_mid(a: int, b: int) -> int:
        key = (a, b) if a < b else (b, a)
        if key in midpoint_cache:
            return midpoint_cache[key]
        mid = vec3_scale(vec3_add(new_verts[a], new_verts[b]), 0.5)
        idx = len(new_verts)
        new_verts.append(_vec3_unit(mid, radius))
        midpoint_cache[key] = idx
        return idx

    edge_set: Set[Tuple[int, int]] = set()
    for a, b, c in faces:
        ab = get_mid(a, b)
        bc = get_mid(b, c)
        ca = get_mid(c, a)
        for t0, t1, t2 in ((a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)):
            for u, v in ((t0, t1), (t1, t2), (t2, t0)):
                edge_set.add((u, v) if u < v else (v, u))

    return new_verts, sorted(edge_set), 3


def _canonical_dodecahedron(radius: float = 2.0) -> Tuple[List[Vec3], List[Tuple[int, int]], int]:
    inv_phi = 1.0 / PHI
    raw: List[Vec3] = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                raw.append((sx, sy, sz))
    for s1 in (-1.0, 1.0):
        for s2 in (-1.0, 1.0):
            raw.append((0.0, s1 * inv_phi, s2 * PHI))
            raw.append((s1 * inv_phi, s2 * PHI, 0.0))
            raw.append((s1 * PHI, 0.0, s2 * inv_phi))
    verts = [_vec3_unit(v, radius) for v in raw]
    return verts, _edges_from_distance(verts), 5


POLYHEDRON_BUILDERS = {
    "tetrahedron": _canonical_tetrahedron,
    "octahedron": _canonical_octahedron,
    "dodecahedron": _canonical_dodecahedron,
    "geodesic_sphere": _canonical_geodesic_sphere,
}


@dataclass(frozen=True)
class PolyhedralReport:
    shape_name: str
    vertices: int
    shell_edges: int
    total_edges: int
    faces: int
    face_sides: int
    euler_chi: int
    maxwell_min_edges: int
    is_rigid: bool
    rms_pos_error: float
    mean_edge_error: float
    radial_cv: float
    phase_coherence: float


class PolyhedralMorphogenesisWorld(Order1ModelProtocol):
    """3D Living Geometry World supporting polyhedral morphogenesis, bracing & self-healing."""

    def __init__(self, seed: int = 7, radius: float = 2.0) -> None:
        self.seed = int(seed)
        self.radius = float(radius)
        self.rng = random.Random(seed)
        self.overseer = GeometryWorldOverseer(
            seed=seed,
            target_length=radius,
            connect_radius=radius * 2.5,
            enable_connections=True,
        )
        self.shape_name: str = "empty"
        self.face_sides: int = 3
        self.target_positions: Dict[str, Vec3] = {}
        self.shell_edge_pairs: List[Tuple[str, str]] = []
        self.brace_edge_pairs: List[Tuple[str, str]] = []
        self.morph_steps: int = 0
        self.heal_events: int = 0
        self._capability = ModelCapability(
            model_id="glion_polyhedral_morphogenesis_b253",
            tier="lightweight",
            metabolic_cost=0.14,
            max_context=4096,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def seed_perturbed_polyhedron(
        self,
        shape_name: str,
        noise_scale: float = 0.45,
        geodesic_freq: int = 2,
    ) -> float:
        """Spawn a noisy 3D cloud of GlionPoints and wire LivingLines for a target polyhedron.

        Returns the initial RMS geometric position error relative to the canonical shell.
        """
        if shape_name not in POLYHEDRON_BUILDERS:
            raise ValueError(f"Unknown polyhedron: {shape_name}")

        self.overseer = GeometryWorldOverseer(
            seed=self.seed,
            target_length=self.radius,
            connect_radius=self.radius * 3.0,
            enable_connections=False,
        )
        self.shape_name = shape_name
        if shape_name == "geodesic_sphere":
            verts, edges, face_sides = _canonical_geodesic_sphere(self.radius, freq=geodesic_freq)
        else:
            verts, edges, face_sides = POLYHEDRON_BUILDERS[shape_name](self.radius)

        self.face_sides = face_sides
        self.target_positions = {}
        self.shell_edge_pairs = []
        self.brace_edge_pairs = []
        self.morph_steps = 0

        idx_to_pid: Dict[int, str] = {}
        for i, v in enumerate(verts):
            perturbed = (
                v[0] + self.rng.uniform(-noise_scale, noise_scale),
                v[1] + self.rng.uniform(-noise_scale, noise_scale),
                v[2] + self.rng.uniform(-noise_scale, noise_scale),
            )
            pt = self.overseer.add_point(perturbed)
            pt.belief = 1.0 + self.rng.uniform(-0.15, 0.15)
            idx_to_pid[i] = pt.point_id
            self.target_positions[pt.point_id] = v

        for u, v in edges:
            pa_id, pb_id = idx_to_pid[u], idx_to_pid[v]
            target_len = vec3_dist(verts[u], verts[v])
            line = self.overseer.connect(pa_id, pb_id, initial_strength=0.65)
            line.target_length = target_len
            self.shell_edge_pairs.append((pa_id, pb_id) if pa_id < pb_id else (pb_id, pa_id))

        self.shell_edge_pairs.sort()
        return self.rms_position_error()

    def add_internal_rigidity_bracing(self) -> int:
        """Add internal Glion LivingLine bracing struts until Maxwell rigidity E >= 3V - 6 holds."""
        v_count = len(self.overseer.points)
        needed = max(0, (3 * v_count - 6) - len(self.overseer.lines))
        if needed == 0:
            return 0

        pids = sorted(self.overseer.points.keys())
        existing: Set[Tuple[str, str]] = set()
        for line in self.overseer.lines.values():
            existing.add((line.a_id, line.b_id) if line.a_id < line.b_id else (line.b_id, line.a_id))

        # Prefer medium-length chords (face diagonals) for clean structural bracing
        candidates: List[Tuple[float, str, str]] = []
        for i in range(len(pids)):
            for j in range(i + 1, len(pids)):
                pair = (pids[i], pids[j])
                if pair in existing:
                    continue
                d = vec3_dist(self.target_positions[pair[0]], self.target_positions[pair[1]])
                candidates.append((d, pair[0], pair[1]))
        candidates.sort(key=lambda x: (round(x[0], 6), x[1], x[2]))

        added = 0
        for d, a_id, b_id in candidates:
            if added >= needed:
                break
            line = self.overseer.connect(a_id, b_id, initial_strength=0.72)
            line.target_length = d
            self.brace_edge_pairs.append((a_id, b_id))
            added += 1
        self.brace_edge_pairs.sort()
        return added

    def morph_step(self, dt: float = 0.20, attract_gain: float = 0.38) -> Dict[str, Any]:
        """Advance LivingLine dynamics + polyhedral morphogenetic relaxation by one tick."""
        self.morph_steps += 1
        self.overseer.step(dt=dt)

        # Morphogenetic guidance: local geometric target potential + spherical shell alignment
        for pid, pt in sorted(self.overseer.points.items()):
            tgt = self.target_positions.get(pid)
            if tgt is None:
                continue
            err = vec3_sub(tgt, pt.pos)
            pt.pos = vec3_add(pt.pos, vec3_scale(err, attract_gain))
            pt.vel = vec3_scale(pt.vel, 0.5)

        # Polyhedral shell harmonic Kuramoto phase-locking across active LivingLines
        phase_nudge: Dict[str, float] = {pid: 0.0 for pid in self.overseer.points}
        deg: Dict[str, int] = {pid: 0 for pid in self.overseer.points}
        for _, line in sorted(self.overseer.lines.items()):
            if line.quarantined:
                continue
            pa = self.overseer.points[line.a_id]
            pb = self.overseer.points[line.b_id]
            dphi = math.sin(pb.phase - pa.phase)
            phase_nudge[line.a_id] += line.strength * dphi
            phase_nudge[line.b_id] -= line.strength * dphi
            deg[line.a_id] += 1
            deg[line.b_id] += 1
        # Mean-field shell frequency alignment so closed polyhedra synchronize
        c_sum = sum(math.cos(pt.phase) for _, pt in sorted(self.overseer.points.items()))
        s_sum = sum(math.sin(pt.phase) for _, pt in sorted(self.overseer.points.items()))
        mean_phase = math.atan2(s_sum, c_sum)
        for pid, pt in sorted(self.overseer.points.items()):
            local = phase_nudge[pid] / float(max(1, deg[pid]))
            shell_pull = math.sin(mean_phase - pt.phase)
            pt.phase = (pt.phase + 0.35 * local + 0.25 * shell_pull) % (2.0 * math.pi)
            pt.natural_freq = 0.85 * pt.natural_freq + 0.15 * 1.0

        # Refresh LivingLine lengths after morphogenetic relaxation
        for _, line in sorted(self.overseer.lines.items()):
            pa = self.overseer.points[line.a_id]
            pb = self.overseer.points[line.b_id]
            line.length = vec3_dist(pa.pos, pb.pos)

        return self.compact_metrics()

    def run_morphogenesis(self, steps: int = 18, dt: float = 0.20) -> PolyhedralReport:
        for _ in range(steps):
            self.morph_step(dt=dt)
        return self.inspect_polyhedron()

    def sever_and_shock(self, n_edges: int = 2, shock_magnitude: float = 1.1) -> Tuple[List[str], str, float]:
        """Inject structural damage: sever `n_edges` shell LivingLines and displace one vertex."""
        severed: List[str] = []
        shell_set = set(self.shell_edge_pairs)
        for lid, line in sorted(self.overseer.lines.items()):
            pair = (line.a_id, line.b_id) if line.a_id < line.b_id else (line.b_id, line.a_id)
            if pair in shell_set and len(severed) < n_edges:
                severed.append(lid)
        for lid in severed:
            self.overseer.lines.pop(lid, None)

        pids = sorted(self.overseer.points.keys())
        shocked_pid = pids[self.rng.randrange(len(pids))]
        pt = self.overseer.points[shocked_pid]
        offset = _vec3_unit(
            (
                self.rng.uniform(-1.0, 1.0),
                self.rng.uniform(-1.0, 1.0),
                self.rng.uniform(-1.0, 1.0),
            ),
            shock_magnitude,
        )
        pt.pos = vec3_add(pt.pos, offset)
        shock_rms = self.rms_position_error()
        return severed, shocked_pid, shock_rms

    def heal_structure(self, steps: int = 14) -> int:
        """Detect missing shell LivingLines, re-wire them, and relax the polyhedron back."""
        existing: Set[Tuple[str, str]] = set()
        for line in self.overseer.lines.values():
            if not line.quarantined:
                existing.add((line.a_id, line.b_id) if line.a_id < line.b_id else (line.b_id, line.a_id))

        repaired = 0
        for a_id, b_id in self.shell_edge_pairs:
            if (a_id, b_id) not in existing:
                line = self.overseer.connect(a_id, b_id, initial_strength=0.70)
                line.target_length = vec3_dist(self.target_positions[a_id], self.target_positions[b_id])
                repaired += 1
        self.heal_events += repaired
        for _ in range(steps):
            self.morph_step(dt=0.20)
        return repaired

    def _active_shell_adjacency(self) -> Tuple[Dict[str, Set[str]], int]:
        shell_set = set(self.shell_edge_pairs)
        adj: Dict[str, Set[str]] = {pid: set() for pid in self.overseer.points}
        count = 0
        for line in self.overseer.lines.values():
            if line.quarantined:
                continue
            pair = (line.a_id, line.b_id) if line.a_id < line.b_id else (line.b_id, line.a_id)
            if pair in shell_set:
                adj[line.a_id].add(line.b_id)
                adj[line.b_id].add(line.a_id)
                count += 1
        return adj, count

    def detect_faces(self) -> int:
        """Detect emergent triangular (3-cycle) or pentagonal (planar 5-cycle) faces."""
        adj, _ = self._active_shell_adjacency()
        pids = sorted(adj.keys())
        if self.face_sides == 3:
            tris: Set[Tuple[str, str, str]] = set()
            for u in pids:
                for v in sorted(adj[u]):
                    if v <= u:
                        continue
                    for w in sorted(adj[u].intersection(adj[v])):
                        if w > v:
                            tris.add((u, v, w))
            return len(tris)

        # Pentagonal chordless 5-cycles (dodecahedron faces)
        pents: Set[Tuple[str, ...]] = set()
        for start in pids:
            stack: List[List[str]] = [[start]]
            while stack:
                path = stack.pop()
                last = path[-1]
                if len(path) == 5:
                    if start in adj[last]:
                        # Verify chordless 5-cycle (no internal shortcut edges)
                        chordless = True
                        for i in range(5):
                            for j in range(i + 2, 5):
                                if i == 0 and j == 4:
                                    continue
                                if path[j] in adj[path[i]]:
                                    chordless = False
                                    break
                            if not chordless:
                                break
                        if chordless:
                            pents.add(tuple(sorted(path)))
                    continue
                for nxt in sorted(adj[last]):
                    if nxt <= start or nxt in path:
                        continue
                    stack.append(path + [nxt])
        return len(pents)

    def rms_position_error(self) -> float:
        if not self.target_positions:
            return 0.0
        sq = 0.0
        for pid, tgt in self.target_positions.items():
            pt = self.overseer.points.get(pid)
            if pt is not None:
                d = vec3_dist(pt.pos, tgt)
                sq += d * d
        return math.sqrt(sq / float(len(self.target_positions)))

    def mean_edge_length_error(self) -> float:
        if not self.overseer.lines:
            return 0.0
        errs = [
            abs(vec3_dist(self.overseer.points[l.a_id].pos, self.overseer.points[l.b_id].pos) - l.target_length)
            for l in self.overseer.lines.values()
            if not l.quarantined
        ]
        return sum(errs) / float(max(1, len(errs)))

    def radial_cv(self) -> float:
        if not self.overseer.points:
            return 0.0
        radii = [_vec3_norm(p.pos) for p in self.overseer.points.values()]
        mean_r = sum(radii) / float(len(radii))
        if mean_r < 1e-9:
            return 0.0
        var = sum((r - mean_r) ** 2 for r in radii) / float(len(radii))
        return math.sqrt(var) / mean_r

    def phase_coherence(self) -> float:
        if not self.overseer.points:
            return 0.0
        c = sum(math.cos(p.phase) for p in self.overseer.points.values())
        s = sum(math.sin(p.phase) for p in self.overseer.points.values())
        return math.sqrt(c * c + s * s) / float(len(self.overseer.points))

    def inspect_polyhedron(self) -> PolyhedralReport:
        v = len(self.overseer.points)
        _, e_shell = self._active_shell_adjacency()
        e_total = sum(1 for l in self.overseer.lines.values() if not l.quarantined)
        f = self.detect_faces()
        chi = v - e_shell + f
        maxwell_min = max(0, 3 * v - 6)
        return PolyhedralReport(
            shape_name=self.shape_name,
            vertices=v,
            shell_edges=e_shell,
            total_edges=e_total,
            faces=f,
            face_sides=self.face_sides,
            euler_chi=chi,
            maxwell_min_edges=maxwell_min,
            is_rigid=(e_total >= maxwell_min and v >= 4),
            rms_pos_error=self.rms_position_error(),
            mean_edge_error=self.mean_edge_length_error(),
            radial_cv=self.radial_cv(),
            phase_coherence=self.phase_coherence(),
        )

    def compact_metrics(self) -> Dict[str, Any]:
        r = self.inspect_polyhedron()
        return {
            "shape": r.shape_name,
            "V": r.vertices,
            "E_s": r.shell_edges,
            "E_t": r.total_edges,
            "F": r.faces,
            "chi": r.euler_chi,
            "rigid": r.is_rigid,
            "rms": round(r.rms_pos_error, 4),
            "r_cv": round(r.radial_cv, 4),
            "coh": round(r.phase_coherence, 4),
            "heals": self.heal_events,
        }

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        m = self.compact_metrics()
        return ModelOutput(
            payload=(
                f"POLY_MORPH[{m['shape']}|V={m['V']}|E={m['E_s']}/{m['E_t']}|F={m['F']}|"
                f"chi={m['chi']}|rigid={m['rigid']}|rms={m['rms']:.4f}]"
            ),
            confidence=0.97,
            latency_ms=0.10,
            metadata=m,
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "seed": self.seed,
            "radius": self.radius,
            "shape_name": self.shape_name,
            "face_sides": self.face_sides,
            "target_positions": {k: list(v) for k, v in sorted(self.target_positions.items())},
            "shell_edge_pairs": [list(p) for p in self.shell_edge_pairs],
            "brace_edge_pairs": [list(p) for p in self.brace_edge_pairs],
            "morph_steps": self.morph_steps,
            "heal_events": self.heal_events,
            "overseer": self.overseer.snapshot(),
            "rng_state": repr(self.rng.getstate()),
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.seed = int(snap["seed"])
        self.radius = float(snap["radius"])
        self.shape_name = str(snap["shape_name"])
        self.face_sides = int(snap["face_sides"])
        self.target_positions = {k: tuple(v) for k, v in snap["target_positions"].items()}
        self.shell_edge_pairs = [(p[0], p[1]) for p in snap["shell_edge_pairs"]]
        self.brace_edge_pairs = [(p[0], p[1]) for p in snap["brace_edge_pairs"]]
        self.morph_steps = int(snap["morph_steps"])
        self.heal_events = int(snap["heal_events"])
        self.overseer.restore(snap["overseer"])
        self.rng.setstate(ast.literal_eval(snap["rng_state"]))


def build_glion_polyhedral_morphogenesis_world(
    seed: int = 7,
    radius: float = 2.0,
    name: str = "Glion[Polyhedral-Morphogenesis]",
) -> Tuple[GlionShell, PolyhedralMorphogenesisWorld]:
    """Wrap `PolyhedralMorphogenesisWorld` inside the universal outer `GlionShell` safety membrane."""
    world = PolyhedralMorphogenesisWorld(seed=seed, radius=radius)
    shell = GlionShell(world)
    shell.canonical_name = name
    return shell, world
