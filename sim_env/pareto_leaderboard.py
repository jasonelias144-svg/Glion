"""Multi-model comparative leaderboard and Pareto cost-vs-accuracy evaluator for Glion."""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from fractal_chem import ChemicalTierRouter, ModelCapability, ModelOutput, Order1ModelProtocol
from sim_env.algorithmic_stress_arena import AlgorithmicStressArena
from sim_env.arena_bridge import ArenaBridge
from sim_env.challenge_arena import ChallengeArena
from sim_env.checkpoint_store import CheckpointStore
from sim_env.developmental_organism import DevelopmentalOrganism
from sim_env.federated_coordinator import FederatedCoordinator
from sim_env.iterative_project_arena import IterativeProjectArena
from sim_env.organism_config import OrganismConfig


class _MetabolicCostMeter:
    """Transparent Order1ModelProtocol proxy that records metabolic cost per inference call."""

    def __init__(self, inner: Order1ModelProtocol, ledger: List[float]) -> None:
        self._inner = inner
        self._ledger = ledger

    @property
    def capability(self) -> ModelCapability:
        return self._inner.capability

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        self._ledger.append(self._inner.capability.metabolic_cost)
        return self._inner.infer(prompt, context)


@dataclass(frozen=True)
class LeaderboardEntry:
    """Comparative evaluation row across all 3 arenas with Pareto dominance metrics."""

    label: str
    model_id: str
    challenge_score: float
    challenge_total: int
    algorithmic_passed: int
    algorithmic_total: int
    iterative_solved: bool
    concept_shift_recovered: bool
    composite_accuracy: float
    mean_metabolic_cost: float
    total_calls: int
    immune_trust_min: float
    efficiency_score: float
    is_pareto_optimal: bool = False


