"""Auditory Cortex: processes 1D audio waveforms into RMS loudness, zero-crossing pitch proxy, and onset detection."""

from __future__ import annotations

import math
from typing import Any, List, Sequence

from sensory_io.sensory_percept import SensoryPercept


class AuditoryCortex:
    """Extracts loudness, frequency proxy (ZCR), and sudden transient onsets from 1D audio samples."""

    modality = "auditory"

    def can_handle(self, raw_input: Any, modality_hint: str | None = None) -> bool:
        if modality_hint == self.modality:
            return True
        return isinstance(raw_input, dict) and "samples" in raw_input

    def process(self, raw_input: Any) -> SensoryPercept:
        if isinstance(raw_input, dict):
            samples: Sequence[float] = [float(x) for x in raw_input["samples"]]
            sr = int(raw_input.get("sample_rate", 16000))
        else:
            samples = [float(x) for x in raw_input]
            sr = 16000

        n = max(1, len(samples))
        rms = math.sqrt(sum(x * x for x in samples) / n)
        peak = max((abs(x) for x in samples), default=0.0)

        # Zero-crossing rate as a pure-stdlib spectral frequency proxy
        crossings = 0
        for i in range(1, len(samples)):
            if (samples[i - 1] >= 0.0 > samples[i]) or (samples[i - 1] < 0.0 <= samples[i]):
                crossings += 1
        zcr = crossings / max(1, len(samples) - 1)
        est_freq_hz = (zcr * sr) / 2.0

        # Sudden onset detection: peak-to-RMS crest factor
        crest_factor = peak / max(1e-6, rms)
        sudden_onset = peak >= 0.65 and crest_factor >= 2.2

        cues: List[str] = ["auditory", "sound"]
        if rms >= 0.40:
            cues.append("loud")
        elif rms <= 0.10:
            cues.append("quiet")
        else:
            cues.append("moderate_volume")

        cues.append("high_pitch" if est_freq_hz >= 1200.0 else ("low_pitch" if est_freq_hz <= 350.0 else "mid_pitch"))
        if sudden_onset:
            cues.extend(["sudden_onset", "alert", "thunder"])

        polarity = -0.80 if sudden_onset else round(min(0.90, 0.30 + rms), 3)
        salience = min(1.0, 0.25 + 0.55 * rms + (0.30 if sudden_onset else 0.0))

        return SensoryPercept(
            modality=self.modality,
            cues=tuple(cues),
            features={
                "sample_count": float(len(samples)),
                "sample_rate": float(sr),
                "rms": round(rms, 4),
                "peak": round(peak, 4),
                "zcr": round(zcr, 4),
                "est_freq_hz": round(est_freq_hz, 2),
                "crest_factor": round(crest_factor, 3),
            },
            salience=round(salience, 4),
            focal_points=((round(min(1.0, zcr * 2.0), 3), round(min(1.0, rms), 3), polarity),),
            summary=f"Auditory {len(samples)} samples @{sr}Hz: rms={rms:.2f}, est_freq={est_freq_hz:.0f}Hz, onset={sudden_onset}",
        )
