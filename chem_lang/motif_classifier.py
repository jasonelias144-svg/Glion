"""Real-time MotifClassifier detecting compound chemical states from receptor occupancies."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from chem_lang.chemical_field import ChemicalField
from chem_lang.lexicon import CoreLexicon
from chem_lang.receptor import Receptor


@dataclass(frozen=True)
class MotifReading:
    """Dominant operating motif and full soft-affinity score breakdown in [0, 1]."""

    dominant: str
    confidence: float
    scores: Dict[str, float]


class MotifClassifier:
    """Decodes simultaneous 5-chemical concentrations into compound operating motifs."""

    def __init__(
        self,
        min_score: float = 0.40,
        receptors: Dict[str, Receptor] | None = None,
    ) -> None:
        self.min_score = min_score
        self.receptors: Dict[str, Receptor] = receptors or CoreLexicon.default_receptors()

    def classify(
        self,
        field: ChemicalField,
        domain: str,
        co_concentrations: Dict[str, float] | None = None,
    ) -> MotifReading:
        """Evaluate geometric-mean motif affinities from current receptor occupancies."""
        occ: Dict[str, float] = {}
        for name, rec in self.receptors.items():
            c_val = field.get(domain, rec.chemical)
            c_base = field.get_baseline(domain, rec.chemical)
            occ[name] = rec.raw_occupancy(c_val, c_base, co_concentrations)

        exploit = (occ["D1"] * occ["alpha2"] * (1.0 - occ["alpha1"]) * (1.0 - occ["nAChR"])) ** (1.0 / 3.0)
        surprise = (occ["alpha1"] * occ["nAChR"] * (1.0 - occ["D1"])) ** (1.0 / 3.0)
        deliberative = (occ["HT1A"] * occ["nAChR"] * occ["A1"] * (1.0 - occ["alpha1"])) ** 0.25
        fatigue = (occ["A2A"] * occ["HT1A"] * (1.0 - occ["alpha1"])) ** (1.0 / 3.0)

        scores = {
            "EXPLOIT_CONSOLIDATE": exploit,
            "SURPRISE_RESET": surprise,
            "DELIBERATIVE_PLANNING": deliberative,
            "FATIGUE_COMPACTION": fatigue,
        }
        best_motif = max(scores, key=lambda k: scores[k])
        best_score = scores[best_motif]
        if best_score < self.min_score:
            return MotifReading(dominant="NEUTRAL_BASELINE", confidence=1.0 - best_score, scores=scores)
        return MotifReading(dominant=best_motif, confidence=best_score, scores=scores)
