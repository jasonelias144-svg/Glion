"""Verification suite for allosteric co-transmitter modulation and real-time MotifClassifier."""

from __future__ import annotations

from chem_lang import ChemicalField, CoreLexicon, MotifClassifier, Receptor


def test_allosteric_modulation() -> None:
    # D1-like plasticity receptor inflected by D-serine (PAM, alpha=+2.0) and eCB (NAM, alpha=-1.5)
    rec = Receptor(
        name="D1_allosteric",
        chemical="DA",
        kd_base=0.85,
        hill_n=4.0,
        allosteric_modulators={"D_serine": 2.0, "eCB": -1.5},
    )

    # Without co-transmitter: DA=0.50 is well below Kd=0.85 -> low occupancy
    occ_base = rec.raw_occupancy(0.50)

    # With D-serine=0.50 (PAM): Kd' = 0.85 / (1 + 2.0*0.50) = 0.425 -> DA=0.50 now fires strongly!
    kd_pam = rec.effective_kd(co_concentrations={"D_serine": 0.50})
    occ_pam = rec.raw_occupancy(0.50, co_concentrations={"D_serine": 0.50})
    assert abs(kd_pam - 0.425) < 1e-12
    assert occ_base < 0.15 and occ_pam > 0.65

    # With eCB=0.60 (NAM): Kd' = 0.85 * (1 + 1.5*0.60) = 1.615 -> suppresses even DA=1.00 burst
    kd_nam = rec.effective_kd(co_concentrations={"eCB": 0.60})
    occ_nam = rec.raw_occupancy(1.00, co_concentrations={"eCB": 0.60})
    assert abs(kd_nam - 1.615) < 1e-12 and occ_nam < 0.15
    print(
        f"[PASS] Allosteric Kd': base_occ(0.50)={occ_base:.3f} -> PAM(D-ser) Kd'={kd_pam:.3f}, occ={occ_pam:.3f}; "
        f"NAM(eCB) Kd'={kd_nam:.3f}, occ(1.00)={occ_nam:.3f}"
    )


def test_motif_classifier() -> None:
    field = ChemicalField(["code"], CoreLexicon.DEFAULT_TAUS)
    clf = MotifClassifier()

    scenarios = [
        ("NEUTRAL_BASELINE", {"DA": 0.10, "NE": 0.10, "ACh": 0.10, "5HT": 0.10, "ADO": 0.10}),
        ("EXPLOIT_CONSOLIDATE", {"DA": 1.15, "NE": 0.45, "ACh": 0.10, "5HT": 0.20, "ADO": 0.15}),
        ("SURPRISE_RESET", {"DA": 0.10, "NE": 1.25, "ACh": 1.00, "5HT": 0.20, "ADO": 0.20}),
        ("DELIBERATIVE_PLANNING", {"DA": 0.20, "NE": 0.30, "ACh": 0.95, "5HT": 0.70, "ADO": 0.50}),
        ("FATIGUE_COMPACTION", {"DA": 0.15, "NE": 0.15, "ACh": 0.10, "5HT": 0.70, "ADO": 1.15}),
    ]

    for expected, levels in scenarios:
        for chem, val in levels.items():
            field.set_level("code", chem, val)
        reading = clf.classify(field, "code")
        assert reading.dominant == expected, f"Expected {expected}, got {reading}"
        print(f"[PASS] Motif {reading.dominant:<22} (conf={reading.confidence:.3f})")


if __name__ == "__main__":
    test_allosteric_modulation()
    test_motif_classifier()
    print("All allosteric morphology and motif classification checks passed.")
