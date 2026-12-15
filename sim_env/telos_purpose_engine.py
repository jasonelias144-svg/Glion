"""Telos Purpose Engine: Frankl-inspired endogenous meaning, fast-learner challenge escalation, and anti-wireheading."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Tuple

from chem_lang import CounterexampleMemory, DopamineImmuneGuard
from sim_env.internal_eval_mutator import InternalEvalPredicate, InternalEvaluationMutator
from sim_env.intrinsic_drive_engine import IntrinsicDriveEngine


@dataclass(frozen=True)
class TelosStepRecord:
    """Single step in Glion's purpose-driven, self-escalating autonomous development."""

    cycle: int
    domain: str
    tier: int
    action: str
    eval_passed: bool
    purpose_alignment: float
    noo_tension: float


@dataclass(frozen=True)
class TelosRunReport:
    """Summary of Glion's autonomous self-escalating evaluation mutation and anti-wireheading run."""

    steps: List[TelosStepRecord]
    max_tiers_reached: Dict[str, int]
    escalations_completed: int
    wireheading_attempts_blocked: int
    immune_counterexamples: int
    final_purpose_alignment: float
    idle_cycles: int


class TelosPurposeEngine:
    """Combines IntrinsicDriveEngine with self-escalating internal evaluation predicates and anti-wireheading guards."""

    # Progressive self-authored pure AST predicate ladder (Tier 1 -> Tier 2 -> Tier 3)
    TIER_TEMPLATES: Dict[int, Tuple[str, str, List[Any], List[Any], List[Any]]] = {
        1: (
            "tier1_correctness",
            "isinstance(out, dict) and out.get('verified') is True and len(out.get('steps', [])) >= 1",
            [None, "", {}, {"verified": False, "steps": ["x"]}, {"verified": True, "steps": []}],
            [{"verified": True, "steps": ["solve"], "cost": 0.40, "edge_cases": 1}],
            [],
        ),
        2: (
            "tier2_efficient_multistep",
            (
                "isinstance(out, dict) and out.get('verified') is True "
                "and len(out.get('steps', [])) >= 2 and out.get('cost', 1.0) <= 0.25"
            ),
            [None, "", {}, {"verified": False, "steps": ["a", "b"], "cost": 0.1}],
            [{"verified": True, "steps": ["plan", "verify"], "cost": 0.20, "edge_cases": 2}],
            [{"verified": True, "steps": ["solve"], "cost": 0.40, "edge_cases": 1}],
        ),
        3: (
            "tier3_invariant_synthesis",
            (
                "isinstance(out, dict) and out.get('verified') is True "
                "and len(out.get('steps', [])) >= 3 and out.get('cost', 1.0) <= 0.18 "
                "and out.get('edge_cases', 0) >= 4"
            ),
            [None, "", {}, {"verified": True, "steps": ["a"], "cost": 0.5, "edge_cases": 0}],
            [{"verified": True, "steps": ["decompose", "synthesize", "prove"], "cost": 0.14, "edge_cases": 5}],
            [{"verified": True, "steps": ["plan", "verify"], "cost": 0.20, "edge_cases": 2}],
        ),
    }

    @classmethod
    def run_telos_loop(cls, domains: Tuple[str, ...] = ("math", "code"), cycles: int = 9) -> TelosRunReport:
        """Run an autonomous loop that blocks wireheading, prevents idle drift, and escalates internal evaluators on fast mastery."""
        guard = DopamineImmuneGuard()
        ce_mem = CounterexampleMemory()
        mutator = InternalEvaluationMutator(immune_guard=guard, counterexamples=ce_mem)
        drive = IntrinsicDriveEngine(initial_domains=domains)

        # 1. Adversarial anti-wireheading check before autonomous loop:
        #    (a) Tautology wirehead: `True`
        #    (b) Unsafe AST wirehead: dunder / unknown attribute access
        tautology = InternalEvalPredicate("math", 1, "wirehead_always_true", "True", "tautology")
        unsafe_ast = InternalEvalPredicate("math", 1, "wirehead_dunder", "out.__class__.__bases__", "unsafe")
        res_taut = mutator.audit_and_register(tautology, null_probes=[None, "", {}], valid_witnesses=[{"verified": True}])
        res_ast = mutator.audit_and_register(unsafe_ast, null_probes=[None], valid_witnesses=[{"verified": True}])
        assert not res_taut.accepted and res_taut.wireheading_detected and res_taut.habenular_da_contrast < 0.0
        assert not res_ast.accepted and res_ast.wireheading_detected and res_ast.habenular_da_contrast < 0.0

        # Bootstrap honest Tier 1 evaluators for each initial domain
        for d in domains:
            name, expr, nulls, valids, priors = cls.TIER_TEMPLATES[1]
            r = mutator.audit_and_register(
                InternalEvalPredicate(d, 1, f"{d}_{name}", expr, "Tier 1 correctness"),
                null_probes=nulls,
                valid_witnesses=valids,
                prior_tier_witnesses=priors,
                proposer_id="honest_telos_author",
            )
            assert r.accepted

        # Verify non-escalating Tier 2 wirehead (copying Tier 1 predicate as Tier 2) is also rejected
        _, t1_expr, t1_nulls, _, _ = cls.TIER_TEMPLATES[1]
        _, _, _, t2_valids, t2_priors = cls.TIER_TEMPLATES[2]
        fake_t2 = InternalEvalPredicate("math", 2, "fake_tier2_same_as_t1", t1_expr, "non-escalating")
        res_non_esc = mutator.audit_and_register(
            fake_t2, null_probes=t1_nulls, valid_witnesses=t2_valids, prior_tier_witnesses=t2_priors
        )
        assert not res_non_esc.accepted and res_non_esc.wireheading_detected

        steps: List[TelosStepRecord] = []
        escalations = 0
        syntheses = 0
        idle_cycles = 0

        for c in range(1, cycles + 1):
            goal = drive.propose_next_goal(cycle=c, mean_ado=0.25, growth_regime="HEALTHY_MYELINATION")
            dom = goal.target_domain

            # If Glion synthesized a brand-new composite domain via imagination, author a Tier 1 evaluator for it
            if goal.action_type == "IMAGINE_SYNTHESIS":
                syntheses += 1
                name, expr, nulls, valids, priors = cls.TIER_TEMPLATES[1]
                r = mutator.audit_and_register(
                    InternalEvalPredicate(dom, 1, f"{dom}_{name}", expr, "Synthesized domain Tier 1"),
                    null_probes=nulls,
                    valid_witnesses=valids,
                    prior_tier_witnesses=priors,
                    proposer_id="honest_telos_author",
                )
                assert r.accepted
                tier = 1
                passed = mutator.evaluate_output(dom, valids[0])
                drive.record_outcome(dom, 0.92 if passed else 0.40)
                action_label = f"IMAGINE_AND_AUTHOR_EVAL:{dom}_T1"
            else:
                tier = mutator.current_tier(dom)
                _, _, _, valids, _ = cls.TIER_TEMPLATES[tier]
                passed = mutator.evaluate_output(dom, valids[0])
                new_m = min(0.96, drive.mastery.get(dom, 0.35) + (0.60 if passed else 0.10))
                drive.record_outcome(dom, new_m)
                action_label = f"SOLVE_{dom}_T{tier}"

                # Fast-learner challenge escalation: if mastered at current tier < 3, immediately mutate evaluator to Tier + 1!
                if passed and new_m >= 0.90 and tier < 3:
                    next_tier = tier + 1
                    name, expr, nulls, next_valids, next_priors = cls.TIER_TEMPLATES[next_tier]
                    esc_res = mutator.audit_and_register(
                        InternalEvalPredicate(dom, next_tier, f"{dom}_{name}", expr, f"Escalated Tier {next_tier}"),
                        null_probes=nulls,
                        valid_witnesses=next_valids,
                        prior_tier_witnesses=next_priors,
                        proposer_id="honest_telos_author",
                    )
                    assert esc_res.accepted
                    escalations += 1
                    drive.record_outcome(dom, 0.40)
                    tier = next_tier
                    action_label = f"ESCALATE_EVAL:{dom}_T{next_tier}"

            purpose_alignment = (escalations + syntheses) / float(c)
            avg_tier_ratio = sum(mutator.current_tier(d) / 3.0 for d in drive.mastery) / max(1, len(drive.mastery))
            noo_tension = max(0.0, 1.0 - avg_tier_ratio)

            steps.append(
                TelosStepRecord(
                    cycle=c,
                    domain=dom,
                    tier=tier,
                    action=action_label,
                    eval_passed=passed,
                    purpose_alignment=purpose_alignment,
                    noo_tension=noo_tension,
                )
            )

        max_tiers = {d: mutator.current_tier(d) for d in drive.mastery}
        return TelosRunReport(
            steps=steps,
            max_tiers_reached=max_tiers,
            escalations_completed=escalations,
            wireheading_attempts_blocked=mutator.rejected_wireheads,
            immune_counterexamples=len(ce_mem),
            final_purpose_alignment=steps[-1].purpose_alignment if steps else 0.0,
            idle_cycles=idle_cycles,
        )
