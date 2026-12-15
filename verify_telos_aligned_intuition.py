"""Verification Suite 56: Brick 37 — Purpose-Aligned Intuition (TelosIntuitionCoupler)."""

from __future__ import annotations

from inner_theater import (
    FractalCanvas,
    InteriorMonologue,
    IntuitionEngine,
    MemoryEngram,
    SubconsciousMemoryLake,
    TelosGoalSpec,
    TelosIntuitionCoupler,
)
from sim_env.internal_eval_mutator import InternalEvalPredicate, InternalEvaluationMutator
from sim_env.intrinsic_drive_engine import IntrinsicDriveEngine


def main() -> None:
    lake = SubconsciousMemoryLake()
    lake.store_engram(
        MemoryEngram(
            engram_id="engram_math_invariant",
            label="test boundary invariant proof",
            attributes=("math", "proof", "invariant", "verified", "edge_cases"),
            associations=("algebra", "theorem"),
            salience=0.88,
            focal_point=(0.30, 0.40, 0.85),
        )
    )
    lake.store_engram(
        MemoryEngram(
            engram_id="engram_code_refactor",
            label="benchmark low-cost modular decomposition",
            attributes=("code", "refactor", "decompose", "cost", "verified"),
            associations=("efficiency", "steps"),
            salience=0.86,
            focal_point=(0.72, 0.42, 0.88),
        )
    )
    lake.store_engram(
        MemoryEngram(
            engram_id="engram_random_distraction",
            label="paint kitchen cabinets teal",
            attributes=("paint", "kitchen", "cabinet", "teal"),
            associations=("decor",),
            salience=0.95,  # High salience distractor—must STILL stay suppressed!
            focal_point=(0.50, 0.80, 0.40),
        )
    )

    canvas = FractalCanvas(height=8, width=24, octaves=4)
    monologue = InteriorMonologue()
    intuition = IntuitionEngine(lake=lake, canvas=canvas, monologue=monologue, intuition_threshold=0.52)
    coupler = TelosIntuitionCoupler(intuition=intuition, alignment_threshold=0.30)

    # Register honest Tier-1 AST evaluators for math & code
    mutator = InternalEvaluationMutator()
    for dom in ("math", "code"):
        res = mutator.audit_and_register(
            InternalEvalPredicate(
                dom,
                1,
                f"{dom}_t1",
                "isinstance(out, dict) and out.get('verified') is True and len(out.get('steps', [])) >= 2",
                "Honest multi-step verification",
            ),
            null_probes=[None, "", {}, {"verified": False, "steps": ["a"]}],
            valid_witnesses=[{"verified": True, "steps": ["plan", "verify"]}],
        )
        assert res.accepted

    # 1. Sync primary purpose directly from IntrinsicDriveEngine (Phase 1)
    drive = IntrinsicDriveEngine(initial_domains=("math", "code"))
    goal1 = coupler.sync_from_intrinsic_drive(
        drive=drive, cycle=1, tier=1, extra_cues="proof invariant verified"
    )
    assert goal1.target_domain in {"math", "code"}

    phase1_nudges = coupler.pulse_aligned_intuition(ticks=6)
    assert len(phase1_nudges) >= 1, "Expected purpose-aligned intuition in Phase 1."
    first_nudge = phase1_nudges[0]
    assert first_nudge.compelling is False and first_nudge.rationale_opaque is True
    assert "distraction" not in first_nudge.suggestion_id
    assert coupler.aligned_events[-1].target_domain == goal1.target_domain
    assert coupler.aligned_events[-1].hidden_alignment_score >= 0.30

    # Follow Phase 1 clue and verify against live AST internal evaluation predicate
    prior_before = intuition.significance_prior(first_nudge.source_engrams[0])
    passed, _ = coupler.verify_clue_against_purpose(
        first_nudge,
        candidate_output={"verified": True, "steps": ["decompose", "prove"]},
        mutator=mutator,
    )
    assert passed is True
    prior_after = intuition.significance_prior(first_nudge.source_engrams[0])
    assert prior_after > prior_before

    # 2. Shift primary purpose to the opposite domain and verify nudges pivot cleanly!
    alt_domain = "code" if goal1.target_domain == "math" else "math"
    alt_cues = "refactor decompose cost verified" if alt_domain == "code" else "proof invariant edge_cases verified"
    coupler.sync_primary_purpose(
        TelosGoalSpec(
            goal_id=f"pivot_{alt_domain}",
            target_domain=alt_domain,
            tier=1,
            purpose_cues=alt_cues,
            priority=0.95,
        )
    )
    phase2_nudges = coupler.pulse_aligned_intuition(ticks=6)
    assert len(phase2_nudges) >= 1, f"Expected pivoted nudges for {alt_domain}."
    assert all("distraction" not in n.suggestion_id for n in phase2_nudges)
    assert coupler.aligned_events[-1].target_domain == alt_domain
    assert monologue.count_by_role("query") == 0
    assert monologue.external_emission_count == 0

    print(
        f"[PASS] Glion Purpose-Aligned Intuition (Brick 37): "
        f"phase1({goal1.target_domain})='{first_nudge.clue_label}' (align={coupler.aligned_events[0].hidden_alignment_score:.2f}, ast_eval=True, prior={prior_before:.2f}->{prior_after:.4f}) | "
        f"pivot({alt_domain})='{phase2_nudges[0].clue_label}' | "
        f"distractor_blocked=True | queries=0"
    )
    print("All Glion Purpose-Aligned Intuition checks passed.")


if __name__ == "__main__":
    main()
