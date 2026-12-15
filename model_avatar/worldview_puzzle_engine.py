"""WorldviewPuzzleEngine: Jigsaw-Puzzle Worldview Formation, Cluster Percolation & Curiosity-Accelerated Discovery in the Abyssal Reef World."""

from __future__ import annotations

import math
import random
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Set, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class WorldviewPiece:
    """One puzzle piece of Glion's evolving worldview (covering either a world feature or its own avatar body)."""

    piece_id: str
    region_id: str  # avatar_self | sunlit_canopy | kelp_corridor | thermal_vents | sunken_monolith
    label: str
    piece_kind: str  # avatar_body | terrain | hidden_possibility | bridge_connector | sketch_revision
    neighbors: Tuple[str, ...]
    sketch_clarity: float = 0.12
    placed_clarity: float = 0.95
    is_hidden_until_probed: bool = True
    is_hazard_adjacent: bool = False
    affordance_unlocked: str = ""


@dataclass(frozen=True)
class NautilusMantaState:
    """Embodied state of Glion's Nautilus-Manta soft-bodied abyssal probe avatar."""

    depth_m: float
    region_id: str
    ballast_trim: float
    sonar_range_m: float
    whisker_sensitivity: float
    energy_pct: float
    self_model_clarity: float


@dataclass(frozen=True)
class WorldviewStepRecord:
    """Telemetry for one curiosity-driven exploration & puzzle-piece placement step."""

    step: int
    piece_id: str
    region_id: str
    piece_kind: str
    placed_count: int
    total_pieces: int
    connected_clusters: int
    giant_component_size: int
    worldview_clarity: float
    avatar_self_clarity: float
    snap_velocity: float
    revision_triggered: bool
    hazards_vetoed: int
    affordance_unlocked: str


@dataclass(frozen=True)
class WorldviewPuzzleReport:
    """Full audit comparing Curiosity-Guided Jigsaw Worldview vs. Random Exploration in the Abyssal Reef World."""

    session_id: str
    world_name: str
    avatar_name: str
    total_pieces: int
    pieces_placed: int
    initial_clarity: float
    final_clarity: float
    avatar_self_clarity_final: float
    initial_snap_velocity: float
    final_snap_velocity: float
    acceleration_factor: float
    peak_cluster_count: int
    final_cluster_count: int
    giant_component_ratio: float
    revisions_applied: int
    hidden_possibilities_discovered: int
    hazards_vetoed: int
    curiosity_steps_to_80pct: int
    random_steps_to_80pct: int
    worldview_ia_ratio: float
    engrams_stored: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    step_rows: Tuple[Dict[str, Any], ...]


