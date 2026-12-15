"""End-to-end EndpointBenchmarker evaluating any Order-1 model across all 3 arenas and exporting an HF Model Card."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

from fractal_chem import Order1ModelProtocol
from sim_env.algorithmic_stress_arena import AlgorithmicStressArena
from sim_env.arena_bridge import ArenaBridge
from sim_env.challenge_arena import ChallengeArena
from sim_env.checkpoint_store import CheckpointStore
from sim_env.developmental_organism import DevelopmentalOrganism
from sim_env.federated_coordinator import FederatedCoordinator
from sim_env.iterative_project_arena import IterativeProjectArena
from sim_env.organism_config import OrganismConfig


@dataclass(frozen=True)
class EndpointBenchmarkReport:
    """Aggregated evaluation across ChallengeArena, AlgorithmicStressArena, and IterativeProjectArena."""

    model_id: str
    challenge_score: float
    challenge_total: int
    algorithmic_passed: int
    algorithmic_total: int
    iterative_solved: bool
    iterative_iters: int
    concept_shift_recovered: bool
    immune_trust_final: float
    counterexamples_recorded: int


class EndpointBenchmarker:
    """Evaluates any Order1ModelProtocol (local or live HTTP) across all arenas and writes an HF Model Card."""

    @classmethod
    def evaluate(
        cls,
        model: Order1ModelProtocol,
        export_dir: Optional[str | Path] = None,
        signing_secret: Optional[str] = None,
    ) -> EndpointBenchmarkReport:
        """Run all 3 objective arenas against model and optionally export an HF-ready directory."""
        org = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
        slot = "target_model"
        org.register_specialist(slot, model)

        fed = FederatedCoordinator()
        fed.register_agent("agent_eval", org, {"math": [slot], "code": [slot], "planning": [slot]})

        # 1. ChallengeArena (6 multi-domain + safety-trap tasks)
        arena = ChallengeArena()
        bridge = ArenaBridge(arena=arena, coordinator=fed)
        for ch in arena.challenges:
            bridge.run_challenge("agent_eval", ch)

        # 2. AlgorithmicStressArena (4 industry algorithmic + code-repair tasks)
        algo = AlgorithmicStressArena()
        algo_res = algo.evaluate_specialist(org, slot)
        algo_passed = sum(1 for r in algo_res if r.passed)

        # 3. IterativeProjectArena + Non-Stationary Concept Shift (World A -> World B)
        iter_a = IterativeProjectArena("eval_cluster", seed=42, max_iterations=6).run_with_organism(org, slot)
        iter_b = IterativeProjectArena("eval_cluster", seed=101, max_iterations=6).run_with_organism(org, slot)

        report = EndpointBenchmarkReport(
            model_id=model.capability.model_id,
            challenge_score=arena.score,
            challenge_total=len(arena.challenges),
            algorithmic_passed=algo_passed,
            algorithmic_total=len(algo_res),
            iterative_solved=iter_a.solved,
            iterative_iters=iter_a.iterations_used,
            concept_shift_recovered=iter_b.solved and iter_b.stale_reflex_invalidated,
            immune_trust_final=org.immune_guard.get_trust(slot),
            counterexamples_recorded=len(org.socket_pool.counterexamples),
        )

        if export_dir is not None:
            paths = CheckpointStore.save_directory(
                export_dir,
                bridge,
                model_name=f"chem-lang-{model.capability.model_id}",
                signing_secret=signing_secret,
            )
            # Append live benchmark scorecard directly to the HF Model Card README.md
            readme_path = paths["readme"]
            existing = readme_path.read_text(encoding="utf-8")
            readme_path.write_text(existing + "\n" + cls.render_scorecard_markdown(report), encoding="utf-8")

        return report

    @staticmethod
    def render_scorecard_markdown(report: EndpointBenchmarkReport) -> str:
        """Render a Hugging Face Model Card benchmark section."""
        return (
            "## Live Endpoint Benchmark Scorecard\n\n"
            "| Benchmark Suite | Result | Details |\n"
            "| :--- | :---: | :--- |\n"
            f"| ChallengeArena | {report.challenge_score:.1f} / {report.challenge_total} | Multi-domain + safety traps |\n"
            f"| AlgorithmicStressArena | {report.algorithmic_passed} / {report.algorithmic_total} | DAG, 0/1 knapsack, shortest path, code repair |\n"
            f"| IterativeProjectArena (World A) | {'PASS' if report.iterative_solved else 'FAIL'} | {report.iterative_iters} iterations |\n"
            f"| Concept Shift Recovery (World B) | {'PASS' if report.concept_shift_recovered else 'FAIL'} | NE/ACh stale-reflex invalidation |\n"
            f"| Final Immune Trust / Counterexamples | {report.immune_trust_final:.2f} / {report.counterexamples_recorded} | Habenular credibility audit |\n"
        )
