"""Visual Cortex: processes 2D grayscale or RGB image grids into contrast, edges, focal points, and visual cues."""

from __future__ import annotations

from typing import Any, List, Sequence, Tuple

from sensory_io.sensory_percept import SensoryPercept


class VisualCortex:
    """Extracts luminance, Michelson contrast, edge energy, and spatial attractors from 2D pixel grids."""

    modality = "visual"

    def can_handle(self, raw_input: Any, modality_hint: str | None = None) -> bool:
        if modality_hint == self.modality:
            return True
        if isinstance(raw_input, dict) and "pixels" in raw_input:
            return True
        # Detect 2D numeric matrix (at least 2x2)
        if (
            isinstance(raw_input, (list, tuple))
            and len(raw_input) >= 2
            and isinstance(raw_input[0], (list, tuple))
            and len(raw_input[0]) >= 2
            and isinstance(raw_input[0][0], (int, float, list, tuple))
        ):
            return True
        return False

    @staticmethod
    def _to_luminance(pixel: Any) -> float:
        if isinstance(pixel, (list, tuple)) and len(pixel) >= 3:
            r, g, b = float(pixel[0]), float(pixel[1]), float(pixel[2])
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            return lum / 255.0 if lum > 1.0 else max(0.0, min(1.0, lum))
        val = float(pixel)
        return val / 255.0 if val > 1.0 else max(0.0, min(1.0, val))

    def process(self, raw_input: Any) -> SensoryPercept:
        grid_raw = raw_input["pixels"] if isinstance(raw_input, dict) else raw_input
        grid: List[List[float]] = [
            [self._to_luminance(px) for px in row] for row in grid_raw
        ]
        h = len(grid)
        w = len(grid[0]) if h > 0 else 0
        flat = [v for row in grid for v in row]
        mean_lum = sum(flat) / max(1, len(flat))
        min_lum, max_lum = min(flat), max(flat)
        contrast = (max_lum - min_lum) / max(1e-6, max_lum + min_lum)

        # Compute spatial gradient (edge energy) and locate peak brightness / darkness
        edge_acc = 0.0
        edge_count = 0
        best_pos = (0.5, 0.5, 0.5)
        best_val = -1.0
        for r in range(h):
            for c in range(w):
                v = grid[r][c]
                if v > best_val:
                    best_val = v
                    best_pos = (c / max(1, w - 1), r / max(1, h - 1), round(v * 2.0 - 1.0, 3))
                if c + 1 < w:
                    edge_acc += abs(v - grid[r][c + 1])
                    edge_count += 1
                if r + 1 < h:
                    edge_acc += abs(v - grid[r + 1][c])
                    edge_count += 1
        edge_energy = edge_acc / max(1, edge_count)

        cues: List[str] = ["visual"]
        cues.append("bright" if mean_lum >= 0.60 else ("dark" if mean_lum <= 0.30 else "midtone"))
        if contrast >= 0.50:
            cues.append("high_contrast")
        if edge_energy >= 0.25:
            cues.append("sharp_edges")
        else:
            cues.append("smooth_field")

        salience = min(1.0, 0.35 + 0.35 * contrast + 0.50 * edge_energy)
        return SensoryPercept(
            modality=self.modality,
            cues=tuple(cues),
            features={
                "height": float(h),
                "width": float(w),
                "mean_luminance": round(mean_lum, 4),
                "contrast": round(contrast, 4),
                "edge_energy": round(edge_energy, 4),
            },
            salience=round(salience, 4),
            focal_points=(best_pos,),
            summary=f"Visual {w}x{h} frame: lum={mean_lum:.2f}, contrast={contrast:.2f}, edges={edge_energy:.2f}",
        )
