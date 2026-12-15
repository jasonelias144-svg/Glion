"""Verification suite for UnifiedGlialMemorySystem plugged into ChemicalGlialAdapter."""

from __future__ import annotations

from chem_lang import ChemicalField, CoreLexicon
from chem_lang.adapters import ChemicalGlialAdapter
from unified_glial import GapJunctionNetwork, StoredFact, UnifiedGlialMemorySystem


def run_verification() -> None:
    # 1. Wire symmetric gap junctions + synced ChemicalField
    junctions = GapJunctionNetwork(max_hops=2)
    junctions.connect("code", "math", conductance=0.50)
    junctions.connect("math", "planning", conductance=0.50)

    glial_mem = UnifiedGlialMemorySystem(junctions=junctions)
    glial_mem.add_fact(StoredFact("f1", "code", "factual", "python sort uses timsort", confidence=0.90, utility=0.90))
    glial_mem.add_fact(StoredFact("f2", "code", "factual", "legacy sort bubble helper", confidence=0.65, utility=0.20))
    glial_mem.add_fact(StoredFact("f3", "math", "factual", "matrix rank theorem", confidence=0.85, utility=0.95))

    field = ChemicalField(["code", "math", "planning"], CoreLexicon.DEFAULT_TAUS)
    field.connect("code", "math", kappa=0.05)
    adapter = ChemicalGlialAdapter(glial_mem, field, domain="code")

    # 2. Calm ACh -> recalls f1 and f2, opens eligibility trace
    recalled_calm = adapter.recall("sort")
    assert [f.fact_id for f in recalled_calm] == ["f1", "f2"]
    print(f"[PASS] Calm recall returned {[f.fact_id for f in recalled_calm]}")

    # 3. High ACh (M2) raises min_confidence (~0.83) -> filters out lower-confidence f2 (0.65), keeps f1 (0.90)
    field.set_level("code", "ACh", 0.90)
    recalled_uncertain = adapter.recall("sort")
    assert [f.fact_id for f in recalled_uncertain] == ["f1"]
    print(f"[PASS] High ACh recall filtered to {[f.fact_id for f in recalled_uncertain]}")

    # 4. Positive DA burst + active eligibility -> promotes new fact directly into UnifiedGlialMemorySystem
    field.set_level("code", "DA", 1.15)
    promoted = adapter.maybe_promote("prefer timsort for nearly sorted lists")
    assert promoted and len(glial_mem.promoted_log) == 1
    print(f"[PASS] DA-gated promotion committed: {glial_mem.promoted_log}")

    # 5. Three-way retraction feedback -> suppresses code:factual AND diffuses 1-hop cooldown to math:factual
    diffused = glial_mem.observe_recall("code", "factual", retracted=1)
    assert not glial_mem.should_consult("code", "factual")
    assert not glial_mem.should_consult("math", "factual")
    assert glial_mem.should_consult("planning", "factual")  # 0.25 < 0.40 threshold -> unaffected
    print(f"[PASS] Retraction diffused via gap junctions: {diffused} (code & math suppressed, planning clear)")

    # 6. High A2A Adenosine fatigue -> triggers bounded viticulture pruning of low-utility f2
    field.set_level("code", "ADO", 0.95)
    assert adapter.should_prune()
    removed = glial_mem.prune_domain("code")
    assert removed == ["f2"]
    print(f"[PASS] A2A fatigue triggered pruning -> removed {removed}, kept {sorted(glial_mem.facts.keys())}")
    print("All unified GlialMemorySystem + ChemicalGlialAdapter checks passed.")


if __name__ == "__main__":
    run_verification()
