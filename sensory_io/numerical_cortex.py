"""Numerical Cortex: processes 1D numeric series, vectors, and quantitative dicts with trend & z-score anomaly detection."""

from __future__ import annotations

import math
from typing import Any, List

from sensory_io.sensory_percept import SensoryPercept


class NumericalCortex:
    """Computes mean, std, linear trend slope, and z-score outlier anomalies on numeric streams."""

    modality = "numerical"

    def can_handle(self, raw_input: Any, modality_hint: str | None = None) -> bool:
        if modality_hint == self.modality:
            return True
        if isinstance(raw_input, dict) and "values" in raw_input:
            return True
        if (
            isinstance(raw_input, (list, tuple))
            and len(raw_input) >= 1
            and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in raw_input)
        ):
            return True
        return False

    def process(self, raw_input: Any) -> SensoryPercept:
        if isinstance(raw_input, dict):
            vals = [float(x) for x in raw_input.get("values", [])]
            label = str(raw_input.get("metric", "series"))
        else:
            vals = [float(x) for x in raw_input]
            label = "series"

        n = max(1, len(vals))
        mean = sum(vals) / n
        var = sum((x - mean) ** 2 for x in vals) / n
        std = math.sqrt(var)

        # Simple linear slope proxy (last - first) / (n - 1)
        slope = (vals[-1] - vals[0]) / max(1, len(vals) - 1) if len(vals) >= 2 else 0.0
        max_z = max((abs(x - mean) / std for x in vals), default=0.0) if std > 1e-9 else 0.0
        has_anomaly = max_z >= 2.0

        cues: List[str] = ["numerical", label.lower()]
        if slope > 0.05:
            cues.append("rising_trend")
        elif slope < -0.05:
            cues.append("falling_trend")
        else:
            cues.append("stable_trend")
        if has_anomaly:
            cues.extend(["anomaly", "outlier_spike"])

        polarity = -0.85 if has_anomaly else (0.70 if slope >= 0 else -0.35)
        salience = min(0.85, 0.30 + (0.40 if has_anomaly else 0.0) + min(0.15, abs(slope) * 0.05))

        return SensoryPercept(
            modality=self.modality,
            cues=tuple(dict.fromkeys(cues)),
            features={
                "count": float(len(vals)),
                "mean": round(mean, 4),
                "std": round(std, 4),
                "slope": round(slope, 4),
                "max_z_score": round(max_z, 4),
            },
            salience=round(salience, 4),
            focal_points=((0.72, 0.35, polarity),),
            summary=f"Numerical '{label}' (n={len(vals)}): mean={mean:.2f}, std={std:.2f}, max_z={max_z:.2f}",
            metadata={"metric": label, "has_anomaly": has_anomaly},
        )
