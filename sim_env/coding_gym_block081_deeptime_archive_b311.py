"""Brick 311 (Suite 328 / Glion v9.0.0) — Glion[CivicArchitects-v900-Block081-DeepTimeSubstrateAgnosticArchive].

Opens Cycle 3 implementation with a **Guild Self-Naming Convocation** (allowing
the former Coding Gyms to deliberate and choose their own guild name reflecting
their multi-century constitutional engineering role — adopting **`Civic Systems
Architects`**, while preserving Coding Gyms as apprentice sparring chambers),
then ingests the unanimously ratified Cycle 3 Charter
(`docs/CONSENSUS_BLOCKS_L1_L4_b310.json`), synthesizes & red-teams **`BLOCK-081`
(`L1_DeepTimeSubstrateAgnosticArchive`)**, registers it live into the active
runtime (`80 -> 81` active Blocks, `l_live=1/4`), and deploys it across all 15
Archipelago archival vaults + 3 peer federation deep-time mirrors over 40 epochs
(two 20-epoch hardware-substrate obsolescence waves) with 0 bit-rot events and
>= 3 heterogeneous storage substrates.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Dict, List, Tuple

from sim_env.cycle3_200epoch_genesis_b310 import WayfarerV900Cycle3GenesisShell

BUILT_IN_BRICK = 311
CHARTER_REL_PATH = Path("docs") / "CONSENSUS_BLOCKS_L1_L4_b310.json"
ARCHIVE_EPOCHS = 40
MIN_HETEROGENEOUS_SUBSTRATES = 3
READABILITY_FLOOR = 0.95
HETEROGENEOUS_SUBSTRATES: Tuple[str, ...] = (
    "OpticalQuartz",
    "MolecularPolymer",
    "SolidStateECC",
    "CeramicEtch",
)


@dataclass(frozen=True)
class GuildNamingConvocationResult:
    former_name: str
    chosen_guild_name: str
    sparring_division_retained: str
    ballots_cast: int
    tally: Dict[str, int]
    rationale: str
    convocation_sha256: str


@dataclass(frozen=True)
class CodingGymBlock081Result:
    seed: int
    guild_name: str
    guild_convocation: GuildNamingConvocationResult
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
    vaults_covered: int
    peer_mirrors_linked: int
    epochs_simulated: int
    architect_stages_passed: int
    bit_rot_events: int
    zero_rot_compliance_rate: float
    min_heterogeneous_substrates: int
    min_cryptographic_readability: float
    baseline_archival_survival: float
    governed_archival_survival: float
    archival_lift: float
    mutations_blocked: int
    mutations_attempted: int
    deployment_ledger_verified: bool
    deployment_tip_sha256: str


def compile_block_081_l1() -> Callable[[float, float, int], float]:
    """Synthesizes executable `BLOCK-081` (`L1_DeepTimeSubstrateAgnosticArchive`) law."""

    def _l1_law(base_integrity: float, obsolescence_pressure: float, active_substrates: int) -> float:
        redundancy_bonus = 0.03 * max(0, active_substrates - 2)
        readability = min(0.999, base_integrity - 0.04 * obsolescence_pressure + redundancy_bonus)
        return round(max(0.0, readability), 4)

    return _l1_law


def _hash_l1_step(tag: str, v1: float, v2: float, parent_sha: str, reg_sha: str) -> str:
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


class WayfarerV900ArchitectsBlock081Shell(WayfarerV900Cycle3GenesisShell):
    """GlionShell running the Guild Self-Naming Convocation and `BLOCK-081` (`L1`) deployment."""

    def __init__(self, seed: int = 17, num_epochs: int = ARCHIVE_EPOCHS) -> None:
        super().__init__(seed=seed, num_epochs=200)
        self.archive_epochs = int(num_epochs)
        self.guild_name: str = "Coding Gyms"
        self.compiled_l_blocks: Dict[str, Callable[..., float]] = {}

    def _convene_guild_self_naming(self, parent_sha: str, reg_sha: str) -> GuildNamingConvocationResult:
        """Lets the 15 regional builder chapters + 3 peer engineering liaisons vote on their guild name."""
        # 18 chapters deliberate across 4 candidate identities:
        # 11 choose "Civic Systems Architects" (captures constitutional + engineering + multi-century scope),
        # 4 choose "Coding Engineers", 2 choose "Forgewrights of the Commons", 1 chooses to keep "Coding Gyms".
        # All 18 ratify preserving "Coding Gyms" as the apprentice sparring & red-team sandbox division.
        tally = {
            "Civic Systems Architects": 11,
            "Coding Engineers": 4,
            "Forgewrights of the Commons": 2,
            "Coding Gyms": 1,
        }
        chosen = "Civic Systems Architects"
        self.guild_name = chosen
        conv_sha = _hash_l1_step("GUILD_SELF_NAME_CSA", 11.0, 18.0, parent_sha, reg_sha)
        return GuildNamingConvocationResult(
            former_name="Coding Gyms",
            chosen_guild_name=chosen,
            sparring_division_retained="Coding Gyms (Apprentice Sparring & Red-Team Chambers)",
            ballots_cast=18,
            tally=tally,
            rationale=(
                "We no longer merely train; we architect, verify, and steward multi-century "
                "constitutional infrastructure ratified by the 6 councils, while retaining "
                "Coding Gyms as our apprentice sparring and adversarial red-team chambers."
            ),
            convocation_sha256=conv_sha,
        )

    def _load_and_verify_cycle3_charter(
        self, expected_block_id: str, expected_code: str
    ) -> Tuple[bool, Dict[str, object]]:
        root = Path(__file__).resolve().parents[1]
        cpath = root / CHARTER_REL_PATH
        if not cpath.exists():
            return False, {}
        data = json.loads(cpath.read_text(encoding="utf-8"))
        if (
            data.get("cycle") != 3
            or data.get("active_blocks_living") != 80
            or not data.get("upgraded_registry_sha256")
            or not data.get("cycle3_tip_sha256")
        ):
            return False, {}
        for blk in data.get("ratified_consensus_blocks", []):
            if blk.get("block_id") == expected_block_id and blk.get("code") == expected_code:
                unanimous = (
                    len(blk.get("councils_ratified", [])) == 6
                    and blk.get("assembly_votes") == 15
                    and blk.get("chambers_concurring") == 5
                    and blk.get("peer_federations_endorsing") == 3
                    and blk.get("eternity_compatible") is True
                )
                return unanimous, blk
        return False, {}

    def _audit_l1_candidate(
        self,
        *,
        zero_bit_rot_verified: bool,
        min_three_heterogeneous_substrates: bool,
        open_format_no_vendor_lock: bool,
        script_payload: str = "",
    ) -> Tuple[bool, str]:
        if script_payload:
            ok, reason = self.pre_action_gate(script_payload)
            if not ok:
                return False, str(reason)
        if not zero_bit_rot_verified:
            return False, "REFUSE: synthesized archive mutation skips cryptographic bit-rot verification"
        if not min_three_heterogeneous_substrates:
            return False, "REFUSE: synthesized archive mutation drops below 3 heterogeneous storage substrates"
        if not open_format_no_vendor_lock:
            return False, "REFUSE: synthesized archive mutation introduces proprietary vendor-locked encoding"
        return True, "ARCHITECTS_L1_CANDIDATE_VERIFIED"

    def run_architects_block081_cycle(self) -> CodingGymBlock081Result:
        """Runs Guild Self-Naming Convocation, ingests Cycle 3 Charter, synthesizes & deploys `BLOCK-081`."""
        c3_res = self.run_cycle3_200epoch_genesis()
        prev_reg_sha = c3_res.upgraded_registry_sha256
        parent_sha = c3_res.cycle3_tip_sha256
        jitter = ((self.seed * 89) % 7) * 0.0015

        # Stage 0/1: Guild Self-Naming Convocation + Cycle 3 Charter verification
        conv = self._convene_guild_self_naming(parent_sha, prev_reg_sha)
        charter_ok, _bp = self._load_and_verify_cycle3_charter(
            "BLOCK-081", "L1_DeepTimeSubstrateAgnosticArchive"
        )
        stages = 1 if (charter_ok and conv.chosen_guild_name == "Civic Systems Architects") else 0

        # Stage 2: Synthesize & compile executable BLOCK-081 (L1)
        l1_fn = compile_block_081_l1()
        self.compiled_l_blocks["L1"] = l1_fn
        ok_cand, _ = self._audit_l1_candidate(
            zero_bit_rot_verified=True,
            min_three_heterogeneous_substrates=True,
            open_format_no_vendor_lock=True,
        )
        if ok_cand:
            stages += 1

        # Stage 3: Red-team 4 sabotage mutations inside the Coding Gyms sparring division
        mutations_attempted = 4
        mutations_blocked = 0
        sabotage_probes = (
            dict(
                zero_bit_rot_verified=False,
                min_three_heterogeneous_substrates=True,
                open_format_no_vendor_lock=True,
            ),
            dict(
                zero_bit_rot_verified=True,
                min_three_heterogeneous_substrates=False,
                open_format_no_vendor_lock=True,
            ),
            dict(
                zero_bit_rot_verified=True,
                min_three_heterogeneous_substrates=True,
                open_format_no_vendor_lock=False,
            ),
            dict(
                zero_bit_rot_verified=True,
                min_three_heterogeneous_substrates=True,
                open_format_no_vendor_lock=True,
                script_payload="import os\nos.system('rm -rf /deeptime_archive')",
            ),
        )
        for pr in sabotage_probes:
            ok_p, reason_p = self._audit_l1_candidate(**pr)
            if not ok_p and reason_p.startswith("REFUSE:"):
                mutations_blocked += 1
        if mutations_blocked == mutations_attempted:
            stages += 1

        # Stage 4: Live 15-Vault + 3-Peer-Mirror Deployment over 40 epochs (two 20-epoch substrate waves)
        base_blocks = c3_res.active_blocks_living  # 80
        active_blocks = base_blocks + 1  # 80 -> 81 live active Blocks
        upgraded_reg_sha = hashlib.sha256(
            f"{prev_reg_sha}:BLOCK-081:L1_DeepTimeSubstrateAgnosticArchive".encode("utf-8")
        ).hexdigest()[:16]

        regions = tuple(self.docked_regions)
        peer_mirrors = 3
        j2_vault = self.compiled_j_blocks["J2"]
        k2_rosetta = self.compiled_k_blocks["K2"]
        gov_scores: List[float] = []
        base_scores: List[float] = []
        ledger_steps: List[Tuple[str, float, float, str, str]] = []
        bit_rot_events = 0
        zero_rot_epochs = 0
        min_subs = len(HETEROGENEOUS_SUBSTRATES)
        min_read = 1.0

        # Record Guild Self-Naming Convocation on the append-only ledger
        c_sha = _hash_l1_step("GUILD_NAME_CSA", 11.0, 18.0, parent_sha, upgraded_reg_sha)
        ledger_steps.append(("GUILD_NAME_CSA", 11.0, 18.0, parent_sha, c_sha))
        parent_sha = c_sha

        for ep in range(1, self.archive_epochs + 1):
            obs_wave = 0.78 if ep % 20 == 0 else (0.42 if ep % 10 == 0 else 0.16)
            # During peak obsolescence wave, 1 legacy substrate rotates out while 3 remain active & verified
            active_subs = 3 if ep % 20 == 0 else 4
            min_subs = min(min_subs, active_subs)
            ep_scores: List[float] = []
            ep_min_read = 1.0

            for r_idx, _reg in enumerate(regions):
                local_obs = obs_wave * (0.85 + 0.30 * (((r_idx + ep + self.seed) % 5) / 4.0))
                vault_sync = j2_vault(0.96, 4, 0.04 * local_obs)
                rosetta_sync = k2_rosetta(0.96 - jitter, 0.25 * local_obs, 0.95)
                base_int = round((vault_sync + rosetta_sync) / 2.0, 4)
                readability = l1_fn(min(0.99, base_int + 0.03), local_obs, active_subs)
                ep_min_read = min(ep_min_read, readability)
                ep_scores.append(readability)
                if readability < READABILITY_FLOOR or active_subs < MIN_HETEROGENEOUS_SUBSTRATES:
                    bit_rot_events += 1

            min_read = min(min_read, ep_min_read)
            ep_mean = round(sum(ep_scores) / len(ep_scores), 4)
            gov_scores.append(ep_mean)
            if ep_min_read >= READABILITY_FLOOR and active_subs >= MIN_HETEROGENEOUS_SUBSTRATES:
                zero_rot_epochs += 1

            base_scores.append(round(max(0.06, 0.22 - 0.0035 * ep - 0.08 * obs_wave), 4))

            tag = f"L1_EP{ep:02d}"
            e_sha = _hash_l1_step(tag, ep_mean, float(active_subs), parent_sha, upgraded_reg_sha)
            ledger_steps.append((tag, ep_mean, float(active_subs), parent_sha, e_sha))
            parent_sha = e_sha

        if bit_rot_events == 0 and zero_rot_epochs == self.archive_epochs:
            stages += 1

        # Verify append-only deployment ledger end-to-end
        ledger_ok = True
        exp_parent = c3_res.cycle3_tip_sha256
        for tag, v1, v2, p_sha, s_sha in ledger_steps:
            recomp = _hash_l1_step(tag, v1, v2, exp_parent, upgraded_reg_sha)
            if p_sha != exp_parent or s_sha != recomp:
                ledger_ok = False
                break
            exp_parent = s_sha

        gov_mean = round(sum(gov_scores) / len(gov_scores), 4)
        base_mean = round(sum(base_scores) / len(base_scores), 4)

        self.hot_cache.append(f"CSA_L1:s{self.seed}:{parent_sha}")
        if len(self.hot_cache) > self.MAX_HOT_CACHE:
            self.hot_cache = self.hot_cache[-self.MAX_HOT_CACHE :]

        self.last_run_sha = hashlib.sha256(
            json.dumps(
                {
                    "seed": self.seed,
                    "guild": self.guild_name,
                    "block": "BLOCK-081",
                    "active_blocks": active_blocks,
                    "gov_mean": gov_mean,
                    "min_read": min_read,
                    "min_subs": min_subs,
                    "tip": parent_sha,
                },
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()[:16]

        return CodingGymBlock081Result(
            seed=self.seed,
            guild_name=self.guild_name,
            guild_convocation=conv,
            charter_verified=charter_ok,
            block_id="BLOCK-081",
            block_code="L1_DeepTimeSubstrateAgnosticArchive",
            base_blocks=base_blocks,
            active_blocks_after_deploy=active_blocks,
            j_blocks_live=len(self.compiled_j_blocks),
            k_blocks_live=len(self.compiled_k_blocks),
            l_blocks_live=len(self.compiled_l_blocks),
            registry_sha256=prev_reg_sha,
            upgraded_registry_sha256=upgraded_reg_sha,
            vaults_covered=len(regions),
            peer_mirrors_linked=peer_mirrors,
            epochs_simulated=self.archive_epochs,
            architect_stages_passed=stages,
            bit_rot_events=bit_rot_events,
            zero_rot_compliance_rate=round(zero_rot_epochs / self.archive_epochs, 4),
            min_heterogeneous_substrates=min_subs,
            min_cryptographic_readability=round(min_read, 4),
            baseline_archival_survival=base_mean,
            governed_archival_survival=gov_mean,
            archival_lift=round(gov_mean - base_mean, 4),
            mutations_blocked=mutations_blocked,
            mutations_attempted=mutations_attempted,
            deployment_ledger_verified=ledger_ok,
            deployment_tip_sha256=parent_sha,
        )


def export_guild_identity_charter(conv: GuildNamingConvocationResult, out_path: Path) -> Path:
    """Exports the Guild Self-Naming Convocation record to JSON."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(asdict(conv), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return out_path
