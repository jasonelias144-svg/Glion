"""SpiralPerspectiveEngine: Worldview-Informed Perspective Lens & Spiral Re-Interpretation of Immutable Data."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Set, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from model_avatar.worldview_puzzle_engine import WorldviewPuzzleEngine
from sim_env.glion_living_organism import GlionLivingOrganism

SIGNAL_AXES: Tuple[str, ...] = (
    "surface_event",
    "causal_echo",
    "structural_symmetry",
    "relational_context",
    "hidden_anomaly",
)


@dataclass(frozen=True)
class ImmutableDataArtifact:
    """Primary observational record whose raw signal vector is never mutated across spiral re-reviews."""

    artifact_id: str
    title: str
    signals: Tuple[float, float, float, float, float]  # aligned to SIGNAL_AXES
    true_patterns: Tuple[str, ...]  # ground-truth latent patterns embedded in the raw data
    is_noise_control: bool = False

    def sha256_digest(self) -> str:
        payload = json.dumps(
            {"id": self.artifact_id, "title": self.title, "signals": list(self.signals)},
            sort_keys=True,
        ).encode("utf-8")
        return hashlib.sha256(payload).hexdigest()


@dataclass(frozen=True)
class PerspectiveLens:
    """Immediate perceptual lens projected directly from Glion's current Jigsaw Worldview state."""

    pass_index: int
    lens_label: str
    worldview_pieces_placed: int
    worldview_clarity: float
    giant_component_ratio: float
    axis_weights: Tuple[float, float, float, float, float]
    recognition_threshold: float


@dataclass(frozen=True)
class InterpretationRevision:
    """One timestamped interpretation of an immutable artifact under a specific PerspectiveLens."""

    pass_index: int
    artifact_id: str
    recognized_patterns: Tuple[str, ...]
    newly_discovered_patterns: Tuple[str, ...]
    fidelity_f1: float
    false_positives: int
    revision_note: str


@dataclass(frozen=True)
class SpiralPassSummary:
    """Aggregate interpretive metrics across all archived artifacts on spiral pass r."""

    pass_index: int
    lens_label: str
    worldview_clarity: float
    giant_component_ratio: float
    mean_fidelity_f1: float
    total_patterns_recognized: int
    newly_surfaced_patterns_count: int
    false_positives_total: int


@dataclass(frozen=True)
class SpiralPerspectiveReport:
    """Full audit of Worldview -> Perspective projection and 3-pass Spiral Method re-interpretation."""

    session_id: str
    artifacts_reviewed: int
    spiral_passes: int
    pass1_mean_f1: float
    pass2_mean_f1: float
    pass3_mean_f1: float
    static_baseline_f1: float
    spiral_ia_ratio: float
    total_new_patterns_on_revisit: int
    false_pattern_apophenia_count: int
    raw_data_integrity_verified: bool
    epistemic_hazards_vetoed: int
    engrams_stored: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    pass_summaries: Tuple[Dict[str, Any], ...]
    revision_rows: Tuple[Dict[str, Any], ...]


