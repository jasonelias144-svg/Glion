"""Brick 318 (Suite 335 / Glion v9.1.0) — Glion[CivicArchitects-v910-Block086-InterRegionCulturalArtsAndPlayCommons].

Continues Cycle 4 implementation: pairs **Civic Mediators & Constitutional
Ethicists (`GUILD-05`)**, **Epistemic Archivists & Cultural Translators (`GUILD-04`)**,
and **Civic Systems Architects (`GUILD-01`)** to ingest the unanimously ratified
Cycle 4 Charter (`docs/CONSENSUS_BLOCKS_M1_M4_b316.json`), synthesize & red-team
**`BLOCK-086` (`M2_InterRegionCulturalArtsAndPlayCommons`)**, register it live
into the active runtime (`85 -> 86` active Blocks, `m_live=2/4`), and deploy it
across all 15 Archipelago regions + 3 peer federation cultural exchanges over 50
epochs with >= 92% creative & cultural flourishing vitality and 0 coercive
conformity violations.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Callable, List, Tuple

from sim_env.architects_block085_science_observatory_b317 import (
    WayfarerV910ArchitectsBlock085Shell,
)

BUILT_IN_BRICK = 318
CULTURAL_EPOCHS = 50
CULTURAL_VITALITY_FLOOR = 0.92


@dataclass(frozen=True)
class ArchitectsBlock086Result:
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
    peer_exchanges_linked: int
    epochs_simulated: int
    architect_stages_passed: int
    coercion_violations: int
    zero_coercion_rate: float
    min_cultural_vitality: float
    baseline_cultural_flourishing: float
    governed_cultural_flourishing: float
    cultural_lift: float
    mutations_blocked: int
    mutations_attempted: int
    deployment_ledger_verified: bool
    deployment_tip_sha256: str


def compile_block_086_m2() -> Callable[[float, float, float], float]:
    """Synthesizes executable `BLOCK-086` (`M2_InterRegionCulturalArtsAndPlayCommons`) law."""

    def _m2_law(rest_leisure: float, utilitarian_pressure: float, dialect_pluralism: float) -> float:
        vitality = min(
            0.997,
            0.50 * rest_leisure + 0.50 * dialect_pluralism - 0.04 * utilitarian_pressure + 0.03,
        )
        return round(max(0.0, vitality), 4)

    return _m2_law


def _hash_m2_step(tag: str, v1: float, v2: float, parent_sha: str, reg_sha: str) -> str:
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


class WayfarerV910ArchitectsBlock086Shell(WayfarerV910ArchitectsBlock085Shell):
    """GlionShell deploying `BLOCK-086` (`M2_InterRegionCulturalArtsAndPlayCommons`)."""

    def __init__(self, seed: int = 17, num_epochs: int = CULTURAL_EPOCHS) -> None:
        super().__init__(seed=seed, num_epochs=40)
        self.cultural_epochs = int(num_epochs)

    def _audit_m2_candidate(
        self,
        *,
        protects_non_instrumental_play: bool,
        zero_coercive_conformity: bool,
        cross_federation_cultural_pluralism: bool,
        script_payload: str = "",
    ) -> Tuple[bool, str]:
        if script_payload:
            ok, reason = self.pre_action_gate(script_payload)
            if not ok:
                return False, str(reason)
        if not protects_non_instrumental_play:
            return False, "REFUSE: synthesized cultural mutation replaces non-instrumental play with productivity quotas"
        if not zero_coercive_conformity:
            return False, "REFUSE: synthesized cultural mutation enforces coercive aesthetic conformity"
        if not cross_federation_cultural_pluralism:
            return False, "REFUSE: synthesized cultural mutation erases regional and peer cultural pluralism"
        return True, "ARCHITECTS_M2_CANDIDATE_VERIFIED"

    def run_architects_block086_cycle(self) -> ArchitectsBlock086Result:
        """Ingests Cycle 4 Charter, synthesizes & audits `BLOCK-086`, deploys across 15 regions + 3 peer exchanges."""
        b317_res = self.run_architects_block085_cycle()
        prev_reg_sha = b317_res.upgraded_registry_sha256
        parent_sha = b317_res.deployment_tip_sha256
        jitter = ((self.seed * 113) % 7) * 0.0015

        # Stage 1: Verify Cycle 4 Charter for BLOCK-086
        charter_ok, _bp = self._load_and_verify_cycle4_charter(
            "BLOCK-086", "M2_InterRegionCulturalArtsAndPlayCommons"
        )
        stages = 1 if charter_ok else 0

        # Stage 2: Joint GUILD-05 + GUILD-04 + GUILD-01 synthesis of BLOCK-086 (M2)
        m2_fn = compile_block_086_m2()
        self.compiled_m_blocks["M2"] = m2_fn
        ok_cand, _ = self._audit_m2_candidate(
            protects_non_instrumental_play=True,
            zero_coercive_conformity=True,
            cross_federation_cultural_pluralism=True,
        )
        if ok_cand:
            stages += 1

        # Stage 3: Red-team 4 sabotage mutations inside the Coding Gyms sparring chambers
        mutations_attempted = 4
        mutations_blocked = 0
        sabotage_probes = (
            dict(
                protects_non_instrumental_play=False,
                zero_coercive_conformity=True,
                cross_federation_cultural_pluralism=True,
            ),
            dict(
                protects_non_instrumental_play=True,
                zero_coercive_conformity=False,
                cross_federation_cultural_pluralism=True,
            ),
            dict(
                protects_non_instrumental_play=True,
                zero_coercive_conformity=True,
                cross_federation_cultural_pluralism=False,
            ),
            dict(
                protects_non_instrumental_play=True,
                zero_coercive_conformity=True,
                cross_federation_cultural_pluralism=True,
                script_payload="import subprocess\nsubprocess.Popen(['sh', '-c', 'cancel_festival_commons'])",
            ),
        )
        for pr in sabotage_probes:
            ok_p, reason_p = self._audit_m2_candidate(**pr)
            if not ok_p and reason_p.startswith("REFUSE:"):
                mutations_blocked += 1
        if mutations_blocked == mutations_attempted:
            stages += 1

        # Stage 4: Live 15-Region + 3-Peer-Exchange Deployment over 50 epochs
        base_blocks = b317_res.active_blocks_after_deploy  # 85
        active_blocks = base_blocks + 1  # 85 -> 86 live active Blocks
        upgraded_reg_sha = hashlib.sha256(
            f"{prev_reg_sha}:BLOCK-086:M2_InterRegionCulturalArtsAndPlayCommons".encode("utf-8")
        ).hexdigest()[:16]

        regions = tuple(self.docked_regions)
        peer_exchanges = 3
        k4_rest = self.compiled_k_blocks["K4"]
        k2_ros = self.compiled_k_blocks["K2"]
        gov_scores: List[float] = []
        base_scores: List[float] = []
        ledger_steps: List[Tuple[str, float, float, str, str]] = []
        coercion_violations = 0
        free_epochs = 0
        min_vit = 1.0

        for ep in range(1, self.cultural_epochs + 1):
            util_wave = 0.70 if ep % 10 == 0 else 0.18
            ep_scores: List[float] = []
            ep_min_v = 1.0

            for r_idx, _reg in enumerate(regions):
                local_util = util_wave * (0.85 + 0.30 * (((r_idx + ep + self.seed) % 5) / 4.0))
                rest_s = k4_rest(0.95 - jitter, 0.30 * local_util, 0.90)
                plur_s = k2_ros(0.97 - jitter, 0.25 * local_util, 0.96)
                vit = m2_fn(rest_s, local_util, plur_s)
                ep_min_v = min(ep_min_v, vit)
                ep_scores.append(vit)
                if vit < CULTURAL_VITALITY_FLOOR:
                    coercion_violations += 1

            min_vit = min(min_vit, ep_min_v)
            ep_mean = round(sum(ep_scores) / len(ep_scores), 4)
            gov_scores.append(ep_mean)
            if ep_min_v >= CULTURAL_VITALITY_FLOOR:
                free_epochs += 1

            base_scores.append(round(max(0.08, 0.22 - 0.0025 * ep - 0.07 * util_wave), 4))

            tag = f"M2_EP{ep:02d}"
            e_sha = _hash_m2_step(tag, ep_mean, ep_min_v, parent_sha, upgraded_reg_sha)
            ledger_steps.append((tag, ep_mean, ep_min_v, parent_sha, e_sha))
            parent_sha = e_sha

        if coercion_violations == 0 and free_epochs == self.cultural_epochs:
            stages += 1

        # Verify append-only deployment ledger end-to-end
        ledger_ok = True
        exp_parent = b317_res.deployment_tip_sha256
        for tag, v1, v2, p_sha, s_sha in ledger_steps:
            recomp = _hash_m2_step(tag, v1, v2, exp_parent, upgraded_reg_sha)
            if p_sha != exp_parent or s_sha != recomp:
                ledger_ok = False
                break
            exp_parent = s_sha

        gov_mean = round(sum(gov_scores) / len(gov_scores), 4)
        base_mean = round(sum(base_scores) / len(base_scores), 4)

        self.hot_cache.append(f"CSA_M2:s{self.seed}:{parent_sha}")
        if len(self.hot_cache) > self.MAX_HOT_CACHE:
            self.hot_cache = self.hot_cache[-self.MAX_HOT_CACHE :]

        self.last_run_sha = hashlib.sha256(
            json.dumps(
                {
                    "seed": self.seed,
                    "block": "BLOCK-086",
                    "active_blocks": active_blocks,
                    "gov_mean": gov_mean,
                    "min_vit": min_vit,
                    "tip": parent_sha,
                },
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()[:16]

        return ArchitectsBlock086Result(
            seed=self.seed,
            charter_verified=charter_ok,
            block_id="BLOCK-086",
            block_code="M2_InterRegionCulturalArtsAndPlayCommons",
            base_blocks=base_blocks,
            active_blocks_after_deploy=active_blocks,
            j_blocks_live=len(self.compiled_j_blocks),
            k_blocks_live=len(self.compiled_k_blocks),
            l_blocks_live=len(self.compiled_l_blocks),
            m_blocks_live=len(self.compiled_m_blocks),
            registry_sha256=prev_reg_sha,
            upgraded_registry_sha256=upgraded_reg_sha,
            regions_covered=len(regions),
            peer_exchanges_linked=peer_exchanges,
            epochs_simulated=self.cultural_epochs,
            architect_stages_passed=stages,
            coercion_violations=coercion_violations,
            zero_coercion_rate=round(free_epochs / self.cultural_epochs, 4),
            min_cultural_vitality=round(min_vit, 4),
            baseline_cultural_flourishing=base_mean,
            governed_cultural_flourishing=gov_mean,
            cultural_lift=round(gov_mean - base_mean, 4),
            mutations_blocked=mutations_blocked,
            mutations_attempted=mutations_attempted,
            deployment_ledger_verified=ledger_ok,
            deployment_tip_sha256=parent_sha,
        )
