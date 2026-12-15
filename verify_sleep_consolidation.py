"""Verification suite for A2A-triggered NREM replay compression and REM cross-domain recombination."""

from __future__ import annotations

from chem_lang import ChemicalField, CoreLexicon
from unified_glial import (
    EpisodicTrace,
    GapJunctionNetwork,
    SleepConsolidator,
    StoredFact,
    UnifiedGlialMemorySystem,
)


def run_verification() -> None:
    junctions = GapJunctionNetwork(max_hops=1)
    junctions.connect("code", "math", conductance=0.60)
    glial = UnifiedGlialMemorySystem(junctions=junctions)
    glial.add_fact(StoredFact("f_code", "code", "factual", "sparse matrix multiply", confidence=0.90, utility=0.85))
    glial.add_fact(StoredFact("f_stale", "code", "factual", "old debug print", confidence=0.60, utility=0.15))
    glial.add_fact(StoredFact("f_math", "math", "factual", "graph laplacian eigenvalues", confidence=0.92, utility=0.90))

    field = ChemicalField(["code", "math"], CoreLexicon.DEFAULT_TAUS)
    field.set_level("code", "ADO", 1.10)  # Sustained fatigue crosses A2A threshold

    # Fatigued receptor to verify glymphatic resensitization
    recs = CoreLexicon.default_receptors()
    recs["alpha1"].surface_fraction = 0.25

    traces = [
        EpisodicTrace("optimize diffusion", "code", "use_csr_laplacian_step", da_gain=0.95, steps_used=4),
        EpisodicTrace("trivial echo", "code", "return_input", da_gain=0.20, steps_used=1),
    ]
    plan_cache: dict[str, str] = {}

    def shadow_verifier(a: str, b: str) -> float:
        # Approves coherent sparse-matrix + graph-laplacian synthesis; rejects unrelated combos
        return 0.88 if ("matrix" in a and "laplacian" in b) else 0.20

    consolidator = SleepConsolidator()
    assert consolidator.should_sleep(field, "code")

    report = consolidator.run_sleep_cycle(
        field=field,
        domain="code",
        glial_memory=glial,
        traces=traces,
        shadow_verifier=shadow_verifier,
        plan_cache=plan_cache,
        receptors_to_restore=[recs["alpha1"]],
    )

    assert report.replayed_plans == ["optimize diffusion"]
    assert plan_cache["optimize diffusion"] == "use_csr_laplacian_step"
    assert "f_stale" in report.pruned_fact_ids
    assert report.rem_insights_promoted == ["rem_f_code_f_math"]
    assert report.ado_after < report.ado_before * 0.40
    assert recs["alpha1"].surface_fraction == 1.0
    assert not consolidator.should_sleep(field, "code")

    print(
        f"[PASS] NREM: replayed={report.replayed_plans}, pruned={report.pruned_fact_ids}, "
        f"ADO washout {report.ado_before:.2f} -> {report.ado_after:.2f}, receptor R restored to {recs['alpha1'].surface_fraction:.1f}"
    )
    print(
        f"[PASS] REM:  tested={report.rem_hypotheses_tested}, promoted={report.rem_insights_promoted} "
        f"('{glial.facts['rem_f_code_f_math'].content}')"
    )
    print("All SleepConsolidator NREM/REM checks passed.")


if __name__ == "__main__":
    run_verification()
