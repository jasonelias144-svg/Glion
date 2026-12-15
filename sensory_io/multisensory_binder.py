"""Multisensory Binder: cross-modal fusion, super-additive salience, conflict detection & unified Canvas/Lake projection."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, List, Optional, Sequence, Tuple

from inner_theater.fractal_canvas import FractalCanvas
from inner_theater.interior_monologue import InteriorMonologue
from inner_theater.memory_engram import SurfacedIdea
from inner_theater.surface_bridge import SurfaceBridge
from sensory_io.sensory_percept import SensoryPercept
from sensory_io.sensory_thalamus import SensoryThalamus


@dataclass(frozen=True)
class BoundScene:
    """Unified multisensory percept fusing simultaneous signals from distinct sensory cortices."""

    modalities: Tuple[str, ...]
    percepts: Tuple[SensoryPercept, ...]
    unified_cues: Tuple[str, ...]
    fused_salience: float
    coherence_score: float  # [0.0, 1.0]: 1.0 = full polarity agreement, 0.0 = opposite polarities
    binding_status: str  # corroborated_hazard | corroborated_clear | cross_modal_conflict | single_modality
    focal_points: Tuple[Tuple[float, float, float], ...]
    summary: str


class MultisensoryBinder:
    """Fuses simultaneous multi-modal inputs into a single coherent BoundScene.

    Implements:
    - Stein-Meredith super-additive salience enhancement across agreeing modalities.
    - Cross-modal coherence & conflict detection (e.g., calm chat vs. numerical anomaly).
    - Unified projection onto FractalCanvas and cross-modal stimulation of SubconsciousMemoryLake.
    """

    def __init__(
        self,
        thalamus: SensoryThalamus,
        canvas: Optional[FractalCanvas] = None,
        monologue: Optional[InteriorMonologue] = None,
        surface_bridge: Optional[SurfaceBridge] = None,
        binding_gain: float = 0.22,
    ) -> None:
        self.thalamus = thalamus
        self.canvas = canvas if canvas is not None else thalamus.canvas
        self.monologue = monologue
        self.surface_bridge = surface_bridge if surface_bridge is not None else thalamus.surface_bridge
        self.binding_gain = binding_gain
        self._bound_history: List[BoundScene] = []

    @property
    def bound_history(self) -> List[BoundScene]:
        return list(self._bound_history)

    @staticmethod
    def _mean_polarity(percept: SensoryPercept) -> float:
        if not percept.focal_points:
            return 0.0
        return sum(fp[2] for fp in percept.focal_points) / len(percept.focal_points)

    def bind_inputs(
        self,
        raw_inputs: Sequence[Any],
        project_to_canvas: bool = True,
        stimulate_subconscious: bool = True,
    ) -> Tuple[BoundScene, List[SurfacedIdea]]:
        """Process each raw input through its cortex and fuse all resulting percepts into a BoundScene."""
        if not raw_inputs:
            raise ValueError("At least one sensory input is required for multisensory binding.")

        percepts: List[SensoryPercept] = []
        for item in raw_inputs:
            p, _ = self.thalamus.perceive(
                item,
                project_to_canvas=False,
                stimulate_subconscious=False,
            )
            percepts.append(p)

        modalities = tuple(dict.fromkeys(p.modality for p in percepts))
        unified_cues = tuple(dict.fromkeys(cue for p in percepts for cue in p.cues))
        focal_points = tuple(fp for p in percepts for fp in p.focal_points)

        # Super-additive salience enhancement
        saliences = [p.salience for p in percepts]
        max_s = max(saliences)
        others_sum = sum(saliences) - max_s
        fused_salience = round(min(1.0, max_s + self.binding_gain * others_sum), 4)

        # Cross-modal polarity coherence & conflict detection
        polarities = [self._mean_polarity(p) for p in percepts]
        if len(percepts) == 1:
            coherence = 1.0
            status = "single_modality"
        else:
            spread = max(polarities) - min(polarities)
            coherence = round(max(0.0, min(1.0, 1.0 - 0.5 * spread)), 4)
            has_neg = any(pol < -0.25 for pol in polarities)
            has_pos = any(pol > 0.25 for pol in polarities)
            if coherence < 0.50 or (has_neg and has_pos and spread >= 0.90):
                status = "cross_modal_conflict"
            elif sum(polarities) / len(polarities) < -0.15:
                status = "corroborated_hazard"
            else:
                status = "corroborated_clear"

        scene = BoundScene(
            modalities=modalities,
            percepts=tuple(percepts),
            unified_cues=unified_cues,
            fused_salience=fused_salience,
            coherence_score=coherence,
            binding_status=status,
            focal_points=focal_points,
            summary=(
                f"Bound {len(percepts)} percepts ({', '.join(modalities)}): "
                f"status={status}, salience={fused_salience:.2f}, coherence={coherence:.2f}"
            ),
        )
        self._bound_history.append(scene)

        if project_to_canvas and self.canvas is not None:
            self.canvas.project_scene(
                label=f"bound:{status}",
                focal_points=list(focal_points),
                attention=min(0.95, max(0.45, fused_salience)),
                dt=0.12,
            )

        if self.monologue is not None:
            if status == "cross_modal_conflict":
                self.monologue.speak_internally(
                    role="critique",
                    text=(
                        f"Cross-modal conflict detected across {list(modalities)} "
                        f"(coherence={coherence:.2f}); refusing to trust a single channel blindly."
                    ),
                    chemicals={"ACh": 0.90, "NE": 0.85, "DA": 0.30, "5-HT": 0.88},
                )
            elif status == "corroborated_hazard":
                self.monologue.speak_internally(
                    role="hypothesis",
                    text=f"Corroborated multisensory hazard across {list(modalities)} (salience={fused_salience:.2f}).",
                    chemicals={"ACh": 0.92, "NE": 0.90, "DA": 0.35, "5-HT": 0.82},
                )

        surfaced: List[SurfacedIdea] = []
        if stimulate_subconscious and self.surface_bridge is not None and unified_cues:
            surfaced = self.surface_bridge.trigger_by_stimulus(" ".join(unified_cues), incubation_ticks=3)

        return scene, surfaced
