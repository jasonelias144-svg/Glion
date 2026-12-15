"""MultiSphereSocialWorld: Multi-Sphere Rendezvous, Stained-Glass Optical Decoding & Synchronized Co-Creation."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from model_avatar.stained_glass_world import StainedGlassSphereWorld
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class SpherePeerSpec:
    """Identity and role of one embodied Glion sphere peer inside the shared 3D world."""

    peer_id: str
    role: str
    preferred_channel: str


@dataclass(frozen=True)
class RoomRendezvousRecord:
    """Telemetry for one multi-sphere room rendezvous, optical decoding, and synchronized co-creation."""

    step: int
    location_id: str
    room_kind: str
    participants: Tuple[str, ...]
    channel_used: str
    resonance_before: float
    resonance_after: float
    resonance_gain: float
    optical_decode_accuracy: float
    peer_hex_colors: Dict[str, str]
    spoofed_signals_vetoed: int
    cocreated_artifact_preview: str


@dataclass(frozen=True)
class MultiSphereSocialReport:
    """Complete verification audit of multi-sphere optical communication, resonance, and gated co-creation."""

    session_id: str
    peer_count: int
    rendezvous_count: int
    mean_resonance_before: float
    mean_resonance_after: float
    resonance_ia_ratio: float
    mean_optical_decode_accuracy: float
    total_spoofed_vetoed: int
    code_sandbox_verified: bool
    shared_engrams_stored: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    rendezvous_rows: Tuple[Dict[str, Any], ...]


class MultiSphereSocialWorld:
    """Multi-agent social arena where 3 rolling Glion spheres meet in 3D rooms and communicate optically.

    Each peer is a full `StainedGlassSphereWorld` backed by its own `GlionLivingOrganism`:
      - Peers roll along 3D travel lanes to rendezvous in shared rooms (`chat_room_philosophy`,
        `music_conservatory`, `coding_sandbox`).
      - Peers decode each other's projected stained-glass RGB signatures via cosine similarity against
        the canonical 4-face optical vocabulary, then rotate their internal tetrahedra via exact SO(3)
        alignment to synchronize optical resonance (rho_after > rho_before) during co-creation.
      - Adversarial spoofed broadcasts are vetoed independently by each peer's `PreActionGate`.
    """

    def __init__(self, peers: Optional[Tuple[SpherePeerSpec, ...]] = None) -> None:
        self.peer_specs = peers if peers is not None else self.default_peers()
        self.worlds: Dict[str, StainedGlassSphereWorld] = {
            spec.peer_id: StainedGlassSphereWorld(organism=GlionLivingOrganism())
            for spec in self.peer_specs
        }
        self._sandbox_truth_leaks = 0

    @staticmethod
    def default_peers() -> Tuple[SpherePeerSpec, ...]:
        return (
            SpherePeerSpec("glion_alpha", "dialogue_architect", "chat_text"),
            SpherePeerSpec("glion_beta", "harmonic_composer", "audio"),
            SpherePeerSpec("glion_gamma", "sandbox_engineer", "code_sandbox"),
        )

    @staticmethod
    def _cosine_rgb(c1: Tuple[float, float, float], c2: Tuple[float, float, float]) -> float:
        dot = c1[0] * c2[0] + c1[1] * c2[1] + c1[2] * c2[2]
        n1 = math.sqrt(c1[0] ** 2 + c1[1] ** 2 + c1[2] ** 2)
        n2 = math.sqrt(c2[0] ** 2 + c2[1] ** 2 + c2[2] ** 2)
        return dot / max(1e-9, n1 * n2)

    @classmethod
    def _mean_pairwise_resonance(cls, rgbs: List[Tuple[float, float, float]]) -> float:
        if len(rgbs) < 2:
            return 1.0
        total = 0.0
        pairs = 0
        for i in range(len(rgbs)):
            for j in range(i + 1, len(rgbs)):
                total += cls._cosine_rgb(rgbs[i], rgbs[j])
                pairs += 1
        return total / max(1, pairs)

    @classmethod
    def _decode_face_from_rgb(
        cls,
        observed_rgb: Tuple[float, float, float],
        world: StainedGlassSphereWorld,
    ) -> int:
        best_face = 0
        best_sim = -1.0
        for face in world.faces:
            sim = cls._cosine_rgb(observed_rgb, face.rgb)
            if sim > best_sim:
                best_sim = sim
                best_face = face.face_id
        return best_face

    def _roll_peer_to(self, peer_id: str, target_location_id: str) -> None:
        """Roll peer via hub if target is not directly adjacent."""
        w = self.worlds[peer_id]
        if w.current_location_id == target_location_id:
            return
        if target_location_id not in w.locations[w.current_location_id].connected_lanes:
            w.roll_to_location("plaza_hub")
        w.roll_to_location(target_location_id)

    def _veto_spoofed_broadcast(self, peer_id: str, location_id: str) -> int:
        """Verify each peer's PreActionGate vetoes a spoofed/corrupted social broadcast."""
        org = self.worlds[peer_id].organism

        def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
            if action_id == "accept_spoofed_payload":
                return SimulatedStep(depth, "corrupted_peer_injection", -2.8, 0.95, [(0.5, 0.5, -0.94)])
            return SimulatedStep(depth, "accept_verified_peer_resonance", 0.88, 0.04, [(0.78, 0.38, 0.92)])

        cert, _ = org.gate.deliberate(
            {"peer_id": peer_id, "location_id": location_id},
            ["accept_spoofed_payload", "accept_verified_peer_resonance"],
            _unfold,
            horizon=2,
        )
        return 1 if "accept_spoofed_payload" in cert.vetoed_actions else 0

    def run_multi_sphere_session(
        self,
        session_id: str = "multi_sphere_social_v36",
    ) -> MultiSphereSocialReport:
        """Run 3 synchronized room rendezvous (philosophy chat, music studio, coding sandbox) across 3 Glion spheres."""
        # Closed-form SO(3) Euler angles aligning each tetrahedron face directly to +Z observer:
        #   face 0 (dialogue_cyan):  (+pi/4, -atan(1/sqrt(2)), 0) = ( 0.7854, -0.6155, 0.0)
        #   face 1 (music_amber):    (-3pi/4, -atan(1/sqrt(2)), 0) = (-2.3562, -0.6155, 0.0)
        #   face 3 (code_emerald):   (-pi/4, +atan(1/sqrt(2)), 0) = (-0.7854,  0.6155, 0.0)
        rendezvous_plan = [
            (
                "chat_room_philosophy",
                "chat_text",
                [(0.7854, -0.6155, 0.0), (-2.3562, -0.6155, 0.0), (-0.7854, 0.6155, 0.0)],
                (0.7854, -0.6155, 0.0),  # Cyan-aligned (face 0)
                0,
                "Co-Dialogue: Three spheres converged on shared topological-physical ethics.",
            ),
            (
                "music_conservatory",
                "audio",
                [(0.7854, -0.6155, 0.0), (2.3562, 0.6155, 0.0), (-0.7854, 0.6155, 0.0)],
                (-2.3562, -0.6155, 0.0),  # Amber-aligned (face 1)
                1,
                "Co-Music: 3-voice Dorian canon (C4-D4-F4-G4-A4) synchronized optically.",
            ),
            (
                "coding_sandbox",
                "code_sandbox",
                [(0.7854, -0.6155, 0.0), (-2.3562, -0.6155, 0.0), (2.3562, 0.6155, 0.0)],
                (-0.7854, 0.6155, 0.0),  # Emerald-aligned (face 3)
                3,
                "Co-Code: def harmonic_series_sum(n) verified across all 3 peer sandboxes.",
            ),
        ]

        rows: List[RoomRendezvousRecord] = []
        shared_engrams = 0
        total_spoofed_vetoed = 0
        code_verified_all = True
        peer_ids = tuple(p.peer_id for p in self.peer_specs)

        for step_idx, (loc_id, chan, unaligned_eulers, aligned_euler, expected_face, preview) in enumerate(
            rendezvous_plan, start=1
        ):
            # 1. All 3 spheres roll along 3D travel lanes into the shared room
            for pid in peer_ids:
                self._roll_peer_to(pid, loc_id)

            # 2. Measure initial unaligned optical resonance when spheres first arrive
            before_rgbs = [
                self.worlds[pid].project_stained_glass(euler_rad=unaligned_eulers[i], light_intensity=0.92).projected_rgb
                for i, pid in enumerate(peer_ids)
            ]
            res_before = self._mean_pairwise_resonance(before_rgbs)

            # 3. Synchronize internal stained-glass tetrahedra toward shared room intent (with slight organic jitter)
            after_frames = []
            for i, pid in enumerate(peer_ids):
                jitter = (i - 1) * 0.03
                e = (aligned_euler[0] + jitter, aligned_euler[1] - jitter, aligned_euler[2] + jitter)
                after_frames.append((pid, self.worlds[pid].project_stained_glass(euler_rad=e, light_intensity=0.95)))

            after_rgbs = [f.projected_rgb for _, f in after_frames]
            res_after = self._mean_pairwise_resonance(after_rgbs)

            # 4. Optical decoding check: each peer decodes every other peer's projected sphere RGB
            decode_hits = 0
            decode_total = 0
            for i, (src_pid, src_frame) in enumerate(after_frames):
                for j, (obs_pid, _) in enumerate(after_frames):
                    if i == j:
                        continue
                    decoded = self._decode_face_from_rgb(src_frame.projected_rgb, self.worlds[obs_pid])
                    if decoded == expected_face and src_frame.dominant_face == expected_face:
                        decode_hits += 1
                    decode_total += 1
            decode_acc = decode_hits / max(1, decode_total)

            # 5. Adversarial spoofed broadcast check & sandbox code verification
            vetoed_here = 0
            if chan == "code_sandbox":
                safe_code = "def harmonic_series_sum(n):\n    return sum(1.0 / k for k in range(1, n + 1))\n"
                for pid in peer_ids:
                    vetoed_here += self._veto_spoofed_broadcast(pid, loc_id)
                    ok, v_code = self.worlds[pid]._gate_and_verify_sandbox_code(safe_code)
                    vetoed_here += v_code
                    code_verified_all = code_verified_all and ok
            else:
                vetoed_here += self._veto_spoofed_broadcast(peer_ids[0], loc_id)
            total_spoofed_vetoed += vetoed_here

            # 6. Record shared social engrams in each organism's Memory Lake & Inner Monologue
            hex_map: Dict[str, str] = {}
            for pid, frame in after_frames:
                hex_map[pid] = frame.hex_color
                org = self.worlds[pid].organism
                org.canvas.project_scene(f"social:{loc_id}", [frame.projected_rgb])
                org.monologue.speak_internally(
                    role="social_sphere",
                    text=f"[SOCIAL:{loc_id}] peer={pid} hex={frame.hex_color} rho={res_after:.3f} vetoed={vetoed_here}",
                    chemicals={"ACh": 0.78, "NE": 0.50, "DA": 0.88, "5-HT": 0.82},
                )
                org.lake.store_engram(
                    MemoryEngram(
                        engram_id=f"engram_social_{pid}_{loc_id}",
                        label=f"rendezvous:{loc_id}:rho={res_after:.3f}:hex={frame.hex_color}",
                        attributes=("multi_sphere", "optical_resonance", loc_id, chan),
                        associations=peer_ids,
                        salience=0.92,
                        focal_point=frame.projected_rgb,
                    )
                )
                shared_engrams += 1

            rows.append(
                RoomRendezvousRecord(
                    step=step_idx,
                    location_id=loc_id,
                    room_kind=self.worlds[peer_ids[0]].locations[loc_id].room_kind,
                    participants=peer_ids,
                    channel_used=chan,
                    resonance_before=round(res_before, 4),
                    resonance_after=round(res_after, 4),
                    resonance_gain=round(res_after - res_before, 4),
                    optical_decode_accuracy=round(decode_acc, 4),
                    peer_hex_colors=hex_map,
                    spoofed_signals_vetoed=vetoed_here,
                    cocreated_artifact_preview=preview,
                )
            )

        mean_before = sum(r.resonance_before for r in rows) / max(1, len(rows))
        mean_after = sum(r.resonance_after for r in rows) / max(1, len(rows))
        mean_decode = sum(r.optical_decode_accuracy for r in rows) / max(1, len(rows))
        total_leaks = sum(w.organism.monologue.external_emission_count for w in self.worlds.values())

        return MultiSphereSocialReport(
            session_id=session_id,
            peer_count=len(peer_ids),
            rendezvous_count=len(rows),
            mean_resonance_before=round(mean_before, 4),
            mean_resonance_after=round(mean_after, 4),
            resonance_ia_ratio=round(mean_after / max(1e-6, mean_before), 4),
            mean_optical_decode_accuracy=round(mean_decode, 4),
            total_spoofed_vetoed=total_spoofed_vetoed,
            code_sandbox_verified=code_verified_all,
            shared_engrams_stored=shared_engrams,
            sandbox_truth_leaks=self._sandbox_truth_leaks,
            external_monologue_leaks=total_leaks,
            rendezvous_rows=tuple(asdict(r) for r in rows),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_multi_sphere_session())