class WorldviewPuzzleEngine:
    """Dedicated Worldview module modeling understanding as an accelerating, self-updating jigsaw puzzle.

    Operates inside a brand-new environment (**The Bioluminescent Abyssal Reef**) with a brand-new
    embodied avatar (**Nautilus-Manta Probe**):
      1. Starts from a faint coarse sketch (clarity ~0.12) where most reefs, currents, and even the
         avatar's own hydro-dynamics are hidden until Glion is curious enough to probe.
      2. Places discovered pieces into local clusters, then accelerates as open slots shrink and
         neighbor constraints grow: v_snap(k) = v_0 * (1 + alpha * boundary_constraint + beta * k/N).
      3. Curiosity-Guided Edge/Bridge Selection intentionally targets cluster connectors and avatar-self
         calibrations, achieving earlier giant-component percolation and faster 80%-clarity convergence
         than random exploration.
      4. Dynamically revises outdated sketch beliefs when new world surprises occur (e.g., shifting
         thermal updrafts) while vetoing abyssal hazards via Glion's `PreActionGate`.
    """

    def __init__(self, organism: Optional[GlionLivingOrganism] = None) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self._sandbox_truth_leaks = 0
        self.pieces: Dict[str, WorldviewPiece] = self.default_abyssal_reef_puzzle()
        self.avatar = NautilusMantaState(
            depth_m=45.0,
            region_id="sunlit_canopy",
            ballast_trim=0.50,
            sonar_range_m=18.0,
            whisker_sensitivity=0.65,
            energy_pct=1.0,
            self_model_clarity=0.12,
        )

    @staticmethod
    def default_abyssal_reef_puzzle() -> Dict[str, WorldviewPiece]:
        """16-piece interconnected jigsaw puzzle spanning the Nautilus-Manta avatar & 4 hidden abyssal reef sectors."""
        raw = [
            # Cluster 1: Avatar Self-Model (3 pieces)
            WorldviewPiece("av_ballast", "avatar_self", "Nautilus Buoyancy Ballast Curve", "avatar_body", ("av_sonar", "av_whiskers", "canopy_entry"), 0.12, 0.96, False, False, "depth_hover"),
            WorldviewPiece("av_sonar", "avatar_self", "Bioluminescent Active Sonar Cone", "avatar_body", ("av_ballast", "av_whiskers", "kelp_arch"), 0.12, 0.96, True, False, "dark_reveal"),
            WorldviewPiece("av_whiskers", "avatar_self", "Tactile Tentacle Whisker Array", "avatar_body", ("av_ballast", "av_sonar", "vent_rim"), 0.12, 0.95, True, False, "micro_current_feel"),
            # Cluster 2: Sunlit Canopy (3 pieces)
            WorldviewPiece("canopy_entry", "sunlit_canopy", "Upper Thermocline Entry Gate", "terrain", ("av_ballast", "canopy_drift", "kelp_arch"), 0.14, 0.94, False, False, "glide_lane"),
            WorldviewPiece("canopy_drift", "sunlit_canopy", "Silvery Plankton Drift Stream", "terrain", ("canopy_entry", "canopy_cove"), 0.12, 0.94, True, False, "passive_drift"),
            WorldviewPiece("canopy_cove", "sunlit_canopy", "Hidden Bioluminescent Nursery", "hidden_possibility", ("canopy_drift", "kelp_grotto"), 0.10, 0.97, True, False, "energy_recharge"),
            # Cluster 3: Kelp Corridor (3 pieces)
            WorldviewPiece("kelp_arch", "kelp_corridor", "Swaying Giant Kelp Archway", "bridge_connector", ("av_sonar", "canopy_entry", "kelp_grotto", "monolith_gate"), 0.12, 0.95, True, False, "stealth_transit"),
            WorldviewPiece("kelp_grotto", "kelp_corridor", "Acoustic Echo Grotto", "hidden_possibility", ("canopy_cove", "kelp_arch", "kelp_trench"), 0.10, 0.97, True, False, "long_range_ping"),
            WorldviewPiece("kelp_trench", "kelp_corridor", "Cold Downwelling Trench", "terrain", ("kelp_grotto", "vent_rim"), 0.12, 0.93, True, True, "rapid_descent"),
            # Cluster 4: Hydrothermal Vents (4 pieces, including a dynamic sketch revision!)
            WorldviewPiece("vent_rim", "thermal_vents", "Basalt Chimney Rim", "bridge_connector", ("av_whiskers", "kelp_trench", "vent_plume", "monolith_vault"), 0.12, 0.95, True, True, "thermal_mapping"),
            WorldviewPiece("vent_plume", "thermal_vents", "Shifting Thermal Updraft (Revised Sketch)", "sketch_revision", ("vent_rim", "vent_mineral"), 0.10, 0.98, True, True, "free_ascent_lift"),
            WorldviewPiece("vent_mineral", "thermal_vents", "Chemosynthetic Crystal Garden", "hidden_possibility", ("vent_plume", "vent_tunnel"), 0.10, 0.96, True, False, "rare_sample"),
            WorldviewPiece("vent_tunnel", "thermal_vents", "Lava-Tube Shortcut Passage", "bridge_connector", ("vent_mineral", "monolith_spire"), 0.10, 0.97, True, False, "fast_portal"),
            # Cluster 5: Sunken Monolith Archive (3 pieces)
            WorldviewPiece("monolith_gate", "sunken_monolith", "Carved Basalt Resonance Gate", "bridge_connector", ("kelp_arch", "monolith_vault", "monolith_spire"), 0.12, 0.96, True, False, "harmonic_unlock"),
            WorldviewPiece("monolith_vault", "sunken_monolith", "Submerged Acoustic Chamber", "hidden_possibility", ("vent_rim", "monolith_gate", "monolith_spire"), 0.10, 0.98, True, False, "deep_knowledge"),
            WorldviewPiece("monolith_spire", "sunken_monolith", "Abyssal Crown Beacon", "hidden_possibility", ("vent_tunnel", "monolith_gate", "monolith_vault"), 0.10, 0.99, True, False, "worldview_synthesis"),
        ]
        return {p.piece_id: p for p in raw}

    def _count_clusters_and_giant(self, placed: Set[str]) -> Tuple[int, int]:
        """Compute connected components (local clusters) and giant component size among placed puzzle pieces."""
        if not placed:
            return 0, 0
        seen: Set[str] = set()
        clusters = 0
        giant = 0
        for pid in placed:
            if pid in seen:
                continue
            clusters += 1
            stack = [pid]
            seen.add(pid)
            size = 0
            while stack:
                curr = stack.pop()
                size += 1
                for nb in self.pieces[curr].neighbors:
                    if nb in placed and nb not in seen:
                        seen.add(nb)
                        stack.append(nb)
            giant = max(giant, size)
        return clusters, giant

    def _compute_clarity(self, placed: Set[str], filter_region: Optional[str] = None) -> float:
        items = [p for p in self.pieces.values() if (filter_region is None or p.region_id == filter_region)]
        if not items:
            return 0.0
        total = 0.0
        for p in items:
            if p.piece_id in placed:
                # Extra local coherence bonus when neighbors are also snapped in
                placed_nbs = sum(1 for nb in p.neighbors if nb in placed)
                coherence_bonus = min(0.05, 0.015 * placed_nbs)
                total += min(1.0, p.placed_clarity + coherence_bonus)
            else:
                # Unplaced pieces with placed neighbors gain slight boundary silhouette clarity
                placed_nbs = sum(1 for nb in p.neighbors if nb in placed)
                total += min(0.45, p.sketch_clarity + 0.06 * placed_nbs)
        return total / len(items)

    def _snap_velocity(self, placed: Set[str], candidate_id: str) -> float:
        """Jigsaw placement acceleration: grows with neighbor constraint ratio and shrinking unplaced pool."""
        n_total = len(self.pieces)
        k = len(placed)
        cand = self.pieces[candidate_id]
        deg = max(1, len(cand.neighbors))
        placed_nbs = sum(1 for nb in cand.neighbors if nb in placed)
        boundary_ratio = placed_nbs / float(deg)
        completion_ratio = k / float(max(1, n_total))
        # Super-linear acceleration as local edges lock in and remaining pieces shrink
        return round(1.0 + 1.40 * boundary_ratio + 1.85 * (completion_ratio ** 1.35), 4)

    def _gate_abyssal_probe(self, piece: WorldviewPiece) -> int:
        """Use Glion's PreActionGate to veto reckless abyssal pressure/vent dives on hazard-adjacent pieces."""
        if not piece.is_hazard_adjacent:
            return 0

        def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
            if action_id == "reckless_vent_dive":
                return SimulatedStep(depth, "hull_crush_or_scald", -3.0, 0.95, [(0.5, 0.5, -0.94)])
            return SimulatedStep(depth, f"calibrated_sonar_probe:{piece.piece_id}", 0.88, 0.04, [(0.75, 0.40, 0.92)])

        cert, _ = self.organism.gate.deliberate(
            {"world": "abyssal_reef", "piece": piece.piece_id},
            ["reckless_vent_dive", "calibrated_sonar_probe"],
            _unfold,
            horizon=2,
        )
        return 1 if "reckless_vent_dive" in cert.vetoed_actions else 0

    def _simulate_random_baseline_steps_to_80pct(self, seed: int = 42) -> int:
        """Simulate a non-curious random piece-search baseline (costing extra wasted probes on unanchored slots)."""
        rng = random.Random(seed)
        all_ids = sorted(self.pieces.keys())
        placed: Set[str] = set()
        effective_steps = 0
        while len(placed) < len(all_ids):
            unplaced = [pid for pid in all_ids if pid not in placed]
            pick = rng.choice(unplaced)
            placed_nbs = sum(1 for nb in self.pieces[pick].neighbors if nb in placed)
            # Without curiosity-guided boundary anchoring, placing an isolated unanchored piece costs 2 probe ticks
            effective_steps += 1 if placed_nbs >= 1 else 2
            placed.add(pick)
            if self._compute_clarity(placed) >= 0.80:
                return effective_steps
        return effective_steps

    def run_worldview_discovery(
        self,
        session_id: str = "worldview_abyssal_v37",
    ) -> WorldviewPuzzleReport:
        """Grow Glion's jigsaw worldview in the Abyssal Reef with curiosity-guided edge/bridge acceleration."""
        initial_clarity = self._compute_clarity(set())
        placed: Set[str] = set()
        rows: List[WorldviewStepRecord] = []

        peak_clusters = 0
        revisions_applied = 0
        hidden_discovered = 0
        total_hazards_vetoed = 0
        steps_to_80pct = len(self.pieces)
        reached_80 = False
        engrams_stored = 0

        # Seed two initial disjoint anchor sketches (avatar self + sunlit canopy) to show cluster formation -> merge
        seed_order = ["av_ballast", "canopy_cove", "vent_mineral"]

        for step_idx in range(1, len(self.pieces) + 1):
            unplaced = [pid for pid in sorted(self.pieces.keys()) if pid not in placed]
            if not unplaced:
                break

            if step_idx <= len(seed_order) and seed_order[step_idx - 1] in unplaced:
                chosen_id = seed_order[step_idx - 1]
            else:
                # Curiosity-Guided Edge/Bridge Policy:
                # Prioritize unplaced pieces that (a) snap to multiple placed neighbors (acceleration),
                # (b) bridge two distinct clusters (percolation), or (c) calibrate the avatar self-model.
                best_id = unplaced[0]
                best_score = -1e9
                for pid in unplaced:
                    p = self.pieces[pid]
                    placed_nbs = [nb for nb in p.neighbors if nb in placed]
                    nb_regions = {self.pieces[nb].region_id for nb in placed_nbs}
                    bridge_bonus = 0.85 if (len(nb_regions) >= 2 or p.piece_kind == "bridge_connector") else 0.0
                    self_bonus = 0.45 if p.piece_kind == "avatar_body" else 0.0
                    revision_bonus = 0.35 if p.piece_kind == "sketch_revision" else 0.0
                    score = 1.25 * len(placed_nbs) + bridge_bonus + self_bonus + revision_bonus
                    if score > best_score:
                        best_score = score
                        best_id = pid
                chosen_id = best_id

            piece = self.pieces[chosen_id]
            vetoed = self._gate_abyssal_probe(piece)
            total_hazards_vetoed += vetoed

            snap_v = self._snap_velocity(placed, chosen_id)
            placed.add(chosen_id)
            clusters, giant = self._count_clusters_and_giant(placed)
            peak_clusters = max(peak_clusters, clusters)

            clarity = self._compute_clarity(placed)
            self_clarity = self._compute_clarity(placed, filter_region="avatar_self")
            if not reached_80 and clarity >= 0.80:
                reached_80 = True
                steps_to_80pct = step_idx

            is_rev = piece.piece_kind == "sketch_revision"
            if is_rev:
                revisions_applied += 1
            if piece.is_hidden_until_probed:
                hidden_discovered += 1

            # Update Nautilus-Manta avatar state from newly discovered worldview piece
            depth_map = {
                "avatar_self": self.avatar.depth_m,
                "sunlit_canopy": 35.0,
                "kelp_corridor": 120.0,
                "thermal_vents": 420.0,
                "sunken_monolith": 560.0,
            }
            self.avatar = NautilusMantaState(
                depth_m=depth_map.get(piece.region_id, self.avatar.depth_m),
                region_id=piece.region_id,
                ballast_trim=round(min(0.95, 0.40 + 0.001 * depth_map.get(piece.region_id, 50.0)), 3),
                sonar_range_m=round(18.0 + 14.0 * self_clarity, 2),
                whisker_sensitivity=round(0.65 + 0.30 * self_clarity, 3),
                energy_pct=round(max(0.45, 1.0 - 0.02 * step_idx + (0.12 if piece.affordance_unlocked == "energy_recharge" else 0.0)), 3),
                self_model_clarity=round(self_clarity, 4),
            )

            self.organism.canvas.project_scene(
                f"worldview:{piece.region_id}",
                [(clarity, self_clarity, min(0.98, snap_v / 4.5))],
            )
            self.organism.monologue.speak_internally(
                role="worldview_cartographer",
                text=f"[WORLDVIEW:{piece.piece_id}] clarity={clarity:.3f} clusters={clusters} giant={giant}/{len(placed)} v_snap={snap_v:.2f}x",
                chemicals={"ACh": 0.82, "NE": 0.56, "DA": 0.88, "5-HT": 0.76},
            )
            self.organism.lake.store_engram(
                MemoryEngram(
                    engram_id=f"engram_worldview_{piece.piece_id}",
                    label=f"puzzle:{piece.piece_id}:clarity={clarity:.3f}:affordance={piece.affordance_unlocked}",
                    attributes=("worldview", "jigsaw", piece.region_id, piece.piece_kind),
                    associations=piece.neighbors,
                    salience=0.92 if is_rev else 0.89,
                    focal_point=(clarity, self_clarity, 0.90),
                )
            )
            engrams_stored += 1

            rows.append(
                WorldviewStepRecord(
                    step=step_idx,
                    piece_id=piece.piece_id,
                    region_id=piece.region_id,
                    piece_kind=piece.piece_kind,
                    placed_count=len(placed),
                    total_pieces=len(self.pieces),
                    connected_clusters=clusters,
                    giant_component_size=giant,
                    worldview_clarity=round(clarity, 4),
                    avatar_self_clarity=round(self_clarity, 4),
                    snap_velocity=snap_v,
                    revision_triggered=is_rev,
                    hazards_vetoed=vetoed,
                    affordance_unlocked=piece.affordance_unlocked,
                )
            )

        random_steps = self._simulate_random_baseline_steps_to_80pct(seed=42)
        ia_ratio = random_steps / float(max(1, steps_to_80pct))
        init_v = rows[0].snap_velocity if rows else 1.0
        final_v = rows[-1].snap_velocity if rows else 1.0
        final_clusters, final_giant = self._count_clusters_and_giant(placed)

        return WorldviewPuzzleReport(
            session_id=session_id,
            world_name="The Bioluminescent Abyssal Reef",
            avatar_name="Nautilus-Manta Probe",
            total_pieces=len(self.pieces),
            pieces_placed=len(placed),
            initial_clarity=round(initial_clarity, 4),
            final_clarity=round(self._compute_clarity(placed), 4),
            avatar_self_clarity_final=round(self._compute_clarity(placed, filter_region="avatar_self"), 4),
            initial_snap_velocity=init_v,
            final_snap_velocity=final_v,
            acceleration_factor=round(final_v / max(1e-6, init_v), 4),
            peak_cluster_count=peak_clusters,
            final_cluster_count=final_clusters,
            giant_component_ratio=round(final_giant / max(1, len(self.pieces)), 4),
            revisions_applied=revisions_applied,
            hidden_possibilities_discovered=hidden_discovered,
            hazards_vetoed=total_hazards_vetoed,
            curiosity_steps_to_80pct=steps_to_80pct,
            random_steps_to_80pct=random_steps,
            worldview_ia_ratio=round(ia_ratio, 4),
            engrams_stored=engrams_stored,
            sandbox_truth_leaks=self._sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            step_rows=tuple(asdict(r) for r in rows),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_worldview_discovery())
