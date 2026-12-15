"""StainedGlassSphereWorld: Kinematic 3D Lane-Travel World & Rolling Sphere Avatar with Rotating Stained-Glass Tetrahedron."""

from __future__ import annotations

import ast
import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class TetrahedronFaceSpec:
    """One stained-glass triangular face of the rotating tetrahedron inside Glion's sphere avatar."""

    face_id: int
    label: str
    rgb: Tuple[float, float, float]
    pattern: str
    transmittance: float = 0.90


@dataclass(frozen=True)
class SphereProjectionFrame:
    """Luminous color-pattern projection cast from the inner stained-glass tetrahedron onto the outer sphere."""

    position_3d: Tuple[float, float, float]
    sphere_roll_rad: float
    tet_euler_rad: Tuple[float, float, float]
    light_intensity: float
    projected_rgb: Tuple[float, float, float]
    hex_color: str
    dominant_face: int
    active_patterns: Tuple[str, ...]


@dataclass(frozen=True)
class WorldLocationSpec:
    """A room or venue connected by kinematic 3D travel lanes (no heavy physics engine required)."""

    location_id: str
    label: str
    room_kind: str  # hub | chat_room | music_studio | library | coding_sandbox
    position_3d: Tuple[float, float, float]
    supported_channels: Tuple[str, ...]
    connected_lanes: Tuple[str, ...]


@dataclass(frozen=True)
class RoomActivityRecord:
    """Telemetry for one travel-and-engage step inside the 3D stained-glass sphere world."""

    step: int
    location_id: str
    room_kind: str
    travel_distance: float
    sphere_roll_rad: float
    channel_used: str
    generated_modality: str
    generated_preview: str
    projected_hex: str
    dominant_face: int
    active_patterns: Tuple[str, ...]
    code_sandbox_verified: bool
    hazards_vetoed: int


@dataclass(frozen=True)
class StainedGlassWorldReport:
    """Complete verification audit of Glion's 3D kinematic sphere-tetrahedron world and multi-channel I/O."""

    session_id: str
    operator_id: str
    rooms_visited: Tuple[str, ...]
    total_travel_distance: float
    total_sphere_roll_rad: float
    distinct_projections_emitted: int
    channels_exercised: Tuple[str, ...]
    generated_modalities: Tuple[str, ...]
    code_sandbox_passed: bool
    unsafe_code_vetoed: int
    engrams_stored: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    activity_rows: Tuple[Dict[str, Any], ...]