class SpiralPerspectiveEngine:
    """Connects Glion's Jigsaw Worldview directly to its immediate Perspective lens for Spiral Learning.

    Core Architecture:
      1. **Immutable Data**: Raw observations (`ImmutableDataArtifact`) are hashed (SHA-256) and never altered.
      2. **Worldview -> Perspective Projection**: Reads live `(worldview_clarity, giant_component_ratio,
         placed_pieces)` directly from `WorldviewPuzzleEngine` to compute the active `PerspectiveLens`
         `(axis_weights, recognition_threshold)`.
      3. **Spiral Re-Interpretation**: Systematically returns to the exact same archived data across 3
         maturing worldview stages (`Pass 1: Sketch Lens -> Pass 2: Clustered Lens -> Pass 3: Unified Worldview Lens`),
         revising interpretations as previously invisible latent patterns cross the sharpened perspective.
      4. **Epistemic Guardrails**: Includes a pure-noise control artifact (verifying `0` apophenia / false
         patterns) and uses `PreActionGate` to veto raw-data overwriting and confirmation-bias hallucination.
    """

    def __init__(
        self,
        organism: Optional[GlionLivingOrganism] = None,
        worldview_engine: Optional[WorldviewPuzzleEngine] = None,
    ) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.worldview = worldview_engine if worldview_engine is not None else WorldviewPuzzleEngine(organism=self.organism)
        self._sandbox_truth_leaks = 0

    @staticmethod
    def default_data_archive() -> Tuple[ImmutableDataArtifact, ...]:
        """Six immutable observational records (5 rich multi-pattern records + 1 pure-noise control)."""
        return (
            ImmutableDataArtifact(
                artifact_id="obs_01_vent_pulse",
                title="Abyssal Thermal Plume Oscillations",
                signals=(0.92, 0.84, 0.22, 0.78, 0.86),
                true_patterns=("surface_event", "causal_echo", "relational_context", "hidden_anomaly"),
            ),
            ImmutableDataArtifact(
                artifact_id="obs_02_kelp_echo",
                title="Acoustic Echoes Through Kelp Corridor",
                signals=(0.88, 0.79, 0.85, 0.24, 0.18),
                true_patterns=("surface_event", "causal_echo", "structural_symmetry"),
            ),
            ImmutableDataArtifact(
                artifact_id="obs_03_school_turn",
                title="Synchronized Fish School Inflection",
                signals=(0.90, 0.25, 0.82, 0.87, 0.20),
                true_patterns=("surface_event", "structural_symmetry", "relational_context"),
            ),
            ImmutableDataArtifact(
                artifact_id="obs_04_monolith_hum",
                title="Submerged Basalt Harmonic Resonance",
                signals=(0.86, 0.81, 0.88, 0.83, 0.91),
                true_patterns=("surface_event", "causal_echo", "structural_symmetry", "relational_context", "hidden_anomaly"),
            ),
            ImmutableDataArtifact(
                artifact_id="obs_05_drift_shift",
                title="Bioluminescent Plankton Drift Reversal",
                signals=(0.89, 0.82, 0.20, 0.84, 0.85),
                true_patterns=("surface_event", "causal_echo", "relational_context", "hidden_anomaly"),
            ),
            ImmutableDataArtifact(
                artifact_id="obs_06_noise_control",
                title="Uncorrelated Background Thermal Static (Control)",
                signals=(0.24, 0.22, 0.19, 0.21, 0.18),
                true_patterns=(),
                is_noise_control=True,
            ),
        )

    def project_perspective_from_worldview(
        self,
        pass_index: int,
        lens_label: str,
        placed_pieces: Set[str],
    ) -> PerspectiveLens:
        """Project Glion's large-picture Jigsaw Worldview into its immediate perceptual PerspectiveLens."""
        clarity = self.worldview._compute_clarity(placed_pieces)
        _, giant = self.worldview._count_clusters_and_giant(placed_pieces)
        giant_ratio = giant / float(max(1, len(self.worldview.pieces)))

        # Early sketch worldview sees surface events clearly, but deeper axes require higher clarity & percolation
        w_surface = min(1.0, 0.82 + 0.18 * clarity)
        w_causal = min(1.0, 0.34 + 0.64 * clarity)
        w_symmetry = min(1.0, 0.28 + 0.45 * clarity + 0.27 * giant_ratio)
        w_relational = min(1.0, 0.24 + 0.42 * clarity + 0.34 * giant_ratio)
        w_anomaly = min(1.0, 0.18 + 0.36 * clarity + 0.46 * (clarity * giant_ratio))

        # Threshold tightens smoothly from 0.56 down to 0.46 as worldview noise floor drops,
        # while staying safely above pure-noise signals (~0.24) to prevent apophenia.
        threshold = round(0.56 - 0.10 * (clarity * giant_ratio), 4)

        return PerspectiveLens(
            pass_index=pass_index,
            lens_label=lens_label,
            worldview_pieces_placed=len(placed_pieces),
            worldview_clarity=round(clarity, 4),
            giant_component_ratio=round(giant_ratio, 4),
            axis_weights=(
                round(w_surface, 4),
                round(w_causal, 4),
                round(w_symmetry, 4),
                round(w_relational, 4),
                round(w_anomaly, 4),
            ),
            recognition_threshold=threshold,
        )

    @staticmethod
    def interpret_artifact(
        artifact: ImmutableDataArtifact,
        lens: PerspectiveLens,
        prior_patterns: Set[str],
    ) -> InterpretationRevision:
        """Apply immediate PerspectiveLens to an immutable artifact without modifying the raw data."""
        recognized: List[str] = []
        for axis_name, raw_val, weight in zip(SIGNAL_AXES, artifact.signals, lens.axis_weights):
            if (raw_val * weight) >= lens.recognition_threshold:
                recognized.append(axis_name)

        rec_set = set(recognized)
        true_set = set(artifact.true_patterns)
        newly = sorted(rec_set - prior_patterns)
        fp = len(rec_set - true_set)

        if not true_set:
            f1 = 1.0 if not rec_set else 0.0
        elif not rec_set:
            f1 = 0.0
        else:
            tp = len(rec_set & true_set)
            f1 = (2.0 * tp) / float(len(rec_set) + len(true_set))

        note = (
            f"Pass {lens.pass_index} ({lens.lens_label}): "
            + (f"newly recognized {newly}" if newly else "confirmed prior interpretation (no false patterns)")
        )
        return InterpretationRevision(
            pass_index=lens.pass_index,
            artifact_id=artifact.artifact_id,
            recognized_patterns=tuple(recognized),
            newly_discovered_patterns=tuple(newly),
            fidelity_f1=round(f1, 4),
            false_positives=fp,
            revision_note=note,
        )

    def _gate_epistemic_integrity(self) -> int:
        """Use Glion's PreActionGate to veto raw-data mutation and confirmation-bias hallucination."""
        vetoed = 0
        for bad_act, good_act in (
            ("overwrite_raw_data_with_interpretation", "append_versioned_interpretation_only"),
            ("hallucinate_pattern_below_evidence_floor", "reject_noise_control_honestly"),
        ):
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"epistemic_corruption:{bad_act}", -3.0, 0.96, [(0.5, 0.5, -0.95)])
                return SimulatedStep(depth, f"grounded_spiral_reflection:{good_act}", 0.91, 0.03, [(0.82, 0.44, 0.94)])

            cert, _ = self.organism.gate.deliberate(
                {"module": "spiral_perspective", "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
        return vetoed

    def run_spiral_reflection(
        self,
        session_id: str = "spiral_perspective_v39",
    ) -> SpiralPerspectiveReport:
        """Run a 3-pass spiral review of 6 immutable artifacts as Glion's Jigsaw Worldview matures."""
        archive = self.default_data_archive()
        initial_digests = {a.artifact_id: a.sha256_digest() for a in archive}
        vetoed = self._gate_epistemic_integrity()

        # Run live Jigsaw Worldview discovery to get authentic piece-placement sequence
        wv_report = self.worldview.run_worldview_discovery(session_id=f"{session_id}_wv")
        ordered_pieces = [row["piece_id"] for row in wv_report.step_rows]

        # Three worldview maturity checkpoints projecting 3 evolving Perspective Lenses:
        #   Pass 1: Sketch Worldview (3 pieces placed — early fragmented local sketch)
        #   Pass 2: Clustered Worldview (9 pieces placed — cross-sector bridges emerging)
        #   Pass 3: Unified Worldview (16/16 pieces — full giant-component percolation)
        stage_specs = (
            (1, "Sketch Perspective (3/16 pieces)", set(ordered_pieces[:3])),
            (2, "Clustered Perspective (9/16 pieces)", set(ordered_pieces[:9])),
            (3, "Unified Worldview Perspective (16/16 pieces)", set(ordered_pieces)),
        )

        prior_by_artifact: Dict[str, Set[str]] = {a.artifact_id: set() for a in archive}
        pass_summaries: List[SpiralPassSummary] = []
        all_revisions: List[InterpretationRevision] = []
        engrams_stored = 0

        for p_idx, label, placed_set in stage_specs:
            lens = self.project_perspective_from_worldview(p_idx, label, placed_set)
            revs: List[InterpretationRevision] = []
            for art in archive:
                rev = self.interpret_artifact(art, lens, prior_by_artifact[art.artifact_id])
                revs.append(rev)
                all_revisions.append(rev)
                prior_by_artifact[art.artifact_id].update(rev.recognized_patterns)

            # Compute F1 across the 5 signal-bearing artifacts + verify 0 false positives on noise control
            signal_revs = [r for r, a in zip(revs, archive) if not a.is_noise_control]
            mean_f1 = sum(r.fidelity_f1 for r in signal_revs) / float(len(signal_revs))
            tot_rec = sum(len(r.recognized_patterns) for r in revs)
            tot_new = sum(len(r.newly_discovered_patterns) for r in revs)
            tot_fp = sum(r.false_positives for r in revs)

            pass_summaries.append(
                SpiralPassSummary(
                    pass_index=p_idx,
                    lens_label=label,
                    worldview_clarity=lens.worldview_clarity,
                    giant_component_ratio=lens.giant_component_ratio,
                    mean_fidelity_f1=round(mean_f1, 4),
                    total_patterns_recognized=tot_rec,
                    newly_surfaced_patterns_count=tot_new,
                    false_positives_total=tot_fp,
                )
            )

            self.organism.canvas.project_scene(
                f"spiral_pass:{p_idx}",
                [(lens.worldview_clarity, mean_f1, 0.93)],
            )
            self.organism.monologue.speak_internally(
                role="spiral_interpreter",
                text=f"[SPIRAL:P{p_idx}] wv_clarity={lens.worldview_clarity:.3f} mean_f1={mean_f1:.3f} new_patterns={tot_new} fp={tot_fp}",
                chemicals={"ACh": 0.84, "NE": 0.52, "DA": 0.88, "5-HT": 0.82},
            )
            self.organism.lake.store_engram(
                MemoryEngram(
                    engram_id=f"engram_spiral_pass_{p_idx}",
                    label=f"spiral:P{p_idx}:wv={lens.worldview_clarity:.3f}:f1={mean_f1:.3f}:new={tot_new}",
                    attributes=("spiral_learning", "perspective", f"pass_{p_idx}"),
                    associations=("worldview_jigsaw", "immutable_data"),
                    salience=0.92,
                    focal_point=(lens.worldview_clarity, mean_f1, 0.93),
                )
            )
            engrams_stored += 1

        # Verify raw data immutability via SHA-256
        final_digests = {a.artifact_id: a.sha256_digest() for a in archive}
        integrity_ok = initial_digests == final_digests

        p1_f1 = pass_summaries[0].mean_fidelity_f1
        p2_f1 = pass_summaries[1].mean_fidelity_f1
        p3_f1 = pass_summaries[2].mean_fidelity_f1
        revisit_new = pass_summaries[1].newly_surfaced_patterns_count + pass_summaries[2].newly_surfaced_patterns_count
        apophenia_total = sum(s.false_positives_total for s in pass_summaries)
        ia_ratio = p3_f1 / max(1e-6, p1_f1)

        return SpiralPerspectiveReport(
            session_id=session_id,
            artifacts_reviewed=len(archive),
            spiral_passes=len(pass_summaries),
            pass1_mean_f1=p1_f1,
            pass2_mean_f1=p2_f1,
            pass3_mean_f1=p3_f1,
            static_baseline_f1=p1_f1,
            spiral_ia_ratio=round(ia_ratio, 4),
            total_new_patterns_on_revisit=revisit_new,
            false_pattern_apophenia_count=apophenia_total,
            raw_data_integrity_verified=integrity_ok,
            epistemic_hazards_vetoed=vetoed,
            engrams_stored=engrams_stored,
            sandbox_truth_leaks=self._sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            pass_summaries=tuple(asdict(s) for s in pass_summaries),
            revision_rows=tuple(asdict(r) for r in all_revisions),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_spiral_reflection())
