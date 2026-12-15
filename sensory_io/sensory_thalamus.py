"""Sensory Thalamus: auto-routes raw multi-modal inputs to specialized cortices and bridges them into Inner Theater."""

from __future__ import annotations

from typing import Any, List, Optional, Tuple

from inner_theater.fractal_canvas import FractalCanvas
from inner_theater.memory_engram import SurfacedIdea
from inner_theater.subconscious_lake import SubconsciousMemoryLake
from inner_theater.surface_bridge import SurfaceBridge
from sensory_io.auditory_cortex import AuditoryCortex
from sensory_io.chat_text_cortex import ChatTextCortex
from sensory_io.fallback_cortex import FallbackCortex
from sensory_io.file_text_cortex import FileTextCortex
from sensory_io.numerical_cortex import NumericalCortex
from sensory_io.proprioceptive_cortex import ProprioceptiveCortex
from sensory_io.sensory_percept import SensoryCortexProtocol, SensoryPercept
from sensory_io.visual_cortex import VisualCortex


class SensoryThalamus:
    """Central sensory relay dispatching raw inputs to modality-specific cortices.

    Optionally projects every resulting `SensoryPercept` onto `FractalCanvas` and
    ripples its semantic cues into `SubconsciousMemoryLake` via `SurfaceBridge`.
    """

    def __init__(
        self,
        cortices: Optional[List[SensoryCortexProtocol]] = None,
        canvas: Optional[FractalCanvas] = None,
        surface_bridge: Optional[SurfaceBridge] = None,
    ) -> None:
        self.cortices: List[SensoryCortexProtocol] = (
            list(cortices)
            if cortices is not None
            else [
                VisualCortex(),
                AuditoryCortex(),
                FileTextCortex(),
                ChatTextCortex(),
                NumericalCortex(),
                ProprioceptiveCortex(),
                FallbackCortex(),  # Always last as catch-all
            ]
        )
        self.canvas = canvas
        self.surface_bridge = surface_bridge
        self._percept_history: List[SensoryPercept] = []

    @property
    def percept_history(self) -> List[SensoryPercept]:
        return list(self._percept_history)

    def perceive(
        self,
        raw_input: Any,
        modality_hint: Optional[str] = None,
        project_to_canvas: bool = True,
        stimulate_subconscious: bool = True,
    ) -> Tuple[SensoryPercept, List[SurfacedIdea]]:
        """Route `raw_input` to its matching cortex, project to canvas, and optionally stir the subconscious lake."""
        chosen: Optional[SensoryCortexProtocol] = None
        if modality_hint is not None:
            for cortex in self.cortices:
                if cortex.modality == modality_hint:
                    chosen = cortex
                    break
        if chosen is None:
            for cortex in self.cortices:
                if cortex.can_handle(raw_input, modality_hint=modality_hint):
                    chosen = cortex
                    break
        if chosen is None:
            chosen = FallbackCortex()

        percept = chosen.process(raw_input)
        self._percept_history.append(percept)

        if project_to_canvas and self.canvas is not None:
            self.canvas.project_scene(
                label=f"sense:{percept.modality}",
                focal_points=list(percept.focal_points),
                attention=min(0.92, max(0.35, percept.salience)),
                dt=0.10,
            )

        surfaced: List[SurfacedIdea] = []
        if stimulate_subconscious and self.surface_bridge is not None and percept.cues:
            surfaced = self.surface_bridge.trigger_by_stimulus(" ".join(percept.cues), incubation_ticks=3)

        return percept, surfaced
