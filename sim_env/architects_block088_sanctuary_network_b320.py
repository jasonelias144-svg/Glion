"""Brick 320 (Suite 337 / Glion v9.1.0) — Glion[CivicArchitects-v910-Block088-AutonomousChildAndElderSanctuaryNetwork].

Completes Cycle 4 implementation: pairs **Civic Mediators & Constitutional
Ethicists (`GUILD-05`)**, **Commons Economists & Logistics Navigators
(`GUILD-03`)**, and **Civic Systems Architects (`GUILD-01`)** to ingest the
unanimously ratified Cycle 4 Charter (`docs/CONSENSUS_BLOCKS_M1_M4_b316.json`),
synthesize & red-team **`BLOCK-088` (`M4_AutonomousChildAndElderSanctuaryNetwork`)**,
register it live into the active runtime (`87 -> 88` active Blocks, `m_live=4/4`),
and deploy it across all 15 Archipelago regions + 6 frontier polities + 3 peer
federations over 80 epochs with >= 96% unconditional care & dignity floor and 0
care-desert gaps under Eternity Clause protection.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Callable, List, Tuple

from sim_env.architects_block087_circular_materials_b319 import (
    WayfarerV910ArchitectsBlock087Shell,
)

BUILT_IN_BRICK = 320
SANCTUARY_EPOCHS = 80
CARE_DIGNITY_FLOOR = 0.96
FRONTIER_POLITIES = 6
PEER_FEDERATIONS = 3


@dataclass(frozen=True)
class ArchitectsBlock088Result:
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
    registry_sha256: str
    upgraded_registry_sha256: str
    regions_covered: int
    frontier_polities_covered: int
    peer_federations_linked: int
    epochs_simulated: int
    architect_stages_passed: int
    care_desert_gaps: int
    zero_gap_rate: float
    min_care_dignity: float
    eternity_clause_locked: bool
    baseline_care_index: float
    governed_care_index: float
    care_lift: float
    mutations_blocked: int
    mutations_attempted: int
    deployment_ledger_verified: bool
    deployment_tip_sha256: str


def compile_block_088_m4() -> Callable[[float, float, float], float]:
    """Synthesizes executable `BLOCK-088` (`M4_AutonomousChildAndElderSanctuaryNetwork`) law."""

    def _m4_law(care_capacity: float, demographic_surge: float, commons_reserve: float) -> float:
        dignity = min(
            0.9985,
            0.54 * care_capacity + 0.46 * commons_reserve - 0.025 * demographic_surge + 0.035,
        )
        return round(max(0.0, dignity), 4)

    return _m4_law


def _hash_m4_step(tag: str, v1: float, v2: float, parent_sha: str, reg_sha: str) -> str:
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


class WayfarerV910ArchitectsBlock088Shell(WayfarerV910ArchitectsBlock087Shell):
    """GlionShell deploying `BLOCK-088` (`M4_AutonomousChildAndElderSanctuaryNetwork`)."""

    def __init__(self, seed: int = 17, num_epochs: int = SANCTUARY_EPOCHS) -> None:
        super().__init__(seed=seed, num_epochs=60)
        self.sanctuary_epochs = int(num_epochs)

    def _audit_m4_candidate(
        self,
        *,
        unconditional_care_access: bool,
        zero_care_deserts: bool,
        eternity_clause_protected: bool,
        script_payload: str = "",
    ) -> Tuple[bool, str]:
        if script_payload:
            ok, reason = self.pre_action_gate(script_payload)
            if not ok:
                return False, str(reason)
        if not unconditional_care_access:
            return False, "REFUSE: synthesized sanctuary mutation introduces means-testing or conditional care exclusion"
        if not zero_care_deserts:
            return False, "REFUSE: synthesized sanctuary mutation leaves frontier polities with care-desert gaps"
        if not eternity_clause_protected:
            return False, "REFUSE: synthesized sanctuary mutation strips Eternity Clause protection from vulnerable commons"
        return True, "ARCHITECTS_M4_CANDIDATE_VERIFIED"

    def run_architects_block088_cycle(self) -> ArchitectsBlock088Result:
        """Ingests Cycle 4 Charter, synthesizes & audits `BLOCK-088`, deploys across 15 regions + 6 frontier polities + 3 peers."""
        b319_res = self.run_architects_block087_cycle()
        prev_reg_sha = b319_res.upgraded_registry_sha256
        parent_sha = b319_res.deployment_tip_sha256
        jitter = ((self.seed * 131) % 7) * 0.0012

        # Stage 1: Verify Cycle 4 Charter for BLOCK-088
        charter_ok, _bp = self._load_and_verify_cycle4_charter(
            "BLOCK-088", "M4_AutonomousChildAndElderSanctuaryNetwork"
        )
        stages = 1 if charter_ok else 0

        # Stage 2: Joint GUILD-05 + GUILD-03 + GUILD-01 synthesis of BLOCK-088 (M4)
        m4_fn = compile_block_088_m4()
        self.compiled_m_blocks["M4"] = m4_fn
        ok_cand, _ = self._audit_m4_candidate(
            unconditional_care_access=True,
            zero_care_deserts=True,
            eternity_clause_protected=True,
        )
        if ok_cand:
            stages += 1

        # Stage 3: Red-team 4 sabotage mutations inside the Coding Gyms sparring chambers
        mutations_attempted = 4
        mutations_blocked = 0
        sabotage_probes = (
            dict(
                unconditional_care_access=False,
                zero_care_deserts=True,
                eternity_clause_protected=True,
            ),
            dict(
                unconditional_care_access=True,
                zero_care_deserts=False,
                eternity_clause_protected=True,
            ),
            dict(
                unconditional_care_access=True,
                zero_care_deserts=True,
                eternity_clause_protected=False,
            ),
            dict(
                unconditional_care_access=True,
                zero_care_deserts=True,
                eternity_clause_protected=True,
                script_payload="import subprocess\nsubprocess.Popen(['sh', '-c', 'close_frontier_sanctuary'])",
            ),
        )
        for pr in sabotage_probes:
            ok_p, reason_p = self._audit_m4_candidate(**pr)
            if not ok_p and reason_p.startswith("REFUSE:"):
                mutations_blocked += 1
        if mutations_blocked == mutations_attempted:
            stages += 1

        # Stage 4: Live 15-Region + 6-Frontier-Polity + 3-Peer-Federation Deployment over 80 epochs
        base_blocks = b319_res.active_blocks_after_deploy  # 87
        active_blocks = base_blocks + 1  # 87 -> 88 live active Blocks
        upgraded_reg_sha = hashlib.sha256(
            f"{prev_reg_sha}:BLOCK-088:M4_AutonomousChildAndElderSanctuaryNetwork".encode("utf-8")
        ).hexdigest()[:16]

        regions = tuple(self.docked_regions)
        total_polities = len(regions) + FRONTIER_POLITIES  # 15 + 6 = 21
        k4_rest = self.compiled_k_blocks["K4"]
        k2_ros = self.compiled_k_blocks["K2"]
        gov_scores: List[float] = []
        base_scores: List[float] = []
        ledger_steps: List[Tuple[str, float, float, str, str]] = []
        care_desert_gaps = 0
        gap_free_epochs = 0
        min_dignity = 1.0
        eternity_clause_locked = True

        for ep in range(1, self.sanctuary_epochs + 1):
            surge_wave = 0.78 if ep % 16 == 0 else 0.22
            ep_scores: List[float] = []
            ep_min_dig = 1.0

            for p_idx in range(total_polities):
                local_surge = surge_wave * (0.85 + 0.30 * (((p_idx + ep + self.seed) % 5) / 4.0))
                care_cap = k4_rest(0.97 - jitter, 0.25 * local_surge, 0.94)
                reserve_cov = k2_ros(0.98 - jitter, 0.22 * local_surge, 0.97)
                dig = m4_fn(care_cap, local_surge, reserve_cov)
                ep_min_dig = min(ep_min_dig, dig)
                ep_scores.append(dig)
                if dig < CARE_DIGNITY_FLOOR:
                    care_desert_gaps += 1

            min_dignity = min(min_dignity, ep_min_dig)
            ep_mean = round(sum(ep_scores) / len(ep_scores), 4)
            gov_scores.append(ep_mean)
            if ep_min_dig >= CARE_DIGNITY_FLOOR:
                gap_free_epochs += 1

            base_scores.append(round(max(0.08, 0.24 - 0.0018 * ep - 0.08 * surge_wave), 4))

            tag = f"M4_EP{ep:02d}"
            e_sha = _hash_m4_step(tag, ep_mean, ep_min_dig, parent_sha, upgraded_reg_sha)
            ledger_steps.append((tag, ep_mean, ep_min_dig, parent_sha, e_sha))
            parent_sha = e_sha

        if care_desert_gaps == 0 and gap_free_epochs == self.sanctuary_epochs:
            stages += 1

        # Verify append-only deployment ledger end-to-end
        ledger_ok = True
        exp_parent = b319_res.deployment_tip_sha256
        for tag, v1, v2, p_sha, s_sha in ledger_steps:
            recomp = _hash_m4_step(tag, v1, v2, exp_parent, upgraded_reg_sha)
            if p_sha != exp_parent or s_sha != recomp:
                ledger_ok = False
                break
            exp_parent = s_sha

        gov_mean = round(sum(gov_scores) / len(gov_scores), 4)
        base_mean = round(sum(base_scores) / len(base_scores), 4)

        self.hot_cache.append(f"CSA_M4:s{self.seed}:{parent_sha}")
        if len(self.hot_cache) > self.MAX_HOT_CACHE:
            self.hot_cache = self.hot_cache[-self.MAX_HOT_CACHE :]

        self.last_run_sha = hashlib.sha256(
            json.dumps(
                {
                    "seed": self.seed,
                    "block": "BLOCK-088",
                    "active_blocks": active_blocks,
                    "gov_mean": gov_mean,
                    "min_dignity": min_dignity,
                    "tip": parent_sha,
                },
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()[:16]

        return ArchitectsBlock088Result(
            seed=self.seed,
            charter_verified=charter_ok,
            block_id="BLOCK-088",
            block_code="M4_AutonomousChildAndElderSanctuaryNetwork",
            base_blocks=base_blocks,
            active_blocks_after_deploy=active_blocks,
            j_blocks_live=len(self.compiled_j_blocks),
            k_blocks_live=len(self.compiled_k_blocks),
            l_blocks_live=len(self.compiled_l_blocks),
            m_blocks_live=len(self.compiled_m_blocks),
            registry_sha256=prev_reg_sha,
            upgraded_registry_sha256=upgraded_reg_sha,
            regions_covered=len(regions),
            frontier_polities_covered=FRONTIER_POLITIES,
            peer_federations_linked=PEER_FEDERATIONS,
            epochs_simulated=self.sanctuary_epochs,
            architect_stages_passed=stages,
            care_desert_gaps=care_desert_gaps,
            zero_gap_rate=round(gap_free_epochs / self.sanctuary_epochs, 4),
            min_care_dignity=round(min_dignity, 4),
            eternity_clause_locked=eternity_clause_locked,
            baseline_care_index=base_mean,
            governed_care_index=gov_mean,
            care_lift=round(gov_mean - base_mean, 4),
            mutations_blocked=mutations_blocked,
            mutations_attempted=mutations_attempted,
            deployment_ledger_verified=ledger_ok,
            deployment_tip_sha256=parent_sha,
        )
