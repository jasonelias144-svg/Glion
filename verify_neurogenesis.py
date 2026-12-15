"""End-to-end verification of closed-loop RGP neurogenesis + ChemicalField + UnifiedGlialMemorySystem."""

from __future__ import annotations

from chem_lang import ChemicalField, CoreLexicon
from neurogenesis import NeurogenicNiche, RGPCompetence
from unified_glial import UnifiedGlialMemorySystem


def run_verification() -> None:
    field = ChemicalField(["code"], CoreLexicon.DEFAULT_TAUS)
    glial = UnifiedGlialMemorySystem()
    niche = NeurogenicNiche("code", field, glial, rgp=RGPCompetence("code"))

    # 1. Sustained NE + ACh unmet demand with low ADO debt -> competence rises and spawns candidate 1
    field.set_level("code", "NE", 1.25)
    field.set_level("code", "ACh", 1.10)
    field.set_level("code", "ADO", 0.10)

    spawned_good = None
    for turn in range(1, 8):
        cand = niche.tick_and_maybe_spawn(lambda cid: (lambda q: (f"{cid}_ans", 0.85)))
        if cand is not None:
            spawned_good = cand
            print(f"[PASS] Turn {turn}: Unmet demand drove spawn -> {cand.candidate_id} (post-division E={niche.rgp.competence:.2f})")
            break
    assert spawned_good is not None

    # 2. Shadow-evaluate candidate 1 with positive outcomes + DA contrast -> graduates to live_registry
    field.set_level("code", "DA", 0.90)
    for _ in range(3):
        transitions = niche.evaluate_shadow("optimize graph", {spawned_good.candidate_id: True})
    assert transitions[spawned_good.candidate_id] == "MATURE"
    assert spawned_good.candidate_id in niche.live_registry
    print(f"[PASS] Maturation: {spawned_good.candidate_id} graduated into live_registry={list(niche.live_registry.keys())}")

    # 3. Spawn candidate 2, feed failing shadow runs -> reaped via apoptosis
    field.set_level("code", "NE", 1.30)
    field.set_level("code", "ACh", 1.15)
    field.set_level("code", "ADO", 0.05)
    spawned_bad = None
    for _ in range(8):
        cand = niche.tick_and_maybe_spawn(lambda cid: (lambda q: (f"{cid}_bad", 0.20)))
        if cand is not None:
            spawned_bad = cand
            break
    assert spawned_bad is not None

    for _ in range(3):
        transitions = niche.evaluate_shadow("optimize graph", {spawned_bad.candidate_id: False})
        if transitions[spawned_bad.candidate_id] == "APOPTOSIS":
            break
    assert spawned_bad.candidate_id in niche.reaped_ids
    print(f"[PASS] Apoptosis: {spawned_bad.candidate_id} reaped cleanly -> reaped_ids={niche.reaped_ids}")

    # 4. High ADO glial maintenance debt suppresses RGP competence and blocks spawning
    field.set_level("code", "NE", 0.20)
    field.set_level("code", "ACh", 0.20)
    field.set_level("code", "ADO", 1.20)
    for _ in range(5):
        blocked = niche.tick_and_maybe_spawn(lambda cid: (lambda q: (cid, 0.50)))
        assert blocked is None
    print(f"[PASS] Glial debt gate: High ADO suppressed E={niche.rgp.competence:.3f} -> spawning blocked")
    print("All closed-loop RGP neurogenesis checks passed.")


if __name__ == "__main__":
    run_verification()