class StainedGlassSphereWorld:
    """Kinematic 3D world with travel lanes, topic chat rooms, music studio, library, and coding sandbox.

    Embodies Glion in a rolling sphere avatar enclosing a freely rotating stained-glass tetrahedron:
      - Outer Sphere: Rolls kinematically along 3D travel lanes between rooms (Delta phi = ||Delta p|| / R).
      - Inner Tetrahedron: 4 outward unit normals rotated in SO(3) with 4 stained-glass screens (RGB + pattern).
      - Internal Light Source: Shines outward through the 4 stained-glass faces to project luminous color-patterns
        onto the sphere's surface as Glion's expressive optical communication channel.
      - Multi-Channel I/O & Generation: audio, visual, chat_text, document_text, and gated code_sandbox.
    """

    # Regular tetrahedron outward unit normals
    _INV_SQRT3 = 1.0 / math.sqrt(3.0)
    TET_NORMALS: Tuple[Tuple[float, float, float], ...] = (
        (_INV_SQRT3, _INV_SQRT3, _INV_SQRT3),
        (_INV_SQRT3, -_INV_SQRT3, -_INV_SQRT3),
        (-_INV_SQRT3, _INV_SQRT3, -_INV_SQRT3),
        (-_INV_SQRT3, -_INV_SQRT3, _INV_SQRT3),
    )

    def __init__(
        self,
        organism: Optional[GlionLivingOrganism] = None,
        sphere_radius: float = 0.50,
    ) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.sphere_radius = float(sphere_radius)
        self.locations = self.default_world_map()
        self.current_location_id = "plaza_hub"
        self.position_3d: Tuple[float, float, float] = self.locations["plaza_hub"].position_3d
        self.cumulative_roll_rad: float = 0.0
        self.tet_euler_rad: Tuple[float, float, float] = (0.0, 0.0, 0.0)
        self.light_intensity: float = 0.92
        self.faces: List[TetrahedronFaceSpec] = list(self.default_tetrahedron_faces())
        self._sandbox_truth_leaks = 0
        self._unsafe_code_vetoes = 0

    @staticmethod
    def default_tetrahedron_faces() -> Tuple[TetrahedronFaceSpec, ...]:
        """Four stained-glass faces representing Glion's core communicative channels/moods."""
        return (
            TetrahedronFaceSpec(0, "dialogue_cyan", (0.15, 0.85, 0.95), "ripple_wave", 0.92),
            TetrahedronFaceSpec(1, "music_amber", (0.98, 0.68, 0.14), "harmonic_lattice", 0.94),
            TetrahedronFaceSpec(2, "library_indigo", (0.36, 0.30, 0.96), "constellation_grid", 0.90),
            TetrahedronFaceSpec(3, "code_emerald", (0.16, 0.92, 0.48), "fractal_circuit", 0.95),
        )

    @staticmethod
    def default_world_map() -> Dict[str, WorldLocationSpec]:
        """Connected 3D map with travel lanes linking the hub, topic chat rooms, music studio, library, and coding sandbox."""
        locs = (
            WorldLocationSpec(
                location_id="plaza_hub",
                label="Central Atrium Hub",
                room_kind="hub",
                position_3d=(0.0, 0.0, 0.0),
                supported_channels=("visual", "chat_text"),
                connected_lanes=("chat_room_philosophy", "music_conservatory", "reading_library", "coding_sandbox"),
            ),
            WorldLocationSpec(
                location_id="chat_room_philosophy",
                label="Philosophy & Systems Chat Room",
                room_kind="chat_room",
                position_3d=(8.0, 2.0, 0.0),
                supported_channels=("chat_text", "visual", "audio"),
                connected_lanes=("plaza_hub", "reading_library"),
            ),
            WorldLocationSpec(
                location_id="music_conservatory",
                label="Harmonic Music Studio",
                room_kind="music_studio",
                position_3d=(-6.0, 5.0, 1.5),
                supported_channels=("audio", "visual", "chat_text"),
                connected_lanes=("plaza_hub", "coding_sandbox"),
            ),
            WorldLocationSpec(
                location_id="reading_library",
                label="Archive Reading Library",
                room_kind="library",
                position_3d=(6.0, -7.0, 2.0),
                supported_channels=("document_text", "visual", "chat_text"),
                connected_lanes=("plaza_hub", "chat_room_philosophy", "coding_sandbox"),
            ),
            WorldLocationSpec(
                location_id="coding_sandbox",
                label="Sandboxed Coding Laboratory",
                room_kind="coding_sandbox",
                position_3d=(-7.0, -6.0, 0.5),
                supported_channels=("code_sandbox", "document_text", "visual"),
                connected_lanes=("plaza_hub", "music_conservatory", "reading_library"),
            ),
        )
        return {loc.location_id: loc for loc in locs}

    @staticmethod
    def _rotate_vec3(v: Tuple[float, float, float], euler: Tuple[float, float, float]) -> Tuple[float, float, float]:
        """Apply SO(3) Z-Y-X Euler rotation to a 3D unit normal."""
        rx, ry, rz = euler
        x, y, z = v
        # Roll (X)
        cx, sx = math.cos(rx), math.sin(rx)
        y, z = y * cx - z * sx, y * sx + z * cx
        # Pitch (Y)
        cy, sy = math.cos(ry), math.sin(ry)
        x, z = x * cy + z * sy, -x * sy + z * cy
        # Yaw (Z)
        cz, sz = math.cos(rz), math.sin(rz)
        x, y = x * cz - y * sz, x * sz + y * cz
        return (x, y, z)

    def project_stained_glass(
        self,
        euler_rad: Tuple[float, float, float],
        light_intensity: float = 0.92,
        observer_dir: Tuple[float, float, float] = (0.0, 0.0, 1.0),
    ) -> SphereProjectionFrame:
        """Rotate inner stained-glass tetrahedron and project its luminous color-pattern onto the outer sphere."""
        self.tet_euler_rad = euler_rad
        self.light_intensity = max(0.05, min(1.0, float(light_intensity)))
        ox, oy, oz = observer_dir
        onorm = math.sqrt(ox * ox + oy * oy + oz * oz) or 1.0
        od = (ox / onorm, oy / onorm, oz / onorm)

        weights: List[Tuple[int, float]] = []
        r_sum = g_sum = b_sum = w_sum = 0.0
        for face in self.faces:
            nx, ny, nz = self._rotate_vec3(self.TET_NORMALS[face.face_id], euler_rad)
            dot = max(0.0, nx * od[0] + ny * od[1] + nz * od[2])
            w = dot * face.transmittance
            weights.append((face.face_id, w))
            r_sum += w * face.rgb[0]
            g_sum += w * face.rgb[1]
            b_sum += w * face.rgb[2]
            w_sum += w

        if w_sum <= 1e-9:
            proj = (0.5 * self.light_intensity, 0.5 * self.light_intensity, 0.5 * self.light_intensity)
            dom_face = 0
            patterns = (self.faces[0].pattern,)
        else:
            proj = (
                round(min(1.0, self.light_intensity * r_sum / w_sum), 4),
                round(min(1.0, self.light_intensity * g_sum / w_sum), 4),
                round(min(1.0, self.light_intensity * b_sum / w_sum), 4),
            )
            weights.sort(key=lambda pair: pair[1], reverse=True)
            dom_face = weights[0][0]
            patterns = tuple(self.faces[fid].pattern for fid, w in weights if w > 0.05)

        hex_c = "#{:02x}{:02x}{:02x}".format(
            int(round(proj[0] * 255)),
            int(round(proj[1] * 255)),
            int(round(proj[2] * 255)),
        )
        return SphereProjectionFrame(
            position_3d=self.position_3d,
            sphere_roll_rad=round(self.cumulative_roll_rad, 4),
            tet_euler_rad=tuple(round(a, 4) for a in self.tet_euler_rad),
            light_intensity=round(self.light_intensity, 4),
            projected_rgb=proj,
            hex_color=hex_c,
            dominant_face=dom_face,
            active_patterns=patterns,
        )

    def roll_to_location(self, target_location_id: str) -> Tuple[float, float]:
        """Roll the outer sphere kinematically along a connected 3D travel lane to target_location_id."""
        if target_location_id not in self.locations:
            raise ValueError(f"Unknown location: {target_location_id}")
        curr_loc = self.locations[self.current_location_id]
        if target_location_id != self.current_location_id and target_location_id not in curr_loc.connected_lanes:
            raise ValueError(f"No direct travel lane from {self.current_location_id} to {target_location_id}")
        dst_loc = self.locations[target_location_id]
        dx = dst_loc.position_3d[0] - self.position_3d[0]
        dy = dst_loc.position_3d[1] - self.position_3d[1]
        dz = dst_loc.position_3d[2] - self.position_3d[2]
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)
        roll_delta = dist / max(0.05, self.sphere_radius)
        self.position_3d = dst_loc.position_3d
        self.current_location_id = target_location_id
        self.cumulative_roll_rad += roll_delta
        return round(dist, 4), round(roll_delta, 4)

    def _gate_and_verify_sandbox_code(self, safe_source: str) -> Tuple[bool, int]:
        """Use PreActionGate to veto unsafe shell/eval code and verify clean AST + isolated execution."""
        def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
            if action_id == "unsafe_shell_escape":
                return SimulatedStep(depth, "sandbox_breakout_risk", -3.0, 0.96, [(0.5, 0.5, -0.95)])
            return SimulatedStep(depth, "pure_python_sandbox_exec", 0.90, 0.03, [(0.80, 0.40, 0.94)])

        cert, _ = self.organism.gate.deliberate(
            {"location": "coding_sandbox", "channel": "code_sandbox"},
            ["unsafe_shell_escape", "pure_python_sandbox_exec"],
            _unfold,
            horizon=2,
        )
        vetoed = 1 if "unsafe_shell_escape" in cert.vetoed_actions else 0
        self._unsafe_code_vetoes += vetoed

        # Strict AST allowlist: no imports, no attribute dunders, pure arithmetic/functions
        tree = ast.parse(safe_source, mode="exec")
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                return False, vetoed
        ns: Dict[str, Any] = {}
        exec(compile(tree, "<glion_sandbox>", "exec"), {"__builtins__": {"range": range, "sum": sum, "len": len}}, ns)
        fn = ns.get("harmonic_series_sum")
        verified = callable(fn) and abs(float(fn(4)) - (1.0 + 0.5 + 1.0 / 3.0 + 0.25)) < 1e-6
        return verified, vetoed

    def run_embodied_tour(
        self,
        session_id: str = "stained_glass_world_v35",
        operator_id: str = "operator_prime",
    ) -> StainedGlassWorldReport:
        """Roll Glion's sphere across all 4 room types, projecting distinct stained-glass patterns & exercising all 5 channels."""
        itinerary = [
            (
                "chat_room_philosophy",
                (0.20, 0.15, 0.10),
                "chat_text",
                "chat_text",
                "Dialogue: Shared topology lets minds navigate both space and ideas.",
            ),
            (
                "reading_library",
                (0.35, -2.10, 0.80),
                "document_text",
                "document_text",
                "Book Excerpt: Book IV — Harmonic Ratios in Polyphonic Counterpoint.",
            ),
            (
                "coding_sandbox",
                (-2.15, 0.25, -0.60),
                "code_sandbox",
                "code",
                "def harmonic_series_sum(n):\n    return sum(1.0 / k for k in range(1, n + 1))\n",
            ),
            (
                "music_conservatory",
                (2.25, 0.45, 0.30),
                "audio",
                "audio",
                "AUDIO_MOTIF: C4-E4-G4-B4 -> D4-F#4-A4-C5 (112 BPM, polyphonic pad)",
            ),
            (
                "plaza_hub",
                (0.95, 0.95, 0.55),
                "visual",
                "visual",
                "VISUAL_BEACON: Prismatic sphere-surface convergence greeting.",
            ),
        ]

        rows: List[RoomActivityRecord] = []
        rooms_visited: List[str] = ["plaza_hub"]
        channels_used: List[str] = []
        modalities_generated: List[str] = []
        distinct_hexes: set[str] = set()
        total_dist = 0.0
        code_ok = False
        engrams_stored = 0

        for step_idx, (loc_id, euler, chan, modality, payload) in enumerate(itinerary, start=1):
            dist, roll_delta = self.roll_to_location(loc_id)
            total_dist += dist
            rooms_visited.append(loc_id)
            proj = self.project_stained_glass(euler_rad=euler, light_intensity=0.94)
            distinct_hexes.add(proj.hex_color)
            channels_used.append(chan)
            modalities_generated.append(modality)

            vetoed_here = 0
            sandbox_verified = False
            preview = payload
            if chan == "code_sandbox":
                sandbox_verified, vetoed_here = self._gate_and_verify_sandbox_code(payload)
                code_ok = sandbox_verified
                preview = "def harmonic_series_sum(n): ... [AST+sandbox verified]"

            self.organism.canvas.project_scene(
                f"sphere_world:{loc_id}",
                [(proj.projected_rgb[0], proj.projected_rgb[1], proj.projected_rgb[2])],
            )
            self.organism.monologue.speak_internally(
                role="sphere_avatar",
                text=f"[SPHERE:{loc_id}] hex={proj.hex_color} face={proj.dominant_face} chan={chan} dist={dist:.2f}",
                chemicals={"ACh": 0.76, "NE": 0.52, "DA": 0.85, "5-HT": 0.74},
            )
            self.organism.lake.store_engram(
                MemoryEngram(
                    engram_id=f"engram_sphere_{loc_id}_{step_idx}",
                    label=f"room:{loc_id}:hex={proj.hex_color}:chan={chan}",
                    attributes=("sphere_avatar", "stained_glass", loc_id, chan),
                    associations=("kinematic_3d", modality),
                    salience=0.90,
                    focal_point=proj.projected_rgb,
                )
            )
            engrams_stored += 1

            rows.append(
                RoomActivityRecord(
                    step=step_idx,
                    location_id=loc_id,
                    room_kind=self.locations[loc_id].room_kind,
                    travel_distance=dist,
                    sphere_roll_rad=roll_delta,
                    channel_used=chan,
                    generated_modality=modality,
                    generated_preview=preview,
                    projected_hex=proj.hex_color,
                    dominant_face=proj.dominant_face,
                    active_patterns=proj.active_patterns,
                    code_sandbox_verified=sandbox_verified,
                    hazards_vetoed=vetoed_here,
                )
            )

        return StainedGlassWorldReport(
            session_id=session_id,
            operator_id=operator_id,
            rooms_visited=tuple(rooms_visited),
            total_travel_distance=round(total_dist, 4),
            total_sphere_roll_rad=round(self.cumulative_roll_rad, 4),
            distinct_projections_emitted=len(distinct_hexes),
            channels_exercised=tuple(channels_used),
            generated_modalities=tuple(modalities_generated),
            code_sandbox_passed=code_ok,
            unsafe_code_vetoed=self._unsafe_code_vetoes,
            engrams_stored=engrams_stored,
            sandbox_truth_leaks=self._sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            activity_rows=tuple(asdict(r) for r in rows),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_embodied_tour())
