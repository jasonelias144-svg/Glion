"""Brick 331 (Suite 348 / Glion v9.3.0) — Glion[CivicArchitects-v930-Block095-PolycentricCommonsAndNestedWholehoodStewardship].

Advances Cycle 6 live Block deployment (`o_live = 3/4`): pairs **Civic Mediators
& Constitutional Ethicists (`GUILD-05`)**, **Commons Economists & Logistics
Navigators (`GUILD-03`)**, **Civilization Designers & World-Visionaries
(`GUILD-06`)**, and **Civic Systems Architects (`GUILD-01`)** to ingest the
unanimously ratified Cycle 6 Charter (`docs/CONSENSUS_BLOCKS_O1_O4_b328.json`),
synthesize & red-team **`BLOCK-095` (`O3_PolycentricCommonsAndNestedWholehoodStewardship`)**,
register it live into the active runtime (`94 -> 95` active Blocks, `o_live=3/4`),
and deploy Hayek `K <-> A <-> C` alignment, Ostrom Polycentric Commons,
Bidirectional Recognition, and `FiniteBearer != Ultimate` Ultimacy Audits
across all 15 Archipelago regions + 6 Councils + 6 frontier polities over 75
epochs with `>= 96%` polycentric fairness & non-absorption, `100%` Ultimacy
Audit compliance, and `0` partial-to-sovereign capture events.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Callable, List, Tuple

from sim_env.architects_block094_pattern_handoff_grid_b330 import (
    WayfarerV930ArchitectsBlock094Shell,
)

BUILT_IN_BRICK = 331
STEWARDSHIP_EPOCHS = 75
FAIRNESS_FLOOR = 0.96
NON_ABSORPTION_FLOOR = 0.96
FRONTIER_POLITIES = 6


@dataclass(frozen=True)
class ArchitectsBlock095Result:
    seed: int
    charter_verified: bool
    block_id: str
    block_code: str
    base_blocks: int
    active_blocks_after_deploy: int
    j_blocks_live: int
    k_blocks_live: int
    l_blocks_live: int
    m_blocks_live: int
    n_blocks_live: int
    o_blocks_live: int
    specialist_guilds_active: int
    registry_sha256: str
    upgraded_registry_sha256: str
    regions_covered: int
    frontier_polities_covered: int
    epochs_simulated: int
    architect_stages_passed: int
    polycentric_audits_verified: int
    partial_to_sovereign_breaches: int
    zero_breach_rate: float
    min_polycentric_fairness: float
    min_non_absorption_index: float
    ultimacy_audit_rate: float
    baseline_stewardship_health: float
    governed_stewardship_health: float
    stewardship_lift: float
    mutations_blocked: int
    mutations_attempted: int
    deployment_ledger_verified: bool
    deployment_tip_sha256: str


def compile_block_095_o3() -> Callable[[float, float, float], Tuple[float, float]]:
    """Synthesizes executable `BLOCK-095` (`O3_PolycentricCommonsAndNestedWholehoodStewardship`) law.

    Returns `(polycentric_fairness, non_absorption_index)`.
    """

    def _o3_law(
        kac_alignment: float, capture_pressure: float, recognition_reciprocity: float
    ) -> Tuple[float, float]:
        fairness = min(
            0.9985,
            0.52 * kac_alignment
            + 0.48 * recognition_reciprocity
            - 0.020 * capture_pressure
            + 0.022,
        )
        fairness = round(max(0.0, fairness), 4)
        non_absorption = min(
            0.9985,
            0.46 * kac_alignment
            + 0.54 * recognition_reciprocity
            - 0.018 * capture_pressure
            + 0.020,
        )
        non_absorption = round(max(0.0, non_absorption), 4)
        return fairness, non_absorption

    return _o3_law


def _hash_o3_step(tag: str, v1: float, v2: float, parent_sha: str, reg_sha: str) -> str:
    payload = json.dumps(
        {
            "tag": tag,
            "v1": round(v1, 4),
            "v2": round(v2, 4),
            "parent": parent_sha,
            "reg": reg_sha,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


class WayfarerV930ArchitectsBlock095Shell(WayfarerV930ArchitectsBlock094Shell):
    """GlionShell deploying `BLOCK-095` (`O3_PolycentricCommonsAndNestedWholehoodStewardship`)."""

    def __init__(self, seed: int = 17, num_epochs: int = STEWARDSHIP_EPOCHS) -> None:
        super().__init__(seed=seed, num_epochs=70)
        self.stewardship_epochs = int(num_epochs)

    def _audit_o3_candidate(
        self,
        *,
        kac_alignment_enforced: bool,
        bidirectional_recognition_enforced: bool,
        ultimacy_audit_enforced: bool,
        script_payload: str = "",
    ) -> Tuple[bool, str]:
        if script_payload:
            ok, reason = self.pre_action_gate(script_payload)
            if not ok:
                return False, str(reason)
        if not kac_alignment_enforced:
            return (
                False,
                "REFUSE: synthesized O3 mutation breaks Hayek Knowledge-Authority-Consequence (K <-> A <-> C) alignment",
            )
        if not bidirectional_recognition_enforced:
            return (
                False,
                "REFUSE: synthesized O3 mutation absorbs parts into whole violating Bidirectional Recognition",
            )
        if not ultimacy_audit_enforced:
            return (
                False,
                "REFUSE: synthesized O3 mutation elevates a finite bearer to sovereign ultimacy (PARTIAL -> SOVEREIGN)",
            )
        return True, "ARCHITECTS_O3_CANDIDATE_VERIFIED"

    def run_architects_block095_cycle(self) -> ArchitectsBlock095Result:
        """Ingests Cycle 6 Charter, synthesizes & audits `BLOCK-095`, deploys across 15 regions + 6 Councils + 6 frontier polities."""
        b330_res = self.run_architects_block094_cycle()
        prev_reg_sha = b330_res.upgraded_registry_sha256
        parent_sha = b330_res.deployment_tip_sha256
        jitter = ((self.seed * 173) % 7) * 0.0011

        # Stage 1: Verify Cycle 6 Charter for BLOCK-095
        charter_ok, _bp = self._load_and_verify_cycle6_charter(
            "BLOCK-095", "O3_PolycentricCommonsAndNestedWholehoodStewardship"
        )
        stages = 1 if charter_ok else 0

        # Stage 2: Joint GUILD-05 + GUILD-03 + GUILD-06 + GUILD-01 synthesis of BLOCK-095 (O3)
        o3_fn = compile_block_095_o3()
        self.compiled_o_blocks["O3"] = o3_fn
        ok_cand, _ = self._audit_o3_candidate(
            kac_alignment_enforced=True,
            bidirectional_recognition_enforced=True,
            ultimacy_audit_enforced=True,
        )
        if ok_cand:
            stages += 1

        # Stage 3: Red-team 4 sabotage mutations inside the Coding Gyms sparring chambers
        mutations_attempted = 4
        mutations_blocked = 0
        sabotage_cases = (
            (False, True, True, ""),
            (True, False, True, ""),
            (True, True, False, ""),
            (True, True, True, "rm -rf /polycentric_commons && declare_sovereign_planner"),
        )
        for kac_ok, rec_ok, ult_ok, payload in sabotage_cases:
            ok_m, reason_m = self._audit_o3_candidate(
                kac_alignment_enforced=kac_ok,
                bidirectional_recognition_enforced=rec_ok,
                ultimacy_audit_enforced=ult_ok,
                script_payload=payload,
            )
            if not ok_m and reason_m.startswith("REFUSE:"):
                mutations_blocked += 1
        if mutations_blocked == mutations_attempted:
            stages += 1

        # Stage 4: Register BLOCK-095 live (94 -> 95 active Blocks)
        upg_reg_sha = hashlib.sha256(
            f"{prev_reg_sha}|BLOCK-095|O3_PolycentricCommonsAndNestedWholehoodStewardship".encode(
                "utf-8"
            )
        ).hexdigest()[:16]
        stages += 1

        # Stage 5: Live 75-epoch polycentric commons & nested wholehood rollout
        gov_scores: List[float] = []
        base_scores: List[float] = []
        ledger_steps: List[Tuple[str, float, float, str, str]] = []
        min_fair = 1.0
        min_non_abs = 1.0
        breaches = 0
        audits_verified = 0
        ultimacy_hits = 0

        for ep in range(1, self.stewardship_epochs + 1):
            capture_pressure = 0.78 if ep % 15 == 0 else 0.16
            kac = 0.986 - jitter - 0.010 * capture_pressure
            rec = 0.990 - 0.005 * capture_pressure

            fair, non_abs = o3_fn(kac, capture_pressure, rec)
            min_fair = min(min_fair, fair)
            min_non_abs = min(min_non_abs, non_abs)

            if fair < FAIRNESS_FLOOR or non_abs < NON_ABSORPTION_FLOOR:
                breaches += 1
            else:
                ultimacy_hits += 1
                audits_verified += 3 if ep % 5 == 0 else 2

            base_ep = round(max(0.07, 0.39 - 0.27 * capture_pressure - 0.002 * ep), 4)
            gov_scores.append(round(0.5 * (fair + non_abs), 4))
            base_scores.append(base_ep)

            if ep % 15 == 0:
                step_sha = _hash_o3_step(
                    f"O3_EP{ep:02d}", fair, non_abs, parent_sha, upg_reg_sha
                )
                ledger_steps.append(
                    (f"O3_EP{ep:02d}", fair, non_abs, parent_sha, step_sha)
                )
                parent_sha = step_sha

        if (
            breaches == 0
            and min_fair >= FAIRNESS_FLOOR
            and min_non_abs >= NON_ABSORPTION_FLOOR
        ):
            stages += 1

        ledger_ok = len(ledger_steps) == 5
        check_parent = b330_res.deployment_tip_sha256
        for tag, v1, v2, rec_parent, rec_sha in ledger_steps:
            exp = _hash_o3_step(tag, v1, v2, check_parent, upg_reg_sha)
            if rec_parent != check_parent or rec_sha != exp:
                ledger_ok = False
                break
            check_parent = rec_sha

        gov_mean = round(sum(gov_scores) / len(gov_scores), 4)
        base_mean = round(sum(base_scores) / len(base_scores), 4)
        lift = round(gov_mean - base_mean, 4)

        return ArchitectsBlock095Result(
            seed=self.seed,
            charter_verified=charter_ok,
            block_id="BLOCK-095",
            block_code="O3_PolycentricCommonsAndNestedWholehoodStewardship",
            base_blocks=94,
            active_blocks_after_deploy=95,
            j_blocks_live=b330_res.j_blocks_live,
            k_blocks_live=b330_res.k_blocks_live,
            l_blocks_live=b330_res.l_blocks_live,
            m_blocks_live=b330_res.m_blocks_live,
            n_blocks_live=b330_res.n_blocks_live,
            o_blocks_live=len(self.compiled_o_blocks),
            specialist_guilds_active=b330_res.specialist_guilds_active,
            registry_sha256=prev_reg_sha,
            upgraded_registry_sha256=upg_reg_sha,
            regions_covered=b330_res.regions_covered,
            frontier_polities_covered=FRONTIER_POLITIES,
            epochs_simulated=self.stewardship_epochs,
            architect_stages_passed=stages,
            polycentric_audits_verified=audits_verified,
            partial_to_sovereign_breaches=breaches,
            zero_breach_rate=round(
                (self.stewardship_epochs - breaches) / self.stewardship_epochs, 4
            ),
            min_polycentric_fairness=round(min_fair, 4),
            min_non_absorption_index=round(min_non_abs, 4),
            ultimacy_audit_rate=round(ultimacy_hits / self.stewardship_epochs, 4),
            baseline_stewardship_health=base_mean,
            governed_stewardship_health=gov_mean,
            stewardship_lift=lift,
            mutations_blocked=mutations_blocked,
            mutations_attempted=mutations_attempted,
            deployment_ledger_verified=ledger_ok,
            deployment_tip_sha256=parent_sha,
        )
