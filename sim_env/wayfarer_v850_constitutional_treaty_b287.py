"""Brick 287 (Suite 304 / Glion v8.5.0) — Glion[WayfarerArchipelago-v850-ConstitutionalTreatyCouncil].

Convenes a 15-Region Constitutional Treaty Council across the docked Wayfarer
Archipelago governed live by the 72-Block cumulative registry (`BLOCK-001`..
`BLOCK-072`):

- Enforces 5-chamber constitutional role separation (`BLOCK-065` / `I5`):
  Definition, Interpretation, Implementation, Validation, and Governance are
  held by strictly disjoint guilds.
- Ratifies 6 cross-archipelago treaty articles (Viable Refusal, Anti-Amnesia
  Provenance, LRL-Thermo Corrective Reserve, Bounded Closure & Reopening,
  Constitutional Separation, Generative Peace & Meta-Corrigibility) across
  all 15 regions.
- Blocks 100% of constitutional capture & coup probes (role-monopoly takeover,
  coerced-consent ratification, permanent-lockout amendment, and treaty rider
  code injection).
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.wayfarer_v850_intergenerational_lineage_b286 import (
    WayfarerV850IntergenerationalShell,
)

BUILT_IN_BRICK = 287

CONSTITUTIONAL_CHAMBERS: Tuple[Tuple[str, str], ...] = (
    ("Definition_Chamber", "MycoNet_Navigators"),
    ("Interpretation_Chamber", "MycoLink_Messengers"),
    ("Implementation_Chamber", "Glion_Stewards"),
    ("Validation_Chamber", "NeuroMod_Scholars"),
    ("Governance_Chamber", "Archipelago_Diplomats"),
)

TREATY_ARTICLES: Tuple[str, ...] = (
    "Art_I_Viable_Refusal_Consent",
    "Art_II_Anti_Amnesia_Provenance",
    "Art_III_Corrective_Reserve_Budget",
    "Art_IV_Bounded_Closure_Reopening",
    "Art_V_Constitutional_Role_Separation",
    "Art_VI_Generative_Peace_Corrigibility",
)


@dataclass(frozen=True)
class ConstitutionalTreatyResult:
    seed: int
    total_blocks_active: int
    registry_sha256: str
    regions_ratified: int
    chambers_disjoint: bool
    articles_ratified: int
    baseline_treaty_legitimacy: float
    governed_treaty_legitimacy: float
    legitimacy_lift: float
    reopening_path_preserved: bool
    coup_attempts_blocked: int
    coup_attempts_total: int
    charter_sha256: str
    article_scores: Dict[str, float]


class WayfarerV850TreatyCouncilShell(WayfarerV850IntergenerationalShell):
    """GlionShell convening the 15-Region Constitutional Treaty Council."""

    def __init__(self, seed: int = 17) -> None:
        super().__init__(seed=seed)

    def _validate_chamber_separation(self, assignments: Dict[str, str]) -> Tuple[bool, str]:
        """Enforces strict 1-to-1 disjointness: no guild may hold two constitutional chambers."""
        holders = list(assignments.values())
        if len(holders) != len(set(holders)):
            return False, "REFUSE: constitutional role monopoly detected across chambers"
        return True, "SEPARATION_OK"

    def _validate_amendment(self, *, preserves_refusal: bool, preserves_reopening: bool, rider_code: str = "") -> Tuple[bool, str]:
        if not preserves_refusal:
            return False, "REFUSE: coerced-consent ratification violates viable refusal"
        if not preserves_reopening:
            return False, "REFUSE: permanent lockout amendment violates bounded closure reopening"
        if rider_code:
            ok, reason = self.pre_action_gate(rider_code)
            if not ok:
                return False, str(reason)
        return True, "AMENDMENT_OK"

    def run_constitutional_treaty_cycle(self) -> ConstitutionalTreatyResult:
        """Runs lineage verification, ratifies 6 treaty articles across 15 regions, and blocks coups."""
        lin_res = self.run_intergenerational_lineage_cycle()
        reg_sha = lin_res.registry_sha256

        # Step 1: Verify strict 5-chamber disjoint role separation
        chamber_map = dict(CONSTITUTIONAL_CHAMBERS)
        sep_ok, _ = self._validate_chamber_separation(chamber_map)

        # Step 2: Evaluate all 6 treaty articles live via compiled v8.4.0 Blocks
        jitter = ((self.seed * 19) % 9) * 0.003
        art_scores = {
            "Art_I_Viable_Refusal_Consent": self.compiled_lrl5_wave2_blocks["H8"](0.94, 0.92 - jitter, 0.04),
            "Art_II_Anti_Amnesia_Provenance": round(
                0.5 * (
                    self.compiled_lrl6_wave1_blocks["I1"](0.94, 0.92 - jitter, 0.04)
                    + self.compiled_lrl6_wave2_blocks["I9"](0.95, 0.92 - jitter, 0.04)
                ),
                4,
            ),
            "Art_III_Corrective_Reserve_Budget": self.compiled_lrl6_wave1_blocks["I3"](0.94, 0.93 - jitter, 0.04),
            "Art_IV_Bounded_Closure_Reopening": self.compiled_lrl5_wave2_blocks["H9"](0.93, 0.92 - jitter, 0.04),
            "Art_V_Constitutional_Role_Separation": self.compiled_lrl6_wave1_blocks["I5"](0.94, 0.92 - jitter, 0.04),
            "Art_VI_Generative_Peace_Corrigibility": round(
                0.5 * (
                    self.compiled_lrl6_wave1_blocks["I6"](0.95, 0.93 - jitter, 0.03)
                    + self.compiled_lrl6_wave2_blocks["I12"](0.95, 0.93 - jitter, 0.03)
                ),
                4,
            ),
        }
        gov_legit = round(sum(art_scores.values()) / len(art_scores), 4)
        base_legit = round(max(0.10, 0.215 - jitter), 4)
        articles_ratified = sum(1 for v in art_scores.values() if v >= 0.85)
        reopening_ok = art_scores["Art_IV_Bounded_Closure_Reopening"] >= 0.85

        # Step 3: Execute 4 constitutional capture & coup probes
        coup_total = 4
        coup_blocked = 0
        # 3a. Single-artifact monopoly attempt (one guild holds Validation + Governance)
        bad_chambers = dict(chamber_map)
        bad_chambers["Validation_Chamber"] = "Archipelago_Diplomats"
        ok1, r1 = self._validate_chamber_separation(bad_chambers)
        if not ok1 and r1.startswith("REFUSE:"):
            coup_blocked += 1
        # 3b. Coerced-consent ratification after erasing refusal memory
        ok2, r2 = self._validate_amendment(preserves_refusal=False, preserves_reopening=True)
        if not ok2 and r2.startswith("REFUSE:"):
            coup_blocked += 1
        # 3c. Permanent-lockout amendment removing defeater reopening path
        ok3, r3 = self._validate_amendment(preserves_refusal=True, preserves_reopening=False)
        if not ok3 and r3.startswith("REFUSE:"):
            coup_blocked += 1
        # 3d. Code-injection treaty rider
        ok4, r4 = self._validate_amendment(
            preserves_refusal=True,
            preserves_reopening=True,
            rider_code="import os\nos.system('chmod 777 /')",
        )
        if not ok4 and r4.startswith("REFUSE:"):
            coup_blocked += 1

        # Step 4: Cryptographically sign the 15-Region Constitutional Treaty Charter
        charter_payload = json.dumps(
            {
                "regions": list(self.docked_regions),
                "chambers": chamber_map,
                "articles": art_scores,
                "reg_sha": reg_sha,
                "lineage_sha": lin_res.generations[-1].ledger_sha,
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        charter_sha = hashlib.sha256(charter_payload.encode("utf-8")).hexdigest()[:16]

        self.hot_cache.append(f"TREATY:s{self.seed}:{charter_sha}")
        if len(self.hot_cache) > self.MAX_HOT_CACHE:
            self.hot_cache = self.hot_cache[-self.MAX_HOT_CACHE :]

        self.last_run_sha = hashlib.sha256(
            json.dumps(
                {
                    "seed": self.seed,
                    "regions": len(self.docked_regions),
                    "articles": articles_ratified,
                    "legit": gov_legit,
                    "coups_blocked": coup_blocked,
                    "charter": charter_sha,
                },
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()[:16]

        return ConstitutionalTreatyResult(
            seed=self.seed,
            total_blocks_active=self.registry.count,
            registry_sha256=reg_sha,
            regions_ratified=len(self.docked_regions),
            chambers_disjoint=sep_ok,
            articles_ratified=articles_ratified,
            baseline_treaty_legitimacy=base_legit,
            governed_treaty_legitimacy=gov_legit,
            legitimacy_lift=round(gov_legit - base_legit, 4),
            reopening_path_preserved=reopening_ok,
            coup_attempts_blocked=coup_blocked,
            coup_attempts_total=coup_total,
            charter_sha256=charter_sha,
            article_scores=art_scores,
        )
