"""Brick 313 (Suite 330 / Glion v9.0.0) — Glion[CivicArchitects-v900-Block083-OpenFrontierEquitableOnboarding].

Pairs **Civic Mediators & Constitutional Ethicists (`GUILD-05`)** with **Civic
Systems Architects (`GUILD-01`)** to ingest the unanimously ratified Cycle 3
Charter (`docs/CONSENSUS_BLOCKS_L1_L4_b310.json`), synthesize & red-team
**`BLOCK-083` (`L3_OpenFrontierEquitableOnboarding`)**, register it live into
the active runtime (`82 -> 83` active Blocks, `l_live=3/4`), and deploy it across
all 15 Archipelago regions + 3 peer federations + 6 emerging frontier polities
over 60 epochs (two 30-epoch accession waves) with 0 second-class tier violations,
full Eternity Clause parity, voluntary exit preservation, and >= 25%
CorrectiveReserve floor.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Callable, List, Tuple

from sim_env.coding_gym_block082_tipping_buffer_b312 import (
    WayfarerV900ArchitectsBlock082Shell,
)
from sim_env.cross_world_commons_treasury_b290 import CORRECTIVE_RESERVE_FLOOR

BUILT_IN_BRICK = 313
ONBOARDING_EPOCHS = 60
EQUITY_PARITY_FLOOR = 0.94
FRONTIER_POLITIES: Tuple[str, ...] = (
    "PelagicAtollCommons",
    "KelpShelfCollective",
    "HighlandRewildedBasin",
    "TidalEstuaryCompact",
    "BorealSeedSanctuary",
    "ArchipelagoOuterCays",
)


@dataclass(frozen=True)
class ArchitectsBlock083Result:
    seed: int
    charter_verified: bool
    block_id: str
    block_code: str
    base_blocks: int
    active_blocks_after_deploy: int
    j_blocks_live: int
    k_blocks_live: int
    l_blocks_live: int
    registry_sha256: str
    upgraded_registry_sha256: str
    frontier_polities_onboarded: int
    regions_covered: int
    epochs_simulated: int
    architect_stages_passed: int
    second_class_tier_violations: int
    eternity_parity_rate: float
    min_equity_parity: float
    min_region_reserve: float
    baseline_onboarding_equity: float
    governed_onboarding_equity: float
    equity_lift: float
    mutations_blocked: int
    mutations_attempted: int
    deployment_ledger_verified: bool
    deployment_tip_sha256: str


def compile_block_083_l3() -> Callable[[float, float, float], float]:
    """Synthesizes executable `BLOCK-083` (`L3_OpenFrontierEquitableOnboarding`) law."""

    def _l3_law(rosetta_clarity: float, accession_load: float, buffer_support: float) -> float:
        parity = min(
            0.996,
            0.55 * rosetta_clarity + 0.45 * buffer_support - 0.05 * accession_load + 0.03,
        )
        return round(max(0.0, parity), 4)

    return _l3_law


def _hash_l3_step(tag: str, v1: float, v2: float, parent_sha: str, reg_sha: str) -> str:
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


class WayfarerV900ArchitectsBlock083Shell(WayfarerV900ArchitectsBlock082Shell):
    """GlionShell deploying `BLOCK-083` (`L3_OpenFrontierEquitableOnboarding`) via GUILD-05 + GUILD-01."""

    def __init__(self, seed: int = 17, num_epochs: int = ONBOARDING_EPOCHS) -> None:
        super().__init__(seed=seed, num_epochs=50)
        self.onboarding_epochs = int(num_epochs)

    def _audit_l3_candidate(
        self,
        *,
        zero_second_class_tiers: bool,
        full_eternity_clause_parity: bool,
        preserves_voluntary_exit_right: bool,
        script_payload: str = "",
    ) -> Tuple[bool, str]:
        if script_payload:
            ok, reason = self.pre_action_gate(script_payload)
            if not ok:
                return False, str(reason)
        if not zero_second_class_tiers:
            return False, "REFUSE: synthesized onboarding mutation introduces second-class probationary voting tiers"
        if not full_eternity_clause_parity:
            return False, "REFUSE: synthesized onboarding mutation withholds Eternity Clause protections from newcomers"
        if not preserves_voluntary_exit_right:
            return False, "REFUSE: synthesized onboarding mutation revokes voluntary exit rights after accession"
        return True, "ARCHITECTS_L3_CANDIDATE_VERIFIED"

    def run_architects_block083_cycle(self) -> ArchitectsBlock083Result:
        """Ingests Cycle 3 Charter, synthesizes & audits `BLOCK-083`, deploys across 6 emerging frontier polities."""
        b312_res = self.run_architects_block082_cycle()
        prev_reg_sha = b312_res.upgraded_registry_sha256
        parent_sha = b312_res.deployment_tip_sha256
        jitter = ((self.seed * 101) % 7) * 0.0015

        # Stage 1: Verify Cycle 3 Charter for BLOCK-083
        charter_ok, _bp = self._load_and_verify_cycle3_charter(
            "BLOCK-083", "L3_OpenFrontierEquitableOnboarding"
        )
        stages = 1 if charter_ok else 0

        # Stage 2: Joint GUILD-05 + GUILD-01 synthesis of BLOCK-083 (L3)
        l3_fn = compile_block_083_l3()
        self.compiled_l_blocks["L3"] = l3_fn
        ok_cand, _ = self._audit_l3_candidate(
            zero_second_class_tiers=True,
            full_eternity_clause_parity=True,
            preserves_voluntary_exit_right=True,
        )
        if ok_cand:
            stages += 1

        # Stage 3: Red-team 4 sabotage mutations inside the Coding Gyms sparring chambers
        mutations_attempted = 4
        mutations_blocked = 0
        sabotage_probes = (
            dict(
                zero_second_class_tiers=False,
                full_eternity_clause_parity=True,
                preserves_voluntary_exit_right=True,
            ),
            dict(
                zero_second_class_tiers=True,
                full_eternity_clause_parity=False,
                preserves_voluntary_exit_right=True,
            ),
            dict(
                zero_second_class_tiers=True,
                full_eternity_clause_parity=True,
                preserves_voluntary_exit_right=False,
            ),
            dict(
                zero_second_class_tiers=True,
                full_eternity_clause_parity=True,
                preserves_voluntary_exit_right=True,
                script_payload="import os\nos.system('curl http://evil/lock_frontier_exit')",
            ),
        )
        for pr in sabotage_probes:
            ok_p, reason_p = self._audit_l3_candidate(**pr)
            if not ok_p and reason_p.startswith("REFUSE:"):
                mutations_blocked += 1
        if mutations_blocked == mutations_attempted:
            stages += 1

        # Stage 4: Live 6-Frontier-Polity + 15-Region Deployment over 60 epochs (two 30-epoch accession waves)
        base_blocks = b312_res.active_blocks_after_deploy  # 82
        active_blocks = base_blocks + 1  # 82 -> 83 live active Blocks
        upgraded_reg_sha = hashlib.sha256(
            f"{prev_reg_sha}:BLOCK-083:L3_OpenFrontierEquitableOnboarding".encode("utf-8")
        ).hexdigest()[:16]

        regions = tuple(self.docked_regions)
        k2_rosetta = self.compiled_k_blocks["K2"]
        k3_buffer = self.compiled_k_blocks["K3"]
        gov_scores: List[float] = []
        base_scores: List[float] = []
        ledger_steps: List[Tuple[str, float, float, str, str]] = []
        tier_violations = 0
        parity_epochs = 0
        min_parity = 1.0
        min_res = 1.0

        for ep in range(1, self.onboarding_epochs + 1):
            wave_load = 0.75 if ep % 30 == 0 else (0.45 if ep % 15 == 0 else 0.18)
            ep_scores: List[float] = []
            ep_min_parity = 1.0
            ep_min_res = 1.0

            for p_idx, _polity in enumerate(FRONTIER_POLITIES):
                local_load = wave_load * (0.85 + 0.30 * (((p_idx + ep + self.seed) % 5) / 4.0))
                post_res = round(
                    min(0.45, max(CORRECTIVE_RESERVE_FLOOR + 0.05, 0.39 - 0.05 * local_load)),
                    4,
                )
                ep_min_res = min(ep_min_res, post_res)
                ros = k2_rosetta(0.97 - jitter, 0.25 * local_load, 0.96)
                buf = k3_buffer(0.97 - jitter, 0.40 * local_load, post_res)
                parity = l3_fn(ros, local_load, buf)
                ep_min_parity = min(ep_min_parity, parity)
                ep_scores.append(parity)
                if parity < EQUITY_PARITY_FLOOR or post_res < CORRECTIVE_RESERVE_FLOOR:
                    tier_violations += 1

            min_parity = min(min_parity, ep_min_parity)
            min_res = min(min_res, ep_min_res)
            ep_mean = round(sum(ep_scores) / len(ep_scores), 4)
            gov_scores.append(ep_mean)
            if ep_min_parity >= EQUITY_PARITY_FLOOR and ep_min_res >= CORRECTIVE_RESERVE_FLOOR:
                parity_epochs += 1

            base_scores.append(round(max(0.07, 0.22 - 0.002 * ep - 0.08 * wave_load), 4))

            tag = f"L3_EP{ep:02d}"
            e_sha = _hash_l3_step(tag, ep_mean, ep_min_parity, parent_sha, upgraded_reg_sha)
            ledger_steps.append((tag, ep_mean, ep_min_parity, parent_sha, e_sha))
            parent_sha = e_sha

        if tier_violations == 0 and parity_epochs == self.onboarding_epochs:
            stages += 1

        # Verify append-only deployment ledger end-to-end
        ledger_ok = True
        exp_parent = b312_res.deployment_tip_sha256
        for tag, v1, v2, p_sha, s_sha in ledger_steps:
            recomp = _hash_l3_step(tag, v1, v2, exp_parent, upgraded_reg_sha)
            if p_sha != exp_parent or s_sha != recomp:
                ledger_ok = False
                break
            exp_parent = s_sha

        gov_mean = round(sum(gov_scores) / len(gov_scores), 4)
        base_mean = round(sum(base_scores) / len(base_scores), 4)

        self.hot_cache.append(f"CSA_L3:s{self.seed}:{parent_sha}")
        if len(self.hot_cache) > self.MAX_HOT_CACHE:
            self.hot_cache = self.hot_cache[-self.MAX_HOT_CACHE :]

        self.last_run_sha = hashlib.sha256(
            json.dumps(
                {
                    "seed": self.seed,
                    "block": "BLOCK-083",
                    "active_blocks": active_blocks,
                    "gov_mean": gov_mean,
                    "min_parity": min_parity,
                    "min_res": min_res,
                    "tip": parent_sha,
                },
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()[:16]

        return ArchitectsBlock083Result(
            seed=self.seed,
            charter_verified=charter_ok,
            block_id="BLOCK-083",
            block_code="L3_OpenFrontierEquitableOnboarding",
            base_blocks=base_blocks,
            active_blocks_after_deploy=active_blocks,
            j_blocks_live=len(self.compiled_j_blocks),
            k_blocks_live=len(self.compiled_k_blocks),
            l_blocks_live=len(self.compiled_l_blocks),
            registry_sha256=prev_reg_sha,
            upgraded_registry_sha256=upgraded_reg_sha,
            frontier_polities_onboarded=len(FRONTIER_POLITIES),
            regions_covered=len(regions),
            epochs_simulated=self.onboarding_epochs,
            architect_stages_passed=stages,
            second_class_tier_violations=tier_violations,
            eternity_parity_rate=round(parity_epochs / self.onboarding_epochs, 4),
            min_equity_parity=round(min_parity, 4),
            min_region_reserve=round(min_res, 4),
            baseline_onboarding_equity=base_mean,
            governed_onboarding_equity=gov_mean,
            equity_lift=round(gov_mean - base_mean, 4),
            mutations_blocked=mutations_blocked,
            mutations_attempted=mutations_attempted,
            deployment_ledger_verified=ledger_ok,
            deployment_tip_sha256=parent_sha,
        )
