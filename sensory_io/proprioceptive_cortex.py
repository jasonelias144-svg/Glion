"""Proprioceptive / Interoceptive Cortex: Glion's internal body sense for fatigue, metabolic load & homeostatic state."""

from __future__ import annotations

from typing import Any, List

from sensory_io.sensory_percept import SensoryPercept


class ProprioceptiveCortex:
    """Monitors Glion's internal physiological telemetry (ADO fatigue, metabolic cost, lake occupancy)."""

    modality = "proprioceptive"

    def can_handle(self, raw_input: Any, modality_hint: str | None = None) -> bool:
        if modality_hint == self.modality:
            return True
        if isinstance(raw_input, dict) and any(k in raw_input for k in ("ado", "metabolic_load", "lake_engrams")):
            return True
        return False

    def process(self, raw_input: Any) -> SensoryPercept:
        ado = float(raw_input.get("ado", 0.2))
        load = float(raw_input.get("metabolic_load", 0.3))
        engrams = int(raw_input.get("lake_engrams", 0))

        fatigued = ado >= 0.70
        overloaded = load >= 0.80
        needs_sleep = fatigued or engrams >= 12

        cues: List[str] = ["proprioceptive", "interoception"]
        if fatigued:
            cues.append("fatigued")
        if overloaded:
            cues.append("metabolic_overload")
        if needs_sleep:
            cues.append("sleep_recommended")
        if not fatigued and not overloaded:
            cues.append("homeostatic")

        polarity = -0.75 if (fatigued or overloaded) else 0.65
        salience = min(1.0, 0.30 + 0.45 * ado + 0.25 * load)
        return SensoryPercept(
            modality=self.modality,
            cues=tuple(cues),
            features={
                "ado": round(ado, 4),
                "metabolic_load": round(load, 4),
                "lake_engrams": float(engrams),
            },
            salience=round(salience, 4),
            focal_points=((0.50, 0.50, polarity),),
            summary=f"Proprioception: ADO={ado:.2f}, load={load:.2f}, engrams={engrams}",
            metadata={"needs_sleep": needs_sleep},
        )