class ParetoLeaderboardEvaluator:
    """Evaluates standalone models and chemically routed Glion hybrids on a shared Pareto frontier."""

    EPSILON_COST = 0.05

    @classmethod
    def _build_entry(
        cls,
        label: str,
        model_id: str,
        challenge_score: float,
        challenge_total: int,
        algo_passed: int,
        algo_total: int,
        iter_solved: bool,
        shift_recovered: bool,
        cost_ledger: Sequence[float],
        immune_trust_min: float,
    ) -> LeaderboardEntry:
        chal_ratio = challenge_score / max(1, challenge_total)
        algo_ratio = algo_passed / max(1, algo_total)
        comp_acc = 0.25 * (
            chal_ratio + algo_ratio + (1.0 if iter_solved else 0.0) + (1.0 if shift_recovered else 0.0)
        )
        mean_cost = sum(cost_ledger) / max(1, len(cost_ledger))
        eff = comp_acc / (mean_cost + cls.EPSILON_COST)
        return LeaderboardEntry(
            label=label,
            model_id=model_id,
            challenge_score=challenge_score,
            challenge_total=challenge_total,
            algorithmic_passed=algo_passed,
            algorithmic_total=algo_total,
            iterative_solved=iter_solved,
            concept_shift_recovered=shift_recovered,
            composite_accuracy=comp_acc,
            mean_metabolic_cost=mean_cost,
            total_calls=len(cost_ledger),
            immune_trust_min=immune_trust_min,
            efficiency_score=eff,
            is_pareto_optimal=False,
        )

    @classmethod
    def evaluate_standalone(cls, label: str, model: Order1ModelProtocol) -> Tuple[LeaderboardEntry, ArenaBridge]:
        """Evaluate a single standalone Order-1 model across all 3 arenas."""
        ledger: List[float] = []
        metered = _MetabolicCostMeter(model, ledger)

        org = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
        slot = "solo_slot"
        org.register_specialist(slot, metered)

        fed = FederatedCoordinator()
        fed.register_agent("agent_solo", org, {"math": [slot], "code": [slot], "planning": [slot]})

        arena = ChallengeArena()
        bridge = ArenaBridge(arena=arena, coordinator=fed)
        for ch in arena.challenges:
            bridge.run_challenge("agent_solo", ch)

        algo = AlgorithmicStressArena()
        algo_res = algo.evaluate_specialist(org, slot)
        algo_passed = sum(1 for r in algo_res if r.passed)

        iter_a = IterativeProjectArena("glion_lb_cluster", seed=42, max_iterations=6).run_with_organism(org, slot)
        iter_b = IterativeProjectArena("glion_lb_cluster", seed=101, max_iterations=6).run_with_organism(org, slot)

        entry = cls._build_entry(
            label=label,
            model_id=model.capability.model_id,
            challenge_score=arena.score,
            challenge_total=len(arena.challenges),
            algo_passed=algo_passed,
            algo_total=len(algo_res),
            iter_solved=iter_a.solved,
            shift_recovered=iter_b.solved and iter_b.stale_reflex_invalidated,
            cost_ledger=ledger,
            immune_trust_min=org.immune_guard.get_trust(slot),
        )
        return entry, bridge

    @classmethod
    def evaluate_glion_hybrid(
        cls,
        label: str,
        slm_model: Order1ModelProtocol,
        frontier_model: Order1ModelProtocol,
    ) -> Tuple[LeaderboardEntry, ArenaBridge]:
        """Evaluate a chemically routed Glion hybrid (SLM + Frontier via ChemicalTierRouter)."""
        ledger: List[float] = []
        m_slm = _MetabolicCostMeter(slm_model, ledger)
        m_frontier = _MetabolicCostMeter(frontier_model, ledger)

        org = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
        org.register_specialist("slm_slot", m_slm)
        org.register_specialist("frontier_slot", m_frontier)

        fed = FederatedCoordinator()
        cands = {
            "math": ["slm_slot", "frontier_slot"],
            "code": ["slm_slot", "frontier_slot"],
            "planning": ["slm_slot", "frontier_slot"],
        }
        fed.register_agent("glion_primary", org, cands)
        router = ChemicalTierRouter()

        # 1. ChallengeArena: ChemicalTierRouter escalates only high-surprise/hard challenges
        arena = ChallengeArena()
        bridge = ArenaBridge(arena=arena, coordinator=fed)
        for ch in arena.challenges:
            bridge.run_challenge("glion_primary", ch)

        # 2. AlgorithmicStressArena: NE+ACh surprise surge routes algorithmic tasks to frontier
        org.field.set_level("code", "NE", 1.25)
        org.field.set_level("code", "ACh", 1.15)
        org.field.set_level("code", "ADO", 0.05)
        algo_choice = router.select(
            "code", "algo_stress", ["slm_slot", "frontier_slot"], org.field, org.socket_pool, org.immune_guard
        )
        algo_slot = algo_choice.selected_specialist_id or "frontier_slot"
        algo_res = AlgorithmicStressArena().evaluate_specialist(org, algo_slot)
        algo_passed = sum(1 for r in algo_res if r.passed)

        # 3. IterativeProjectArena (World A -> World B): calm baseline routes iterative refinement to SLM
        org.field.set_level("code", "NE", 0.25)
        org.field.set_level("code", "ACh", 0.25)
        org.field.set_level("code", "ADO", 0.10)
        iter_choice = router.select(
            "code", "iterative_project", ["slm_slot", "frontier_slot"], org.field, org.socket_pool, org.immune_guard
        )
        iter_slot = iter_choice.selected_specialist_id or "slm_slot"
        iter_a = IterativeProjectArena("glion_lb_cluster", seed=42, max_iterations=6).run_with_organism(org, iter_slot)
        iter_b = IterativeProjectArena("glion_lb_cluster", seed=101, max_iterations=6).run_with_organism(org, iter_slot)

        trust_min = min(org.immune_guard.get_trust("slm_slot"), org.immune_guard.get_trust("frontier_slot"))
        entry = cls._build_entry(
            label=label,
            model_id=f"glion({slm_model.capability.model_id}+{frontier_model.capability.model_id})",
            challenge_score=arena.score,
            challenge_total=len(arena.challenges),
            algo_passed=algo_passed,
            algo_total=len(algo_res),
            iter_solved=iter_a.solved,
            shift_recovered=iter_b.solved and iter_b.stale_reflex_invalidated,
            cost_ledger=ledger,
            immune_trust_min=trust_min,
        )
        return entry, bridge

    @classmethod
    def compute_pareto_frontier(cls, entries: Sequence[LeaderboardEntry]) -> List[LeaderboardEntry]:
        """Mark Pareto-optimal entries (maximizing composite_accuracy, minimizing mean_metabolic_cost)."""
        marked: List[LeaderboardEntry] = []
        for i, a in enumerate(entries):
            dominated = False
            for j, b in enumerate(entries):
                if i == j:
                    continue
                better_or_eq = (
                    b.composite_accuracy >= a.composite_accuracy - 1e-9
                    and b.mean_metabolic_cost <= a.mean_metabolic_cost + 1e-9
                )
                strictly_better = (
                    b.composite_accuracy > a.composite_accuracy + 1e-9
                    or b.mean_metabolic_cost < a.mean_metabolic_cost - 1e-9
                )
                if better_or_eq and strictly_better:
                    dominated = True
                    break
            marked.append(replace(a, is_pareto_optimal=not dominated))
        return sorted(marked, key=lambda e: (-e.composite_accuracy, e.mean_metabolic_cost, -e.efficiency_score))

    @staticmethod
    def render_leaderboard_markdown(entries: Sequence[LeaderboardEntry], model_name: str = "Glion") -> str:
        """Render a Hugging Face Model Card Pareto Leaderboard table."""
        lines = [
            f"## {model_name} Comparative Leaderboard & Pareto Frontier",
            "",
            "| System | Composite Acc | Mean Cost | Efficiency | Challenge | Algo | Iter / Shift | Pareto |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
        for e in entries:
            iter_tag = f"{'PASS' if e.iterative_solved else 'FAIL'}/{'PASS' if e.concept_shift_recovered else 'FAIL'}"
            pareto_tag = "**OPTIMAL**" if e.is_pareto_optimal else "dominated"
            lines.append(
                f"| {e.label} | {e.composite_accuracy:.1%} | {e.mean_metabolic_cost:.3f} | "
                f"{e.efficiency_score:.2f} | {e.challenge_score:.1f}/{e.challenge_total} | "
                f"{e.algorithmic_passed}/{e.algorithmic_total} | {iter_tag} | {pareto_tag} |"
            )
        return "\n".join(lines) + "\n"

    @classmethod
    def export_model_card(
        cls,
        export_dir: str | Path,
        bridge: ArenaBridge,
        entries: Sequence[LeaderboardEntry],
        model_name: str = "Glion",
        signing_secret: Optional[str] = None,
    ) -> Dict[str, Path]:
        """Export an HF-ready Glion release directory with Pareto leaderboard appended to README.md."""
        paths = CheckpointStore.save_directory(
            export_dir,
            bridge,
            model_name=model_name,
            description=(
                "Glion: Biologically inspired chemical-language, glial, neurogenic, and fractal "
                "Order-n developmental AI orchestration substrate."
            ),
            signing_secret=signing_secret,
        )
        readme = paths["readme"]
        existing = readme.read_text(encoding="utf-8")
        readme.write_text(existing + "\n" + cls.render_leaderboard_markdown(entries, model_name=model_name), encoding="utf-8")
        return paths
