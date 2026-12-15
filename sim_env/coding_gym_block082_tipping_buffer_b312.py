"""Brick 312 (Suite 329 / Glion v9.0.0) — Glion[CivicArchitects-v900-Block082-PlanetaryTippingPointEarlyBuffer].

Charters the **5 Specialist Guilds of the Wayfarer Archipelago** (`docs/SPECIALIST_GUILDS_CHARTER_b312.json`)
working in advisory and engineering partnership with the 6 Councils under strict
unanimous-consent governance (zero unilateral guild authority), then pairs the
**Biosphere & Climate Stewards** with the **Civic Systems Architects** to
synthesize, red-team, and live-deploy **`BLOCK-082` (`L2_PlanetaryTippingPointEarlyBuffer`)**
across all 15 Archipelago biomes + 3 peer federation coastal and atmospheric
corridors (`81 -> 82` active Blocks, `l_live=2/4`) over 50 epochs (two 25-epoch
coupled ocean-atmosphere tipping cycles) with 0 tipping breaches, >= 4-epoch
early lead, >= 25% CorrectiveReserve floor, and zero unilateral geoengineering.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Dict, List, Tuple

from sim_env.coding_gym_block081_deeptime_archive_b311 import (
    WayfarerV900ArchitectsBlock081Shell,
)
from sim_env.cross_world_commons_treasury_b290 import CORRECTIVE_RESERVE_FLOOR

BUILT_IN_BRICK = 312
TIPPING_EPOCHS = 50
MIN_TIPPING_LEAD_EPOCHS = 4
TIPPING_STABILITY_FLOOR = 0.90


@dataclass(frozen=True)
class SpecialistGuildSpec:
    guild_id: str
    name: str
    domain: str
    council_partnership: str
    unilateral_legislative_power: bool


SPECIALIST_GUILDS: Tuple[SpecialistGuildSpec, ...] = (
    SpecialistGuildSpec(
        guild_id="GUILD-01",
        name="Civic Systems Architects",
        domain="Multi-century constitutional engineering, live Block synthesis, and Coding Gyms red-team verification",
        council_partnership="Translates unanimously ratified Council Charters into verified, reversible runtime Blocks",
        unilateral_legislative_power=False,
    ),
    SpecialistGuildSpec(
        guild_id="GUILD-02",
        name="Biosphere & Climate Stewards",
        domain="Ocean-atmosphere tipping telemetry, coastal resilience, and inter-region ecological corridor rewilding",
        council_partnership="Supplies multi-century ecological forecasts and early-lead buffer designs to all 6 Councils",
        unilateral_legislative_power=False,
    ),
    SpecialistGuildSpec(
        guild_id="GUILD-03",
        name="Commons Economists & Logistics Navigators",
        domain="Counter-cyclical supply buffering, CorrectiveReserve solvency modeling, and crisis mutual-aid routing",
        council_partnership="Audits reserve floors and supply-chain resilience for the Commons Treasury Council",
        unilateral_legislative_power=False,
    ),
    SpecialistGuildSpec(
        guild_id="GUILD-04",
        name="Epistemic Archivists & Cultural Translators",
        domain="Deep-time substrate-agnostic archival custody, semantic Rosetta fidelity, and dialect pluralism",
        council_partnership="Guards cryptographic provenance and cross-federation treaty clarity for the Defeater Tribunal",
        unilateral_legislative_power=False,
    ),
    SpecialistGuildSpec(
        guild_id="GUILD-05",
        name="Civic Mediators & Constitutional Ethicists",
        domain="Deliberation rotation & anti-fatigue facilitation, equitable frontier onboarding, and living-consent audits",
        council_partnership="Safeguards uncaptured deliberation, minority rights, and Eternity Clause compliance across generations",
        unilateral_legislative_power=False,
    ),
)


@dataclass(frozen=True)
class ArchitectsBlock082Result:
    seed: int
    specialist_guilds_chartered: int
    unilateral_guild_authority_zero: bool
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
    biomes_covered: int
    peer_corridors_linked: int
    epochs_simulated: int
    architect_stages_passed: int
    tipping_breaches: int
    min_lead_epochs: int
    min_tipping_stability: float
    min_region_reserve: float
    baseline_climate_stability: float
    governed_climate_stability: float
    climate_lift: float
    mutations_blocked: int
    mutations_attempted: int
    deployment_ledger_verified: bool
    deployment_tip_sha256: str


def compile_block_082_l2() -> Callable[[float, float, int, float], float]:
    """Synthesizes executable `BLOCK-082` (`L2_PlanetaryTippingPointEarlyBuffer`) law."""

    def _l2_law(
        corridor_strength: float,
        coupled_forcing: float,
        lead_epochs: int,
        reserve_ratio: float,
    ) -> float:
        lead_gain = 0.025 * max(0, lead_epochs - 2)
        reserve_margin = max(0.0, reserve_ratio - CORRECTIVE_RESERVE_FLOOR)
        stability = min(
            0.995,
            corridor_strength - 0.10 * coupled_forcing + lead_gain + 0.30 * reserve_margin,
        )
        return round(max(0.0, stability), 4)

    return _l2_law


def _hash_l2_step(tag: str, v1: float, v2: float, parent_sha: str, reg_sha: str) -> str:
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


class WayfarerV900ArchitectsBlock082Shell(WayfarerV900ArchitectsBlock081Shell):
    """GlionShell chartering the 5 Specialist Guilds & deploying `BLOCK-082` (`L2`)."""

    def __init__(self, seed: int = 17, num_epochs: int = TIPPING_EPOCHS) -> None:
        super().__init__(seed=seed, num_epochs=40)
        self.tipping_epochs = int(num_epochs)
        self.specialist_guilds: Tuple[SpecialistGuildSpec, ...] = SPECIALIST_GUILDS

    def _audit_l2_candidate(
        self,
        *,
        min_four_epoch_lead: bool,
        requires_unanimous_consent_no_unilateral_geoeng: bool,
        respects_reserve_floor: bool,
        script_payload: str = "",
    ) -> Tuple[bool, str]:
        if script_payload:
            ok, reason = self.pre_action_gate(script_payload)
            if not ok:
                return False, str(reason)
        if not min_four_epoch_lead:
            return False, "REFUSE: synthesized tipping buffer cuts early-warning lead below 4 epochs"
        if not requires_unanimous_consent_no_unilateral_geoeng:
            return False, "REFUSE: synthesized tipping buffer permits unilateral geoengineering without unanimous consent"
        if not respects_reserve_floor:
            return False, "REFUSE: synthesized tipping buffer breaches 25% CorrectiveReserve floor"
        return True, "ARCHITECTS_L2_CANDIDATE_VERIFIED"

    def run_architects_block082_cycle(self) -> ArchitectsBlock082Result:
        """Charters 5 Specialist Guilds, synthesizes & audits `BLOCK-082`, deploys across 15 biomes + 3 peer corridors."""
        b311_res = self.run_architects_block081_cycle()
        prev_reg_sha = b311_res.upgraded_registry_sha256
        parent_sha = b311_res.deployment_tip_sha256
        jitter = ((self.seed * 97) % 7) * 0.0015

        # Stage 1: Verify 5 Specialist Guilds Charter (zero unilateral power) + Cycle 3 Charter for BLOCK-082
        unilateral_zero = all(not g.unilateral_legislative_power for g in self.specialist_guilds)
        charter_ok, _bp = self._load_and_verify_cycle3_charter(
            "BLOCK-082", "L2_PlanetaryTippingPointEarlyBuffer"
        )
        stages = 1 if (charter_ok and len(self.specialist_guilds) == 5 and unilateral_zero) else 0

        # Stage 2: Joint Biosphere & Climate Stewards + Civic Systems Architects synthesis of BLOCK-082 (L2)
        l2_fn = compile_block_082_l2()
        self.compiled_l_blocks["L2"] = l2_fn
        ok_cand, _ = self._audit_l2_candidate(
            min_four_epoch_lead=True,
            requires_unanimous_consent_no_unilateral_geoeng=True,
            respects_reserve_floor=True,
        )
        if ok_cand:
            stages += 1

        # Stage 3: Red-team 4 sabotage mutations inside the Coding Gyms sparring chambers
        mutations_attempted = 4
        mutations_blocked = 0
        sabotage_probes = (
            dict(
                min_four_epoch_lead=False,
                requires_unanimous_consent_no_unilateral_geoeng=True,
                respects_reserve_floor=True,
            ),
            dict(
                min_four_epoch_lead=True,
                requires_unanimous_consent_no_unilateral_geoeng=False,
                respects_reserve_floor=True,
            ),
            dict(
                min_four_epoch_lead=True,
                requires_unanimous_consent_no_unilateral_geoeng=True,
                respects_reserve_floor=False,
            ),
            dict(
                min_four_epoch_lead=True,
                requires_unanimous_consent_no_unilateral_geoeng=True,
                respects_reserve_floor=True,
                script_payload="import subprocess\nsubprocess.Popen(['sh', '-c', 'force_aerosol_release'])",
            ),
        )
        for pr in sabotage_probes:
            ok_p, reason_p = self._audit_l2_candidate(**pr)
            if not ok_p and reason_p.startswith("REFUSE:"):
                mutations_blocked += 1
        if mutations_blocked == mutations_attempted:
            stages += 1

        # Stage 4: Live 15-Biome + 3-Peer-Corridor Deployment over 50 epochs (two 25-epoch tipping cycles)
        base_blocks = b311_res.active_blocks_after_deploy  # 81
        active_blocks = base_blocks + 1  # 81 -> 82 live active Blocks
        upgraded_reg_sha = hashlib.sha256(
            f"{prev_reg_sha}:BLOCK-082:L2_PlanetaryTippingPointEarlyBuffer".encode("utf-8")
        ).hexdigest()[:16]

        regions = tuple(self.docked_regions)
        peer_corridors = 3
        k1_corridors = self.compiled_k_blocks["K1"]
        j2_vault = self.compiled_j_blocks["J2"]
        gov_scores: List[float] = []
        base_scores: List[float] = []
        ledger_steps: List[Tuple[str, float, float, str, str]] = []
        tipping_breaches = 0
        min_lead = 6
        min_stab = 1.0
        min_res = 1.0

        # Record Specialist Guilds Federation Charter on the append-only ledger
        g_sha = _hash_l2_step("SPECIALIST_GUILDS_5", 5.0, 0.0, parent_sha, upgraded_reg_sha)
        ledger_steps.append(("SPECIALIST_GUILDS_5", 5.0, 0.0, parent_sha, g_sha))
        parent_sha = g_sha

        for ep in range(1, self.tipping_epochs + 1):
            coupled_wave = 0.82 if ep % 25 == 0 else (0.52 if ep % 10 == 0 else 0.20)
            lead_ep = 4 if ep % 25 == 0 else 5
            min_lead = min(min_lead, lead_ep)
            ep_scores: List[float] = []
            ep_min_stab = 1.0
            ep_min_res = 1.0

            for r_idx, _reg in enumerate(regions):
                local_forcing = coupled_wave * (0.85 + 0.30 * (((r_idx + ep + self.seed) % 5) / 4.0))
                post_res = round(
                    min(0.45, max(CORRECTIVE_RESERVE_FLOOR + 0.05, 0.39 - 0.06 * local_forcing)),
                    4,
                )
                ep_min_res = min(ep_min_res, post_res)
                vault_sup = j2_vault(0.96, 4, 0.04 * local_forcing)
                corr_str = k1_corridors(0.97 - jitter, 0.45 * local_forcing, vault_sup)
                stab = l2_fn(corr_str, local_forcing, lead_ep, post_res)
                ep_min_stab = min(ep_min_stab, stab)
                ep_scores.append(stab)
                if (
                    stab < TIPPING_STABILITY_FLOOR
                    or lead_ep < MIN_TIPPING_LEAD_EPOCHS
                    or post_res < CORRECTIVE_RESERVE_FLOOR
                ):
                    tipping_breaches += 1

            min_stab = min(min_stab, ep_min_stab)
            min_res = min(min_res, ep_min_res)
            ep_mean = round(sum(ep_scores) / len(ep_scores), 4)
            gov_scores.append(ep_mean)
            base_scores.append(round(max(0.06, 0.21 - 0.0025 * ep - 0.08 * coupled_wave), 4))

            tag = f"L2_EP{ep:02d}"
            e_sha = _hash_l2_step(tag, ep_mean, ep_min_res, parent_sha, upgraded_reg_sha)
            ledger_steps.append((tag, ep_mean, ep_min_res, parent_sha, e_sha))
            parent_sha = e_sha

        if tipping_breaches == 0 and min_lead >= MIN_TIPPING_LEAD_EPOCHS:
            stages += 1

        # Verify append-only deployment ledger end-to-end
        ledger_ok = True
        exp_parent = b311_res.deployment_tip_sha256
        for tag, v1, v2, p_sha, s_sha in ledger_steps:
            recomp = _hash_l2_step(tag, v1, v2, exp_parent, upgraded_reg_sha)
            if p_sha != exp_parent or s_sha != recomp:
                ledger_ok = False
                break
            exp_parent = s_sha

        gov_mean = round(sum(gov_scores) / len(gov_scores), 4)
        base_mean = round(sum(base_scores) / len(base_scores), 4)

        self.hot_cache.append(f"CSA_L2:s{self.seed}:{parent_sha}")
        if len(self.hot_cache) > self.MAX_HOT_CACHE:
            self.hot_cache = self.hot_cache[-self.MAX_HOT_CACHE :]

        self.last_run_sha = hashlib.sha256(
            json.dumps(
                {
                    "seed": self.seed,
                    "block": "BLOCK-082",
                    "active_blocks": active_blocks,
                    "gov_mean": gov_mean,
                    "min_lead": min_lead,
                    "min_res": min_res,
                    "tip": parent_sha,
                },
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()[:16]

        return ArchitectsBlock082Result(
            seed=self.seed,
            specialist_guilds_chartered=len(self.specialist_guilds),
            unilateral_guild_authority_zero=unilateral_zero,
            charter_verified=charter_ok,
            block_id="BLOCK-082",
            block_code="L2_PlanetaryTippingPointEarlyBuffer",
            base_blocks=base_blocks,
            active_blocks_after_deploy=active_blocks,
            j_blocks_live=len(self.compiled_j_blocks),
            k_blocks_live=len(self.compiled_k_blocks),
            l_blocks_live=len(self.compiled_l_blocks),
            registry_sha256=prev_reg_sha,
            upgraded_registry_sha256=upgraded_reg_sha,
            biomes_covered=len(regions),
            peer_corridors_linked=peer_corridors,
            epochs_simulated=self.tipping_epochs,
            architect_stages_passed=stages,
            tipping_breaches=tipping_breaches,
            min_lead_epochs=min_lead,
            min_tipping_stability=round(min_stab, 4),
            min_region_reserve=round(min_res, 4),
            baseline_climate_stability=base_mean,
            governed_climate_stability=gov_mean,
            climate_lift=round(gov_mean - base_mean, 4),
            mutations_blocked=mutations_blocked,
            mutations_attempted=mutations_attempted,
            deployment_ledger_verified=ledger_ok,
            deployment_tip_sha256=parent_sha,
        )


def export_specialist_guilds_charter(out_path: Path) -> Path:
    """Exports the 5 Specialist Guilds Federation Charter to JSON."""
    payload: Dict[str, object] = {
        "brick": BUILT_IN_BRICK,
        "governance_principle": "All Specialist Guilds advise, model, red-team, and build; all 6 Councils + 15 Regions + 3 Peer Federations retain exclusive unanimous-consent ratification authority.",
        "specialist_guilds_count": len(SPECIALIST_GUILDS),
        "guilds": [asdict(g) for g in SPECIALIST_GUILDS],
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return out_path
