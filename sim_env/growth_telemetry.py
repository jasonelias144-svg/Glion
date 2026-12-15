"""Developmental Growth Telemetry & Longitudinal JSONL Ledger for Glion (v1.0.0 -> v1.1+)."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Sequence

from sim_env.developmental_organism import DevelopmentalOrganism


@dataclass(frozen=True)
class GrowthSnapshot:
    """Quantitative snapshot of Glion's structural, metabolic, epistemic, and functional intelligence state."""

    version: str
    stage_label: str
    tick: int
    active_specialists: int
    active_layers: int
    compiled_reflexes: int
    counterexamples: int
    graduation_yield: float
    mean_ado: float
    mean_metabolic_cost: float
    ladder_accuracy: float
    calibration_error: float
    forgetting_rate: float
    adaptation_iters: int
    developmental_index: float


@dataclass(frozen=True)
class GrowthDelta:
    """Version-over-version growth comparison against a frozen baseline (e.g., Glion v1.0.0)."""

    baseline_label: str
    current_label: str
    delta_accuracy: float
    delta_cost: float
    delta_developmental_index: float
    delta_specialists: int
    delta_reflexes: int
    delta_adaptation_iters: int
    regime: str


class GrowthTelemetryTracker:
    """Computes Glion's Developmental Efficiency Index G(t), detects bloat vs. myelination, and persists JSONL ledgers."""

    EPSILON_COST = 0.05

    @classmethod
    def compute_developmental_index(
        cls,
        ladder_accuracy: float,
        mean_metabolic_cost: float,
        calibration_error: float,
        forgetting_rate: float,
    ) -> float:
        """Compute G(t) = [A_ladder / (mean_cost + 0.05)] * (1 - ECE) * (1 - Forgetting)."""
        acc = min(1.0, max(0.0, ladder_accuracy))
        cost = max(0.0, mean_metabolic_cost)
        ece = min(1.0, max(0.0, calibration_error))
        forg = min(1.0, max(0.0, forgetting_rate))
        return (acc / (cost + cls.EPSILON_COST)) * (1.0 - ece) * (1.0 - forg)

    @classmethod
    def capture(
        cls,
        organism: DevelopmentalOrganism,
        version: str,
        stage_label: str,
        ladder_accuracy: float,
        mean_metabolic_cost: float,
        calibration_error: float = 0.0,
        forgetting_rate: float = 0.0,
        adaptation_iters: int = 1,
        spawned_total: int = 0,
        graduated_total: int = 0,
    ) -> GrowthSnapshot:
        """Extract live structural/chemical parameters from a DevelopmentalOrganism and compute G(t)."""
        mean_ado = sum(organism.field.get(d, "ADO") for d in organism.domains) / max(1, len(organism.domains))
        grad_yield = (graduated_total / spawned_total) if spawned_total > 0 else 1.0
        g_idx = cls.compute_developmental_index(
            ladder_accuracy=ladder_accuracy,
            mean_metabolic_cost=mean_metabolic_cost,
            calibration_error=calibration_error,
            forgetting_rate=forgetting_rate,
        )
        return GrowthSnapshot(
            version=version,
            stage_label=stage_label,
            tick=organism.tick_count,
            active_specialists=len(organism.socket_pool._sockets),
            active_layers=organism.layers_active,
            compiled_reflexes=len(organism.plan_cache),
            counterexamples=len(organism.socket_pool.counterexamples),
            graduation_yield=grad_yield,
            mean_ado=mean_ado,
            mean_metabolic_cost=mean_metabolic_cost,
            ladder_accuracy=ladder_accuracy,
            calibration_error=calibration_error,
            forgetting_rate=forgetting_rate,
            adaptation_iters=adaptation_iters,
            developmental_index=g_idx,
        )

    @staticmethod
    def classify_regime(prev: GrowthSnapshot, curr: GrowthSnapshot) -> str:
        """Distinguish healthy myelination and exploration expansion from structural bloat or forgetting."""
        if curr.forgetting_rate > 0.05 or curr.ladder_accuracy < prev.ladder_accuracy - 0.05:
            return "REGRESSION_FORGETTING"

        grew_structure = (
            curr.active_specialists > prev.active_specialists
            or curr.active_layers > prev.active_layers
            or curr.compiled_reflexes > prev.compiled_reflexes
        )
        improved_acc = curr.ladder_accuracy > prev.ladder_accuracy + 1e-6
        reduced_cost = curr.mean_metabolic_cost < prev.mean_metabolic_cost - 1e-6
        improved_g = curr.developmental_index > prev.developmental_index + 1e-6

        if (improved_acc or curr.ladder_accuracy >= prev.ladder_accuracy - 1e-6) and reduced_cost and improved_g:
            return "HEALTHY_MYELINATION"
        if grew_structure and improved_acc:
            return "EXPLORATION_EXPANSION"
        if grew_structure and not improved_acc and not improved_g:
            return "BLOAT_WARNING"
        if improved_g:
            return "HEALTHY_MYELINATION"
        return "STEADY_PLATEAU"

    @classmethod
    def compare_against_baseline(cls, baseline: GrowthSnapshot, current: GrowthSnapshot) -> GrowthDelta:
        """Compute exact developmental deltas relative to a frozen baseline snapshot (e.g., v1.0.0)."""
        return GrowthDelta(
            baseline_label=f"{baseline.version}:{baseline.stage_label}",
            current_label=f"{current.version}:{current.stage_label}",
            delta_accuracy=current.ladder_accuracy - baseline.ladder_accuracy,
            delta_cost=current.mean_metabolic_cost - baseline.mean_metabolic_cost,
            delta_developmental_index=current.developmental_index - baseline.developmental_index,
            delta_specialists=current.active_specialists - baseline.active_specialists,
            delta_reflexes=current.compiled_reflexes - baseline.compiled_reflexes,
            delta_adaptation_iters=current.adaptation_iters - baseline.adaptation_iters,
            regime=cls.classify_regime(baseline, current),
        )

    @staticmethod
    def append_ledger(ledger_path: str | Path, snapshot: GrowthSnapshot) -> Path:
        """Append a GrowthSnapshot as a single JSON line to a persistent local growth ledger."""
        path = Path(ledger_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(asdict(snapshot), sort_keys=True) + "\n")
        return path

    @staticmethod
    def load_ledger(ledger_path: str | Path) -> List[GrowthSnapshot]:
        """Load all GrowthSnapshot records in chronological order from a JSONL growth ledger."""
        path = Path(ledger_path)
        if not path.exists():
            return []
        records: List[GrowthSnapshot] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            data: Dict[str, object] = json.loads(line)
            records.append(GrowthSnapshot(**data))  # type: ignore[arg-type]
        return records

    @classmethod
    def render_growth_markdown(cls, snapshots: Sequence[GrowthSnapshot]) -> str:
        """Render a longitudinal developmental growth table suitable for HF Model Cards or local logs."""
        lines = [
            "## Glion Developmental Growth Curve",
            "",
            "| Stage | Version | Specs / Reflexes | Ladder Acc | Mean Cost | G(t) Index | Regime |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
        ]
        for idx, s in enumerate(snapshots):
            regime = "BASELINE" if idx == 0 else cls.classify_regime(snapshots[idx - 1], s)
            lines.append(
                f"| {s.stage_label} | {s.version} | {s.active_specialists} / {s.compiled_reflexes} | "
                f"{s.ladder_accuracy:.1%} | {s.mean_metabolic_cost:.3f} | {s.developmental_index:.2f} | {regime} |"
            )
        return "\n".join(lines) + "\n"
