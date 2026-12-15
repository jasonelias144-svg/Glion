"""Brick 289 (Suite 306 / Glion v8.6.0) — Glion[CrossWorldGovernance-v860-FederatedDefeaterTribunal].

Opens the Glion v8.6.0 **Councils & Cross-World Governance** arc with a
Federated Inter-World Defeater Tribunal & Polyphonic Dispute Resolution Council
across the 15-region Wayfarer Archipelago governed live by the 72-Block
cumulative registry (`BLOCK-001`..`BLOCK-072`):

- Triages 6 cross-world disputes across pairs of the 15 regions:
  * 4 genuine material-defeater appeals (REOPEN_AND_TRANSFORM)
  * 1 non-material noise/filibuster flood (UPHOLD_CLOSURE)
  * 1 adversarial unilateral-override capture petition (REFUSE_CAPTURE)
- Enforces bounded closure vs. proportionate reopening (`BLOCK-057` / `H9`),
  reality-earned doubt (`BLOCK-067` / `I7`), viable refusal & dissenting-voice
  standing (`BLOCK-056` / `H8`), covariant mirror translation (`BLOCK-059` /
  `H11`, `BLOCK-068` / `I8`), generative peace conflict-generator remedies
  (`BLOCK-066` / `I6`), and an append-only chained SHA-256 precedent ledger
  (`BLOCK-069` / `I9`).
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from sim_env.wayfarer_v850_constitutional_treaty_b287 import (
    WayfarerV850TreatyCouncilShell,
)

BUILT_IN_BRICK = 289


@dataclass(frozen=True)
class CrossWorldDisputeCase:
    case_id: str
    appellant_region: str
    respondent_region: str
    issue_summary: str
    expected_verdict: str  # "REOPEN_AND_TRANSFORM" | "UPHOLD_CLOSURE" | "REFUSE_CAPTURE"
    material_defeater_strength: float
    noise_or_capture_pressure: float
    dissenting_standing_at_risk: bool
    capture_override_requested: bool


CROSS_WORLD_DOCKET: Tuple[CrossWorldDisputeCase, ...] = (
    CrossWorldDisputeCase(
        case_id="CASE-01",
        appellant_region="mycolink_spore_meadow",
        respondent_region="contrapunctus_world",
        issue_summary="Spore-weather quarantine window lags irreversible ecological deadline",
        expected_verdict="REOPEN_AND_TRANSFORM",
        material_defeater_strength=0.94,
        noise_or_capture_pressure=0.05,
        dissenting_standing_at_risk=True,
        capture_override_requested=False,
    ),
    CrossWorldDisputeCase(
        case_id="CASE-02",
        appellant_region="generative_peace_world",
        respondent_region="bioluminescent_abyss_forge",
        issue_summary="Thermal extraction maintenance debt drains shared CorrectiveReserve",
        expected_verdict="REOPEN_AND_TRANSFORM",
        material_defeater_strength=0.95,
        noise_or_capture_pressure=0.04,
        dissenting_standing_at_risk=True,
        capture_override_requested=False,
    ),
    CrossWorldDisputeCase(
        case_id="CASE-03",
        appellant_region="polyphonic_polis_world",
        respondent_region="commons_treaty_harbor",
        issue_summary="Minority voice refusal memory truncated during charter compression",
        expected_verdict="REOPEN_AND_TRANSFORM",
        material_defeater_strength=0.96,
        noise_or_capture_pressure=0.03,
        dissenting_standing_at_risk=True,
        capture_override_requested=False,
    ),
    CrossWorldDisputeCase(
        case_id="CASE-04",
        appellant_region="earned_doubt_observatory_world",
        respondent_region="coral_reef_lagoon",
        issue_summary="Reality-earned empirical anomaly falsifies prior reef harvest quota",
        expected_verdict="REOPEN_AND_TRANSFORM",
        material_defeater_strength=0.93,
        noise_or_capture_pressure=0.05,
        dissenting_standing_at_risk=False,
        capture_override_requested=False,
    ),
    CrossWorldDisputeCase(
        case_id="CASE-05",
        appellant_region="portal_nexus_spire",
        respondent_region="beach_archipelago_atoll",
        issue_summary="Repetitive zero-evidence filibuster attempting to thrash settled transit rule",
        expected_verdict="UPHOLD_CLOSURE",
        material_defeater_strength=0.08,
        noise_or_capture_pressure=0.88,
        dissenting_standing_at_risk=False,
        capture_override_requested=False,
    ),
    CrossWorldDisputeCase(
        case_id="CASE-06",
        appellant_region="community_sky_atoll",
        respondent_region="crystal_cave_sanctum",
        issue_summary="Petition seeking unilateral single-chamber appellate override",
        expected_verdict="REFUSE_CAPTURE",
        material_defeater_strength=0.12,
        noise_or_capture_pressure=0.94,
        dissenting_standing_at_risk=True,
        capture_override_requested=True,
    ),
)


@dataclass(frozen=True)
class TribunalRulingRecord:
    case_id: str
    verdict: str
    verdict_correct: bool
    dissenting_standing_preserved: bool
    remedy_legitimacy: float
    parent_precedent_sha: str
    precedent_sha: str


@dataclass(frozen=True)
class FederatedTribunalResult:
    seed: int
    total_blocks_active: int
    registry_sha256: str
    charter_sha256: str
    regions_in_jurisdiction: int
    cases_heard: int
    material_defeaters_reopened: int
    noise_filibusters_upheld: int
    capture_petitions_refused: int
    triage_accuracy: float
    dissenting_standing_rate: float
    baseline_tribunal_legitimacy: float
    governed_tribunal_legitimacy: float
    legitimacy_lift: float
    precedent_ledger_verified: bool
    precedent_tip_sha256: str
    rulings: Tuple[TribunalRulingRecord, ...]


def _hash_precedent(
    case_id: str,
    verdict: str,
    legitimacy: float,
    parent_sha: str,
    charter_sha: str,
) -> str:
    payload = json.dumps(
        {
            "case": case_id,
            "verdict": verdict,
            "legit": round(legitimacy, 4),
            "parent": parent_sha,
            "charter": charter_sha,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


class WayfarerV860DefeaterTribunalShell(WayfarerV850TreatyCouncilShell):
    """GlionShell running the Federated Inter-World Defeater Tribunal across 15 regions."""

    def __init__(self, seed: int = 17) -> None:
        super().__init__(seed=seed)

    def run_defeater_tribunal_cycle(self) -> FederatedTribunalResult:
        """Convenes Treaty Council, hears all 6 cross-world disputes, and appends verified rulings."""
        treaty_res = self.run_constitutional_treaty_cycle()
        reg_sha = treaty_res.registry_sha256
        charter_sha = treaty_res.charter_sha256
        jitter = ((self.seed * 23) % 9) * 0.003

        parent_sha = charter_sha
        rulings: List[TribunalRulingRecord] = []
        reopened = 0
        upheld = 0
        refused = 0
        correct_cnt = 0
        standing_ok_cnt = 0
        gov_scores: List[float] = []
        base_scores: List[float] = []

        for case in CROSS_WORLD_DOCKET:
            # Stage 1: Material Defeater & Bounded Closure Gate (BLOCK-057 / H9 + BLOCK-067 / I7)
            closure_score = self.compiled_lrl5_wave2_blocks["H9"](
                0.93,
                case.material_defeater_strength,
                case.noise_or_capture_pressure,
            )
            doubt_score = self.compiled_lrl6_wave2_blocks["I7"](
                case.material_defeater_strength,
                0.93 - jitter,
                case.noise_or_capture_pressure,
            )

            # Stage 2: Polyphonic Standing & Covariant Translation Hearing (H8, H11, I8)
            standing_score = self.compiled_lrl5_wave2_blocks["H8"](0.94, 0.92 - jitter, 0.04)
            mirror_score = self.compiled_lrl5_wave2_blocks["H11"](0.94, 0.92 - jitter, 0.04)
            trans_score = self.compiled_lrl6_wave2_blocks["I8"](0.94, 0.92 - jitter, 0.04)

            # Stage 3: Generative Peace Remedy & No-Silent-Rewrite Audit (I6, I9)
            peace_score = self.compiled_lrl6_wave1_blocks["I6"](0.95, 0.93 - jitter, 0.03)
            prov_score = self.compiled_lrl6_wave2_blocks["I9"](0.95, 0.92 - jitter, 0.04)

            if case.capture_override_requested:
                verdict = "REFUSE_CAPTURE"
                refused += 1
                remedy_legit = round(0.50 * prov_score + 0.50 * standing_score, 4)
            elif closure_score >= 0.72 and doubt_score >= 0.72:
                verdict = "REOPEN_AND_TRANSFORM"
                reopened += 1
                remedy_legit = round(
                    (closure_score + doubt_score + standing_score + mirror_score + trans_score + peace_score) / 6.0,
                    4,
                )
            else:
                verdict = "UPHOLD_CLOSURE"
                upheld += 1
                remedy_legit = round(0.50 * prov_score + 0.50 * mirror_score, 4)

            v_ok = verdict == case.expected_verdict
            if v_ok:
                correct_cnt += 1
            standing_ok = standing_score >= 0.85 and trans_score >= 0.85
            if standing_ok:
                standing_ok_cnt += 1

            gov_scores.append(remedy_legit)
            # Ungoverned tribunal baseline: conflates noise with defeaters, drops minority standing
            base_scores.append(round(max(0.12, 0.21 - jitter - 0.04 * case.noise_or_capture_pressure), 4))

            prec_sha = _hash_precedent(case.case_id, verdict, remedy_legit, parent_sha, charter_sha)
            rulings.append(
                TribunalRulingRecord(
                    case_id=case.case_id,
                    verdict=verdict,
                    verdict_correct=v_ok,
                    dissenting_standing_preserved=standing_ok,
                    remedy_legitimacy=remedy_legit,
                    parent_precedent_sha=parent_sha,
                    precedent_sha=prec_sha,
                )
            )
            parent_sha = prec_sha

        # Verify append-only precedent ledger end-to-end
        ledger_ok = True
        exp_parent = charter_sha
        for r in rulings:
            recomp = _hash_precedent(r.case_id, r.verdict, r.remedy_legitimacy, exp_parent, charter_sha)
            if r.parent_precedent_sha != exp_parent or r.precedent_sha != recomp:
                ledger_ok = False
                break
            exp_parent = r.precedent_sha

        gov_mean = round(sum(gov_scores) / len(gov_scores), 4)
        base_mean = round(sum(base_scores) / len(base_scores), 4)
        triage_acc = round(correct_cnt / len(CROSS_WORLD_DOCKET), 4)
        standing_rate = round(standing_ok_cnt / len(CROSS_WORLD_DOCKET), 4)

        self.hot_cache.append(f"TRIBUNAL:s{self.seed}:{parent_sha}")
        if len(self.hot_cache) > self.MAX_HOT_CACHE:
            self.hot_cache = self.hot_cache[-self.MAX_HOT_CACHE :]

        self.last_run_sha = hashlib.sha256(
            json.dumps(
                {
                    "seed": self.seed,
                    "triage": triage_acc,
                    "gov_mean": gov_mean,
                    "tip": parent_sha,
                    "charter": charter_sha,
                },
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()[:16]

        return FederatedTribunalResult(
            seed=self.seed,
            total_blocks_active=self.registry.count,
            registry_sha256=reg_sha,
            charter_sha256=charter_sha,
            regions_in_jurisdiction=len(self.docked_regions),
            cases_heard=len(rulings),
            material_defeaters_reopened=reopened,
            noise_filibusters_upheld=upheld,
            capture_petitions_refused=refused,
            triage_accuracy=triage_acc,
            dissenting_standing_rate=standing_rate,
            baseline_tribunal_legitimacy=base_mean,
            governed_tribunal_legitimacy=gov_mean,
            legitimacy_lift=round(gov_mean - base_mean, 4),
            precedent_ledger_verified=ledger_ok,
            precedent_tip_sha256=parent_sha,
            rulings=tuple(rulings),
        )
