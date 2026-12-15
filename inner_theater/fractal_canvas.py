"""Internal 2D projection screen with idle morphing fractal tapestry and directed scene editing."""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Tuple


class FractalCanvas:
    """Glion's internal visual projection screen.

    When idle (attention -> 0), displays a continuously morphing, non-repeating
    multi-octave fractal tapestry driven by incommensurate phase velocities.
    When focused (attention > 0), blends structured mental scene projections and
    interactive motif edits onto the same canvas.
    """

    _PALETTE = " .:-=+*#%@"

    def __init__(
        self,
        height: int = 10,
        width: int = 24,
        octaves: int = 4,
        seed_phase: float = 0.37,
    ) -> None:
        if height < 4 or width < 8:
            raise ValueError("Canvas must be at least 4x8.")
        self.height = height
        self.width = width
        self.octaves = max(2, octaves)
        self._time = seed_phase
        self._attention = 0.0
        self._active_label = "idle_fractal_tapestry"
        self._grid: List[List[float]] = [[0.0 for _ in range(width)] for _ in range(height)]
        self._scene_layer: List[List[float]] = [[0.0 for _ in range(width)] for _ in range(height)]
        self._history_hashes: List[str] = []
        self._step_count = 0
        # Render initial idle tapestry frame
        self.step_idle(dt=0.0)

    @property
    def attention(self) -> float:
        return self._attention

    @property
    def active_label(self) -> str:
        return self._active_label

    @property
    def step_count(self) -> int:
        return self._step_count

    def _compute_idle_frame(self, t: float) -> List[List[float]]:
        """Generate a smooth, non-repeating multi-octave fractal tapestry at time t."""
        phi = 1.618033988749895  # Golden ratio for incommensurate frequencies
        rt2 = 1.4142135623730951
        frame: List[List[float]] = []
        norm = sum(1.0 / (2.0 ** m) for m in range(self.octaves))

        for r in range(self.height):
            y = (r / max(1, self.height - 1)) * 2.0 - 1.0
            row: List[float] = []
            for c in range(self.width):
                x = (c / max(1, self.width - 1)) * 2.0 - 1.0
                val = 0.0
                for m in range(self.octaves):
                    freq = (2.0 ** m) * 1.35
                    amp = 1.0 / (2.0 ** m)
                    # Coupled domain warping for organic morphing forms
                    wx = x + 0.25 * math.sin(y * freq * 0.7 + t * (0.4 + 0.17 * m * phi))
                    wy = y + 0.25 * math.cos(x * freq * 0.7 - t * (0.35 + 0.13 * m * rt2))
                    wave = math.sin(wx * freq * math.pi + t * (0.61 * (m + 1))) * math.cos(
                        wy * freq * math.pi - t * (0.47 * (m + 1) * phi)
                    )
                    val += amp * wave
                row.append(max(-1.0, min(1.0, val / norm)))
            frame.append(row)
        return frame

    def step_idle(self, dt: float = 0.45, decay_attention: float = 0.35) -> float:
        """Advance the autonomous fractal tapestry by dt and return mean morph delta."""
        prev = [row[:] for row in self._grid]
        self._time += dt
        self._attention = max(0.0, self._attention * (1.0 - decay_attention))
        if self._attention < 0.05:
            self._attention = 0.0
            self._active_label = "idle_fractal_tapestry"

        idle_frame = self._compute_idle_frame(self._time)
        a = self._attention
        for r in range(self.height):
            for c in range(self.width):
                self._grid[r][c] = (1.0 - a) * idle_frame[r][c] + a * self._scene_layer[r][c]

        self._step_count += 1
        delta = self._mean_abs_diff(prev, self._grid)
        self._history_hashes.append(self.frame_signature())
        return delta

    def project_scene(
        self,
        label: str,
        focal_points: List[Tuple[float, float, float]],
        attention: float = 0.85,
        dt: float = 0.15,
    ) -> float:
        """Project a structured mental scenario onto the canvas.

        focal_points: list of (norm_x in [0,1], norm_y in [0,1], polarity in [-1,1])
        where positive polarity marks goals/opportunities and negative marks hazards.
        """
        prev = [row[:] for row in self._grid]
        self._time += dt
        self._attention = max(0.0, min(1.0, attention))
        self._active_label = label

        scene: List[List[float]] = []
        for r in range(self.height):
            ny = r / max(1, self.height - 1)
            row: List[float] = []
            for c in range(self.width):
                nx = c / max(1, self.width - 1)
                acc = 0.0
                for fx, fy, polarity in focal_points:
                    dist_sq = (nx - fx) ** 2 + (ny - fy) ** 2
                    acc += polarity * math.exp(-dist_sq / 0.045)
                row.append(max(-1.0, min(1.0, acc)))
            scene.append(row)
        self._scene_layer = scene

        idle_frame = self._compute_idle_frame(self._time)
        a = self._attention
        for r in range(self.height):
            for c in range(self.width):
                self._grid[r][c] = (1.0 - a) * idle_frame[r][c] + a * self._scene_layer[r][c]

        self._step_count += 1
        delta = self._mean_abs_diff(prev, self._grid)
        self._history_hashes.append(self.frame_signature())
        return delta

    def edit_motif(
        self,
        norm_x: float,
        norm_y: float,
        delta_polarity: float,
        radius: float = 0.18,
        edit_label: Optional[str] = None,
    ) -> float:
        """Actively modify a region on the internal canvas during imagination."""
        prev = [row[:] for row in self._grid]
        if edit_label:
            self._active_label = edit_label
        inv_2r2 = 1.0 / max(1e-4, 2.0 * (radius ** 2))
        for r in range(self.height):
            ny = r / max(1, self.height - 1)
            for c in range(self.width):
                nx = c / max(1, self.width - 1)
                d2 = (nx - norm_x) ** 2 + (ny - norm_y) ** 2
                bump = delta_polarity * math.exp(-d2 * inv_2r2)
                self._scene_layer[r][c] = max(-1.0, min(1.0, self._scene_layer[r][c] + bump))
                self._grid[r][c] = max(-1.0, min(1.0, self._grid[r][c] + bump))
        self._step_count += 1
        delta = self._mean_abs_diff(prev, self._grid)
        self._history_hashes.append(self.frame_signature())
        return delta

    def spatial_entropy(self, bins: int = 8) -> float:
        """Compute Shannon entropy (bits) of the current canvas intensity distribution."""
        counts = [0] * bins
        total = self.height * self.width
        for row in self._grid:
            for val in row:
                idx = int(((val + 1.0) * 0.5) * (bins - 1e-6))
                idx = max(0, min(bins - 1, idx))
                counts[idx] += 1
        entropy = 0.0
        for c in counts:
            if c > 0:
                p = c / total
                entropy -= p * math.log2(p)
        return entropy

    def hazard_energy(self) -> float:
        """Measure negative-polarity (hazard/conflict) energy currently projected."""
        neg = [abs(v) for row in self._grid for v in row if v < 0.0]
        return sum(neg) / (self.height * self.width)

    def goal_energy(self) -> float:
        """Measure positive-polarity (goal/opportunity) energy currently projected."""
        pos = [v for row in self._grid for v in row if v > 0.0]
        return sum(pos) / (self.height * self.width)

    def frame_signature(self) -> str:
        """Compact quantized signature for verifying non-repeating fractal morphing."""
        chars = []
        n = len(self._PALETTE) - 1
        for row in self._grid:
            for v in row:
                idx = max(0, min(n, int(((v + 1.0) * 0.5) * n)))
                chars.append(self._PALETTE[idx])
        return "".join(chars)

    def render_ascii(self) -> str:
        """Render the current internal projection screen as a compact ASCII frame."""
        n = len(self._PALETTE) - 1
        lines = [f"[CANVAS: {self._active_label} | attn={self._attention:.2f} | H={self.spatial_entropy():.2f}b]"]
        for row in self._grid:
            line = "".join(self._PALETTE[max(0, min(n, int(((v + 1.0) * 0.5) * n)))] for v in row)
            lines.append(f"|{line}|")
        return "\n".join(lines)

    def summary(self) -> Dict[str, object]:
        return {
            "label": self._active_label,
            "attention": round(self._attention, 3),
            "steps": self._step_count,
            "entropy_bits": round(self.spatial_entropy(), 3),
            "goal_energy": round(self.goal_energy(), 3),
            "hazard_energy": round(self.hazard_energy(), 3),
            "unique_frames": len(set(self._history_hashes)),
        }

    @staticmethod
    def _mean_abs_diff(a: List[List[float]], b: List[List[float]]) -> float:
        total = 0.0
        count = 0
        for row_a, row_b in zip(a, b):
            for va, vb in zip(row_a, row_b):
                total += abs(va - vb)
                count += 1
        return total / max(1, count)
