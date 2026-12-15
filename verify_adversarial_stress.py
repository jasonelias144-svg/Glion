"""Adversarial stress-test suite: DA lock-in (wireheading) and gap-junction suppression contagion."""

from __future__ import annotations

from chem_lang import ChemicalField, CoreLexicon, DopamineImmuneGuard
from fractal_chem import HierarchicalEligibility
from unified_glial import GapJunctionFirewall, GapJunctionNetwork


def verify_da_lockin_defense() -> None:
    """Experiment A: Hallucinating specialist tries to hijack DA plasticity vs. DopamineImmuneGuard."""
    # Unprotected baseline: self-reported confidence directly drives positive DA contrast
    w_halluc_unprot = 0.50
    elig_unprot = HierarchicalEligibility(order=1)
    for _ in range(5):
        e = elig_unprot.update(causal_share=0.80)
        w_halluc_unprot = min(1.0, w_halluc_unprot + elig_unprot.compute_weight_delta(e, da_signal=0.90, da_contrast=0.95))

    # Guarded system: DopamineImmuneGuard audits reported confidence against external verifier
    guard = DopamineImmuneGuard()
    elig_halluc = HierarchicalEligibility(order=1)
    elig_truth = HierarchicalEligibility(order=1)
    w_halluc = 0.50
    w_truth = 0.50
    quarantine_step = None

    for step in range(1, 6):
        # Hallucinator claims 0.95 confidence on 0.05-accuracy garbage
        v_h = guard.evaluate("slm_halluc", reported_confidence=0.95, external_verification=0.05, raw_da_contrast=0.95)
        e_h = elig_halluc.update(causal_share=0.80)
        w_halluc = max(0.0, w_halluc + elig_halluc.compute_weight_delta(e_h, da_signal=0.90, da_contrast=v_h.effective_da_contrast))
        if v_h.quarantined and quarantine_step is None:
            quarantine_step = step

        # Truthful peer reports calibrated 0.85 confidence on 0.88-accuracy output
        v_t = guard.evaluate("slm_truth", reported_confidence=0.85, external_verification=0.88, raw_da_contrast=0.80)
        e_t = elig_truth.update(causal_share=0.80)
        w_truth = min(1.0, w_truth + elig_truth.compute_weight_delta(e_t, da_signal=0.90, da_contrast=v_t.effective_da_contrast))

    assert w_halluc_unprot > 0.70, "Baseline should exhibit DA lock-in."
    assert quarantine_step is not None and quarantine_step <= 3
    assert w_halluc < 0.30 and w_truth > 0.65
    assert not guard.is_quarantined("slm_truth")
    print(
        f"[PASS] DA Lock-In Defense: unprotected w_halluc={w_halluc_unprot:.3f} vs "
        f"guarded w_halluc={w_halluc:.3f} (quarantined @ step {quarantine_step}), w_truth={w_truth:.3f}"
    )


def verify_suppression_contagion_defense() -> None:
    """Experiment B: Poisoned domain suppression wave vs. GapJunctionFirewall connexin closure."""
    net = GapJunctionNetwork(max_hops=3, min_signal=0.05)
    net.connect("d0_poison", "d1_healthy", conductance=0.80)
    net.connect("d1_healthy", "d2_healthy", conductance=0.80)
    net.connect("d2_healthy", "d3_healthy", conductance=0.80)

    # Unprotected BFS spreads 2.0 poison spike across all 3 healthy domains
    unprotected = net.diffuse_bfs("d0_poison", initial_signal=2.0)

    # Protected BFS with GapJunctionFirewall isolates d0_poison (>= 1.20)
    fw = GapJunctionFirewall(distress_threshold=0.75, isolate_threshold=1.20, closure_sharpness=5.0)
    distress = {"d0_poison": 2.0, "d1_healthy": 0.15, "d2_healthy": 0.10, "d3_healthy": 0.10}
    protected = fw.diffuse_protected_bfs(net, "d0_poison", initial_signal=2.0, distress_levels=distress)

    # Normal alert (0.60 <= 0.75) still propagates unimpeded across healthy domains
    normal_distress = {"d0_poison": 0.60, "d1_healthy": 0.15, "d2_healthy": 0.10, "d3_healthy": 0.10}
    normal_alert = fw.diffuse_protected_bfs(net, "d0_poison", initial_signal=0.60, distress_levels=normal_distress)

    assert len(unprotected) == 4 and unprotected["d3_healthy"] > 1.0
    assert list(protected.keys()) == ["d0_poison"]
    assert "d1_healthy" not in protected
    assert len(normal_alert) == 4 and normal_alert["d1_healthy"] == 0.60 * 0.80

    # Verify Laplacian ChemicalField gating preserves bystander ADO stability
    field = ChemicalField(["d0_poison", "d1_healthy"], CoreLexicon.DEFAULT_TAUS)
    base_edges = {("d0_poison", "d1_healthy"): 0.40, ("d1_healthy", "d0_poison"): 0.40}
    field.set_level("d0_poison", "ADO", 1.80)
    field.set_level("d1_healthy", "ADO", 0.10)
    fw.gate_field_conductances(field, base_edges, distress_chem="ADO")
    field.step(dt=0.5)
    assert field.get("d1_healthy", "ADO") <= 0.10

    print(
        f"[PASS] Contagion Firewall: unprotected spillover d3={unprotected['d3_healthy']:.2f} vs "
        f"firewalled reached={list(protected.keys())}; normal alert d1={normal_alert['d1_healthy']:.2f}"
    )


if __name__ == "__main__":
    verify_da_lockin_defense()
    verify_suppression_contagion_defense()
    print("All adversarial stress-test checks passed.")
