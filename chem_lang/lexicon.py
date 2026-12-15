"""Core 5-chemical lexicon: timescales and paired high-/low-affinity receptors."""

from __future__ import annotations

from typing import Dict

from chem_lang.receptor import Receptor


class CoreLexicon:
    """Factory for the canonical DA, NE, ACh, 5-HT, and Adenosine lexicon."""

    DEFAULT_TAUS: Dict[str, float] = {
        "DA": 4.0,
        "NE": 4.0,
        "ACh": 8.0,
        "5HT": 40.0,
        "ADO": 5.0,
    }

    @classmethod
    def default_receptors(cls) -> Dict[str, Receptor]:
        """Return fresh paired high-affinity (tonic) and low-affinity (burst) receptors."""
        return {
            "D2": Receptor("D2", "DA", kd_base=0.20, hill_n=2.0),
            "D1": Receptor("D1", "DA", kd_base=0.85, hill_n=4.0, gamma_drift=0.25),
            "alpha2": Receptor("alpha2", "NE", kd_base=0.20, hill_n=2.0),
            "alpha1": Receptor("alpha1", "NE", kd_base=0.85, hill_n=4.0, gamma_drift=0.25),
            "M2": Receptor("M2", "ACh", kd_base=0.25, hill_n=2.0),
            "nAChR": Receptor("nAChR", "ACh", kd_base=0.70, hill_n=3.0),
            "HT1A": Receptor("HT1A", "5HT", kd_base=0.25, hill_n=2.0),
            "HT2A": Receptor("HT2A", "5HT", kd_base=0.90, hill_n=3.0),
            "A1": Receptor("A1", "ADO", kd_base=0.30, hill_n=2.0),
            "A2A": Receptor("A2A", "ADO", kd_base=0.80, hill_n=3.0),
        }
