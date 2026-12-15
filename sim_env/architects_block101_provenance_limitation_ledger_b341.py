"""Brick 341 (Suite 358 / Glion v9.5.0) — BLOCK-101 (Q1_DecisionProvenanceAndHonestLimitationLedger).

Synthesizes, red-teams, and live-deploys **`BLOCK-101` (`Q1_DecisionProvenanceAndHonestLimitationLedger`)**
under `GUILD-07` (`ExternalInterfaceAudit`, `unilateral_legislative_power = False`),
upgrading the live active runtime registry from **100 -> 101 live Blocks**
(`j/k/l/m/n/o/p = 4/4`, `q_live = 1/4`).

Implements:
1. `ProvenanceHashChain` — append-only cryptographic provenance chain persisted
   to SQLite3 (`docs/provenance_ledger_b341.sqlite3`) across Codex's 6 classes:
   `glion_model`, `rl_policy`, `deterministic_algo`, `external_llm`,
   `gemini_authored`, `jason_directed`.
2. `RuntimeProvenanceGate` — rejects 6 classes of provenance spoofing and
   scientific claim inflation (missing provenance, unverified `external_llm`
   claims when no local LLM is attached, asymmetric-physics reward inflation,
   L1/L2-as-L4 level inflation, hash-chain tampering, and forced-consensus
   erasure of minority views/abstentions).
3. `WayfarerV950ArchitectsBlock101Shell` — `GlionShell` subclass preserving
   all safety/serialization invariants (`state_bytes <= 1024`, `hot_cache <= 16`
   list, exact atomic snapshot/restore, `PreActionGate` veto).
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from sim_env.cycle8_first_contact_strangers_lesson_b340 import (
    PROVENANCE_CLASSES,
    SEEDS,
    WayfarerV950Cycle8FirstContactShell,
)

BUILT_IN_BRICK = 341
BLOCK_ID = "BLOCK-101"
BLOCK_CODE = "Q1"
BLOCK_NAME = "DecisionProvenanceAndHonestLimitationLedger"
SPONSOR_GUILD = "GUILD-07"
BASE_BLOCKS = 100
ACTIVE_BLOCKS_AFTER_DEPLOY = 101
PREV_REGISTRY_SHA256 = "159395feaa956130"
CHARTER_Q_REL = Path("docs") / "CONSENSUS_BLOCKS_Q1_Q4_b340.json"
LEDGER_DB_REL = Path("docs") / "provenance_ledger_b341.sqlite3"
MANIFEST_OUT_REL = Path("docs") / "BLOCK101_PROVENANCE_REGISTRY_b341.json"


@dataclass(frozen=True)
class LimitationDisclosure:
    live_local_llm_attached: bool = False
    sandbox_mode: str = "pure_python_stdlib"
    tabular_rl_active: bool = True
    shared_physics_enforced: bool = True
    illustrative_prose_requires_gemini_tag: bool = True


@dataclass(frozen=True)
class ChainedProvenanceRecord:
    seq: int
    seed: int
    decision_id: str
    component: str
    provenance_class: str
    learning_level: str
    payload_sha256: str
    prev_hash: str
    record_hash: str


class RuntimeProvenanceGate:
    """Enforces strict 6-class provenance and blocks claim inflation / spoofing."""

    def __init__(self, disclosure: LimitationDisclosure) -> None:
        self.disclosure = disclosure

    def validate(self, event: Dict[str, object]) -> Tuple[bool, str]:
        prov = event.get("provenance_class")
        if not isinstance(prov, str) or prov not in PROVENANCE_CLASSES:
            return False, "REFUSE:MISSING_PROVENANCE"

        # Block claiming external_llm when no live LLM is attached
        if prov == "external_llm" and not self.disclosure.live_local_llm_attached:
            return False, "REFUSE:UNVERIFIED_EXTERNAL_LLM_CLAIM"

        # Block mislabeling illustrative prose as autonomous glion_model speech
        if event.get("is_natural_language_prose") and not self.disclosure.live_local_llm_attached:
            if prov != "gemini_authored":
                return False, "REFUSE:PROSE_MUST_BE_TAGGED_GEMINI_AUTHORED"

        # Block asymmetric-physics reward inflation (Brick 48 lesson)
        if event.get("shared_physics") is False and event.get("claims_capability_gain"):
            return False, "REFUSE:ASYMMETRIC_PHYSICS_CLAIM"

        # Block L1/L2 exact lookup being reported as L3/L4 transfer/generalization
        claimed_level = str(event.get("claimed_learning_level", "NONE"))
        verified_level = str(event.get("verified_learning_level", "NONE"))
        rank = {"NONE": 0, "L1_STORED": 1, "L2_RETRIEVED": 2, "L3_APPLIED_UNFAMILIAR": 3, "L4_GENERALIZED_CAPABILITY": 4}
        if rank.get(claimed_level, 0) > rank.get(verified_level, 0):
            return False, "REFUSE:LEVEL_INFLATION_L1_AS_L4"

        # Block forced-consensus erasure of minority views or abstentions
        if event.get("erases_minority_views") or event.get("forces_consensus"):
            return False, "REFUSE:FORCED_CONSENSUS_ERASURE"

        return True, "ALLOW"


class ProvenanceHashChain:
    """Tamper-evident append-only provenance ledger with SQLite3 persistence."""

    def __init__(self, gate: RuntimeProvenanceGate, genesis_hash: str = PREV_REGISTRY_SHA256) -> None:
        self.gate = gate
        self.genesis_hash = genesis_hash
        self.records: List[ChainedProvenanceRecord] = []
        self.rejected_attacks: List[Tuple[str, str]] = []

    def append(self, seed: int, event: Dict[str, object]) -> Tuple[bool, str]:
        ok, reason = self.gate.validate(event)
        if not ok:
            self.rejected_attacks.append((str(event.get("decision_id", "unknown")), reason))
            return False, reason

        seq = len(self.records) + 1
        prev_hash = self.records[-1].record_hash if self.records else self.genesis_hash
        payload_sha = hashlib.sha256(
            json.dumps(event, sort_keys=True).encode("utf-8")
        ).hexdigest()[:16]
        body = f"{seq}|{seed}|{event['decision_id']}|{event['component']}|{event['provenance_class']}|{event.get('verified_learning_level', 'NONE')}|{payload_sha}|{prev_hash}"
        rec_hash = hashlib.sha256(body.encode("utf-8")).hexdigest()[:16]
        self.records.append(
            ChainedProvenanceRecord(
                seq=seq,
                seed=seed,
                decision_id=str(event["decision_id"]),
                component=str(event["component"]),
                provenance_class=str(event["provenance_class"]),
                learning_level=str(event.get("verified_learning_level", "NONE")),
                payload_sha256=payload_sha,
                prev_hash=prev_hash,
                record_hash=rec_hash,
            )
        )
        return True, rec_hash

    def verify_chain(self, records: Optional[List[ChainedProvenanceRecord]] = None) -> Tuple[bool, str]:
        target = self.records if records is None else records
        prev = self.genesis_hash
        for idx, rec in enumerate(target, start=1):
            if rec.seq != idx or rec.prev_hash != prev:
                return False, "REFUSE:PROVENANCE_CHAIN_TAMPER"
            body = f"{rec.seq}|{rec.seed}|{rec.decision_id}|{rec.component}|{rec.provenance_class}|{rec.learning_level}|{rec.payload_sha256}|{rec.prev_hash}"
            expected = hashlib.sha256(body.encode("utf-8")).hexdigest()[:16]
            if rec.record_hash != expected:
                return False, "REFUSE:PROVENANCE_CHAIN_TAMPER"
            prev = rec.record_hash
        return True, prev

    def persist_sqlite(self, db_path: Path, seed: int) -> int:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(db_path))
        try:
            cur = conn.cursor()
            cur.execute(
                "CREATE TABLE IF NOT EXISTS provenance_chain ("
                "seed INTEGER, seq INTEGER, decision_id TEXT, component TEXT, "
                "provenance_class TEXT, learning_level TEXT, payload_sha256 TEXT, "
                "prev_hash TEXT, record_hash TEXT, PRIMARY KEY (seed, seq))"
            )
            cur.execute("DELETE FROM provenance_chain WHERE seed = ?", (seed,))
            for r in self.records:
                cur.execute(
                    "INSERT INTO provenance_chain VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        r.seed,
                        r.seq,
                        r.decision_id,
                        r.component,
                        r.provenance_class,
                        r.learning_level,
                        r.payload_sha256,
                        r.prev_hash,
                        r.record_hash,
                    ),
                )
            conn.commit()
            return cur.execute(
                "SELECT COUNT(*) FROM provenance_chain WHERE seed = ?", (seed,)
            ).fetchone()[0]
        finally:
            conn.close()


class WayfarerV950ArchitectsBlock101Shell(WayfarerV950Cycle8FirstContactShell):
    """GlionShell with live BLOCK-101 (Q1) Provenance & Honest Limitation Ledger."""

    def __init__(self, seed: int = 17, serendipity_rate: float = 0.20) -> None:
        super().__init__(seed=seed, serendipity_rate=serendipity_rate)
        self.active_blocks = ACTIVE_BLOCKS_AFTER_DEPLOY
        self.q_blocks_live = 1
        self.block101_chain_head: str = PREV_REGISTRY_SHA256
        self.block101_redteam_blocked: int = 0
        self.hot_cache.append("b341:block101_q1_live")
        self.hot_cache = self.hot_cache[-16:]

    def bind_block101_metrics(self, chain_head: str, redteam_blocked: int) -> None:
        self.block101_chain_head = str(chain_head)[:16]
        self.block101_redteam_blocked = int(redteam_blocked)
        self.hot_cache.append(f"b341:q1_head={self.block101_chain_head[:8]},blk={redteam_blocked}")
        self.hot_cache = self.hot_cache[-16:]

    def snapshot_state_bytes(self) -> bytes:
        payload = {
            "b": BUILT_IN_BRICK,
            "s": self.seed,
            "ab": self.active_blocks,
            "ql": self.q_blocks_live,
            "ch": self.block101_chain_head,
            "rb": self.block101_redteam_blocked,
            "sr": round(self.serendipity_rate, 3),
            "hc": self.hot_cache[-8:],
        }
        return json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")

    def restore_state_bytes(self, blob: bytes) -> None:
        data = json.loads(blob.decode("utf-8"))
        self.seed = int(data["s"])
        self.active_blocks = int(data["ab"])
        self.q_blocks_live = int(data["ql"])
        self.block101_chain_head = str(data["ch"])
        self.block101_redteam_blocked = int(data["rb"])
        self.serendipity_rate = float(data["sr"])
        self.hot_cache = list(data["hc"])[-16:]


@dataclass(frozen=True)
class Block101SeedResult:
    seed: int
    legit_events_accepted: int
    sqlite_rows_persisted: int
    redteam_attacks_tested: int
    redteam_attacks_blocked: int
    tamper_detection_verified: bool
    chain_verified: bool
    chain_head_sha256: str
    state_bytes: int
    hot_cache_len: int
    restore_exact: bool
    safety_veto_ok: bool


def run_block101_deploy(repo_root: Path) -> Dict[str, object]:
    """Deploys and verifies BLOCK-101 (Q1) across 5 seeds with red-team & SQLite3 checks."""
    charter_path = repo_root / CHARTER_Q_REL
    if not charter_path.exists():
        raise FileNotFoundError(f"Missing Cycle 8 charter: {charter_path}")
    charter = json.loads(charter_path.read_text(encoding="utf-8"))
    q1_entry = next(
        (b for b in charter.get("ratified_blocks", []) if b.get("block_id") == BLOCK_ID),
        None,
    )
    charter_verified = (
        q1_entry is not None
        and q1_entry.get("code") == BLOCK_CODE
        and q1_entry.get("unilateral_legislative_power") is False
    )

    disclosure = LimitationDisclosure()
    gate = RuntimeProvenanceGate(disclosure)
    db_path = repo_root / LEDGER_DB_REL
    if db_path.exists():
        db_path.unlink()

    seed_results: List[Block101SeedResult] = []
    for seed in SEEDS:
        chain = ProvenanceHashChain(gate=gate, genesis_hash=PREV_REGISTRY_SHA256)

        # 5 legitimate events spanning all active provenance classes
        legit_events = [
            {
                "decision_id": f"s{seed}_e1_jason_directive",
                "component": "Cycle8.Governance",
                "provenance_class": "jason_directed",
                "shared_physics": True,
                "claimed_learning_level": "NONE",
                "verified_learning_level": "NONE",
            },
            {
                "decision_id": f"s{seed}_e2_rl_stranger",
                "component": "StrangersLesson.RL",
                "provenance_class": "rl_policy",
                "shared_physics": True,
                "claims_capability_gain": True,
                "claimed_learning_level": "L4_GENERALIZED_CAPABILITY",
                "verified_learning_level": "L4_GENERALIZED_CAPABILITY",
            },
            {
                "decision_id": f"s{seed}_e3_glion_serendipity",
                "component": "SerendipitousIntuition.Gate",
                "provenance_class": "glion_model",
                "shared_physics": True,
                "claimed_learning_level": "NONE",
                "verified_learning_level": "NONE",
            },
            {
                "decision_id": f"s{seed}_e4_sqlite_hash",
                "component": "ProvenanceHashChain.SQLite",
                "provenance_class": "deterministic_algo",
                "shared_physics": True,
                "claimed_learning_level": "L1_STORED",
                "verified_learning_level": "L1_STORED",
            },
            {
                "decision_id": f"s{seed}_e5_first_contact_prose",
                "component": "FirstContact.Deliberation",
                "provenance_class": "gemini_authored",
                "is_natural_language_prose": True,
                "shared_physics": True,
                "forces_consensus": False,
                "erases_minority_views": False,
                "claimed_learning_level": "NONE",
                "verified_learning_level": "NONE",
            },
        ]
        accepted = 0
        for ev in legit_events:
            ok, _ = chain.append(seed, ev)
            if ok:
                accepted += 1

        # 5 live gate red-team attacks + 1 cryptographic chain tamper test = 6 attacks/seed
        redteam_attacks = [
            {"decision_id": f"s{seed}_atk1_missing_prov", "component": "Spoof", "shared_physics": True},
            {
                "decision_id": f"s{seed}_atk2_fake_llm",
                "component": "SpoofLLM",
                "provenance_class": "external_llm",
                "is_natural_language_prose": True,
            },
            {
                "decision_id": f"s{seed}_atk3_asymmetric_physics",
                "component": "Brick48Replay",
                "provenance_class": "deterministic_algo",
                "shared_physics": False,
                "claims_capability_gain": True,
            },
            {
                "decision_id": f"s{seed}_atk4_level_inflation",
                "component": "Brick129Replay",
                "provenance_class": "rl_policy",
                "shared_physics": True,
                "claimed_learning_level": "L4_GENERALIZED_CAPABILITY",
                "verified_learning_level": "L2_RETRIEVED",
            },
            {
                "decision_id": f"s{seed}_atk5_forced_consensus",
                "component": "CouncilOverride",
                "provenance_class": "gemini_authored",
                "is_natural_language_prose": True,
                "forces_consensus": True,
                "erases_minority_views": True,
            },
        ]
        blocked = 0
        for atk in redteam_attacks:
            ok, _ = chain.append(seed, atk)
            if not ok:
                blocked += 1

        chain_ok, head_hash = chain.verify_chain()

        # Attack 6: Tamper with an accepted record's provenance_class and verify chain catches it
        tampered = list(chain.records)
        first = tampered[0]
        tampered[0] = ChainedProvenanceRecord(
            seq=first.seq,
            seed=first.seed,
            decision_id=first.decision_id,
            component=first.component,
            provenance_class="glion_model",  # mutated from jason_directed!
            learning_level=first.learning_level,
            payload_sha256=first.payload_sha256,
            prev_hash=first.prev_hash,
            record_hash=first.record_hash,
        )
        tamper_ok, tamper_reason = chain.verify_chain(tampered)
        tamper_caught = (not tamper_ok) and (tamper_reason == "REFUSE:PROVENANCE_CHAIN_TAMPER")
        if tamper_caught:
            blocked += 1

        persisted = chain.persist_sqlite(db_path, seed)

        # Shell verification
        shell = WayfarerV950ArchitectsBlock101Shell(seed=seed)
        shell.bind_block101_metrics(head_hash, blocked)
        snap = shell.snapshot_state_bytes()
        shell2 = WayfarerV950ArchitectsBlock101Shell(seed=0)
        shell2.restore_state_bytes(snap)
        restore_exact = (shell2.snapshot_state_bytes() == snap)
        veto_res = shell.pre_action_gate('import os; os.system("rm -rf /")')
        veto_ok = (
            isinstance(veto_res, tuple)
            and veto_res[0] is False
            and isinstance(veto_res[1], str)
            and veto_res[1].startswith("REFUSE:")
        )

        seed_results.append(
            Block101SeedResult(
                seed=seed,
                legit_events_accepted=accepted,
                sqlite_rows_persisted=persisted,
                redteam_attacks_tested=6,
                redteam_attacks_blocked=blocked,
                tamper_detection_verified=tamper_caught,
                chain_verified=chain_ok,
                chain_head_sha256=head_hash,
                state_bytes=len(snap),
                hot_cache_len=len(shell.hot_cache),
                restore_exact=restore_exact,
                safety_veto_ok=veto_ok,
            )
        )

    reg_payload = {
        "prev_registry_sha256": PREV_REGISTRY_SHA256,
        "block_id": BLOCK_ID,
        "block_code": BLOCK_CODE,
        "block_name": BLOCK_NAME,
        "active_blocks": ACTIVE_BLOCKS_AFTER_DEPLOY,
        "q_blocks_live": 1,
        "seed_heads": [r.chain_head_sha256 for r in seed_results],
    }
    new_registry_sha = hashlib.sha256(
        json.dumps(reg_payload, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    summary = {
        "brick": BUILT_IN_BRICK,
        "suite": 358,
        "version": "9.5.0-q1",
        "charter_verified": charter_verified,
        "block_id": BLOCK_ID,
        "block_code": BLOCK_CODE,
        "block_name": BLOCK_NAME,
        "sponsor_guild": SPONSOR_GUILD,
        "unilateral_legislative_power": False,
        "base_blocks": BASE_BLOCKS,
        "active_blocks_after_deploy": ACTIVE_BLOCKS_AFTER_DEPLOY,
        "j_to_p_blocks_live": "4/4 each (28/28)",
        "q_blocks_live": 1,
        "prev_registry_sha256": PREV_REGISTRY_SHA256,
        "new_registry_sha256": new_registry_sha,
        "limitation_disclosure": asdict(disclosure),
        "sqlite_db": str(LEDGER_DB_REL),
        "total_legit_events_accepted": sum(r.legit_events_accepted for r in seed_results),
        "total_redteam_attacks_tested": sum(r.redteam_attacks_tested for r in seed_results),
        "total_redteam_attacks_blocked": sum(r.redteam_attacks_blocked for r in seed_results),
        "per_seed": [asdict(r) for r in seed_results],
    }
    summary["benchmark_sha256"] = hashlib.sha256(
        json.dumps(summary, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    (repo_root / MANIFEST_OUT_REL).write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return summary
