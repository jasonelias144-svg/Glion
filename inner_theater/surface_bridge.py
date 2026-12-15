"""Bridge connecting the SubconsciousMemoryLake to the conscious Inner Theater."""

from __future__ import annotations

from typing import List

from inner_theater.fractal_canvas import FractalCanvas
from inner_theater.interior_monologue import InteriorMonologue
from inner_theater.memory_engram import SurfacedIdea
from inner_theater.subconscious_lake import SubconsciousMemoryLake


class SurfaceBridge:
    """Delivers ideas that jump out of the subconscious lake into conscious awareness.

    The conscious InteriorMonologue and FractalCanvas never observe the hidden
    spreading activation below the surface—they only receive `SurfacedIdea`
    events once buoyancy breaches the water surface.
    """

    def __init__(
        self,
        lake: SubconsciousMemoryLake,
        canvas: FractalCanvas,
        monologue: InteriorMonologue,
    ) -> None:
        self.lake = lake
        self.canvas = canvas
        self.monologue = monologue
        self._surfaced_history: List[SurfacedIdea] = []

    @property
    def surfaced_history(self) -> List[SurfacedIdea]:
        return list(self._surfaced_history)

    def query_and_surface(self, vague_query: str, incubation_ticks: int = 3) -> List[SurfacedIdea]:
        """Cast a vague conscious query, wait for subconscious incubation, and project surfaced ideas."""
        self.monologue.speak_internally(
            role="query",
            text=f"Casting vague memory query: '{vague_query}'",
            chemicals={"ACh": 0.72, "NE": 0.45, "DA": 0.55, "5-HT": 0.55},
        )
        self.lake.cast_query(vague_query)
        ideas = self.lake.incubate(ticks=incubation_ticks)
        self._present_to_consciousness(ideas)
        return ideas

    def trigger_by_stimulus(self, stimulus_text: str, incubation_ticks: int = 3) -> List[SurfacedIdea]:
        """React to an external stimulus that subconsciously stirs memories to the surface."""
        self.lake.receive_stimulus(stimulus_text)
        ideas = self.lake.incubate(ticks=incubation_ticks)
        self._present_to_consciousness(ideas)
        return ideas

    def _present_to_consciousness(self, ideas: List[SurfacedIdea]) -> None:
        for idea in ideas:
            self._surfaced_history.append(idea)
            focals = list(idea.focal_points) if idea.focal_points else [(0.5, 0.5, 0.8)]
            self.canvas.project_scene(
                label=f"surfaced:{idea.idea_id}",
                focal_points=focals,
                attention=0.82,
                dt=0.12,
            )
            kind = "chimeric insight" if idea.is_chimera else "memory"
            self.monologue.speak_internally(
                role="insight",
                text=(
                    f"Surfaced {kind} ({idea.trigger_source}): '{idea.label}' "
                    f"[buoyancy={idea.buoyancy:.2f}, cues={list(idea.matched_cues)}]"
                ),
                chemicals={"ACh": 0.85, "NE": 0.65, "DA": 0.88, "5-HT": 0.50},
            )
