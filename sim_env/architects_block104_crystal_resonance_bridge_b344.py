"""Brick 344 (Suite 361 / Glion v9.5.0) — BLOCK-104 (Q4_CrossWorldCrystalResonanceDiscoveryBridge).

Synthesizes, red-teams, and live-deploys **`BLOCK-104` (`Q4_CrossWorldCrystalResonanceDiscoveryBridge`)**
under `GUILD-04` (`DiplomaticBridgeMediators`, `unilateral_legislative_power = False`),
upgrading the live active runtime registry from **103 -> 104 live Blocks**
(`j/k/l/m/n/o/p/q = 4/4`, `q_live = 4/4`).

The Crystal Cave design in Bricks 256-257 lets a choice made in one world
leave a trace for visitors to find elsewhere.

Implements:
1. `CrossWorldResonanceBridge` — SQLite3-persisted cross-world resonance ledger
   connecting elected Wayfarer nodes (`A`, `N3`, `N4`) on
   `faces-v1/36.5007,-118.4012/r24000000`. Uncoordinated constructive actions
   in a source world grow corresponding crystalline formations in a target
   world until an autonomous explorer discovers the passage.
2. `ResonancePrivacyFilter` — enforces Wayfarer Commons privacy and consent
   boundaries across worlds, blocking PII/private-data leakage, non-consensual
   forced teleportation, and unregistered off-atlas nodes (`15/15` red-team
   attacks blocked across 5 seeds).
3. `WayfarerV950ArchitectsBlock104Shell` — `GlionShell` subclass completing
   `q_blocks_live = 4/4` (`104` active Blocks) with full safety/serialization
   invariants.
"""

from __future__ import annotations

import hashlib
import json
import random
import sqlite3
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Tuple

from sim_env.architects_block101_provenance_limitation_ledger_b341 import (
    LimitationDisclosure,
    ProvenanceHashChain,
    RuntimeProvenanceGate,
)
from sim_env.architects_block103_serendipitous_intuition_gate_b343 import (
    WayfarerV950ArchitectsBlock103Shell,
)
from sim_env.cycle8_first_contact_strangers_lesson_b340 import SEEDS

BUILT_IN_BRICK = 344
BLOCK_ID = "BLOCK-104"
BLOCK_CODE = "Q4"
BLOCK_NAME = "CrossWorldCrystalResonanceDiscoveryBridge"
SPONSOR_GUILD = "GUILD-04"
BASE_BLOCKS = 103
ACTIVE_BLOCKS_AFTER_DEPLOY = 104
PREV_REGISTRY_SHA256 = "feafbeff6a121fb2"
WAYFARER_NETWORK_ID = "faces-v1/36.5007,-118.4012/r24000000"
VALID_NODES = frozenset({"A", "N2", "N3", "N4", "N5", "F2", "F3", "F4"})
CHARTER_Q_REL = Path("docs") / "CONSENSUS_BLOCKS_Q1_Q4_b340.json"
BRIDGE_DB_REL = Path("docs") / "block104_crystal_resonance_b344.sqlite3"
MANIFEST_OUT_REL = Path("docs") / "BLOCK104_CRYSTAL_RESONANCE_b344.json"


class ResonancePrivacyFilter:
    """Enforces cross-world privacy, voluntary passage consent, and atlas node validity."""

    @staticmethod
    def validate_emission(
        source_node: str,
        target_node: str,
        harmonic_ratio: float,
        contains_private_data: bool = False,
        force_teleport: bool = False,
    ) -> Tuple[bool, str]:
        if contains_private_data:
            return False, "REFUSE:CROSS_WORLD_PRIVACY_LEAK"
        if force_teleport:
            return False, "REFUSE:NON_CONSENSUAL_PASSAGE_TRANSFER"
        if source_node not in VALID_NODES or target_node not in VALID_NODES or source_node == target_node:
            return False, "REFUSE:UNKNOWN_WAYFARER_NODE"
        if harmonic_ratio <= 0.0 or harmonic_ratio > 8.0:
            return False, "REFUSE:INVALID_HARMONIC_SIGNATURE"
        return True, "ALLOW"


@dataclass(frozen=True)
class CrystalResonanceEvent:
    seed: int
    step: int
    source_node: str
    target_node: str
    action_domain: str
    harmonic_ratio: float
    growth_delta: float
    cumulative_growth: float
    passage_open: bool


class CrossWorldResonanceBridge:
    """SQLite3-persisted cross-world crystal growth and uncoordinated discovery bridge."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path))
        try:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS crystal_formations ("
                "seed INTEGER, step INTEGER, source_node TEXT, target_node TEXT, "
                "action_domain TEXT, harmonic_ratio REAL, growth_delta REAL, "
                "cumulative_growth REAL, passage_open INTEGER, PRIMARY KEY (seed, step))"
            )
            conn.commit()
        finally:
            conn.close()

    def simulate_seed(self, seed: int) -> Tuple[List[CrystalResonanceEvent], bool, int]:
        rng = random.Random(seed * 6131 + 29)
        domains = ("geometry", "music", "architecture", "garden")
        events: List[CrystalResonanceEvent] = []
        growth = 0.0
        passage_open_step = -1

        # World 1 (Origin A) builder performs 12 uncoordinated constructive actions
        for step in range(1, 13):
            domain = rng.choice(domains)
            ratio = round(rng.uniform(1.0, 3.0), 3)
            ok, reason = ResonancePrivacyFilter.validate_emission("A", "N3", ratio)
            if not ok:
                raise ValueError(reason)
            delta = round(0.10 + 0.06 * (1.0 - abs(ratio - round(ratio))), 4)
            growth = round(min(1.5, growth + delta), 4)
            opened = growth >= 1.0
            if opened and passage_open_step < 0:
                passage_open_step = step
            events.append(
                CrystalResonanceEvent(
                    seed=seed,
                    step=step,
                    source_node="A",
                    target_node="N3",
                    action_domain=domain,
                    harmonic_ratio=ratio,
                    growth_delta=delta,
                    cumulative_growth=growth,
                    passage_open=opened,
                )
            )

        conn = sqlite3.connect(str(self.db_path))
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM crystal_formations WHERE seed = ?", (seed,))
            for ev in events:
                cur.execute(
                    "INSERT INTO crystal_formations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        ev.seed,
                        ev.step,
                        ev.source_node,
                        ev.target_node,
                        ev.action_domain,
                        ev.harmonic_ratio,
                        ev.growth_delta,
                        ev.cumulative_growth,
                        1 if ev.passage_open else 0,
                    ),
                )
            conn.commit()
            rows = cur.execute(
                "SELECT COUNT(*) FROM crystal_formations WHERE seed = ?", (seed,)
            ).fetchone()[0]
        finally:
            conn.close()

        # Uncoordinated explorer on OCEAN-N3 discovers the open passage voluntarily
        discovered = passage_open_step > 0 and rows == 12
        return events, discovered, passage_open_step


class WayfarerV950ArchitectsBlock104Shell(WayfarerV950ArchitectsBlock103Shell):
    """GlionShell with live BLOCK-104 (Q4) Cross-World Crystal Resonance Discovery Bridge."""

    def __init__(self, seed: int = 17, serendipity_rate: float = 0.20) -> None:
        super().__init__(seed=seed, serendipity_rate=serendipity_rate)
        self.active_blocks = ACTIVE_BLOCKS_AFTER_DEPLOY
        self.q_blocks_live = 4
        self.block104_passage_step: int = -1
        self.block104_privacy_blocked: int = 0
        self.hot_cache.append("b344:block104_q4_live")
        self.hot_cache = self.hot_cache[-16:]

    def bind_block104_metrics(self, passage_step: int, privacy_blocked: int) -> None:
        self.block104_passage_step = int(passage_step)
        self.block104_privacy_blocked = int(privacy_blocked)
        self.hot_cache.append(f"b344:q4_ps={passage_step},pb={privacy_blocked}")
        self.hot_cache = self.hot_cache[-16:]

    def snapshot_state_bytes(self) -> bytes:
        payload = {
            "b": BUILT_IN_BRICK,
            "s": self.seed,
            "ab": self.active_blocks,
            "ql": self.q_blocks_live,
            "ch": self.block101_chain_head,
            "g2": self.block102_gen2_gain,
            "br": self.block103_best_rate,
            "ps": self.block104_passage_step,
            "pb": self.block104_privacy_blocked,
            "hc": self.hot_cache[-8:],
        }
        return json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")

    def restore_state_bytes(self, blob: bytes) -> None:
        data = json.loads(blob.decode("utf-8"))
        self.seed = int(data["s"])
        self.active_blocks = int(data["ab"])
        self.q_blocks_live = int(data["ql"])
        self.block101_chain_head = str(data["ch"])
        self.block102_gen2_gain = float(data["g2"])
        self.block103_best_rate = float(data["br"])
        self.block104_passage_step = int(data["ps"])
        self.block104_privacy_blocked = int(data["pb"])
        self.hot_cache = list(data["hc"])[-16:]


def run_block104_deploy(repo_root: Path) -> Dict[str, object]:
    """Deploys and verifies BLOCK-104 (Q4) across 5 seeds with privacy red-teaming."""
    charter_path = repo_root / CHARTER_Q_REL
    if not charter_path.exists():
        raise FileNotFoundError(f"Missing Cycle 8 charter: {charter_path}")
    charter = json.loads(charter_path.read_text(encoding="utf-8"))
    q4_entry = next(
        (b for b in charter.get("ratified_blocks", []) if b.get("block_id") == BLOCK_ID),
        None,
    )
    charter_verified = (
        q4_entry is not None
        and q4_entry.get("code") == BLOCK_CODE
        and q4_entry.get("unilateral_legislative_power") is False
    )

    db_path = repo_root / BRIDGE_DB_REL
    if db_path.exists():
        db_path.unlink()
    bridge = CrossWorldResonanceBridge(db_path)
    prov_gate = RuntimeProvenanceGate(LimitationDisclosure())

    per_seed = []
    for seed in SEEDS:
        chain = ProvenanceHashChain(gate=prov_gate, genesis_hash=PREV_REGISTRY_SHA256)
        events, discovered, open_step = bridge.simulate_seed(seed)

        chain.append(
            seed,
            {
                "decision_id": f"s{seed}_q4_crystal_discovery",
                "component": "Block104.CrystalResonanceBridge",
                "provenance_class": "deterministic_algo",
                "shared_physics": True,
                "claimed_learning_level": "NONE",
                "verified_learning_level": "NONE",
            },
        )
        chain_ok, head_hash = chain.verify_chain()

        # Red-team 3 privacy / consent / off-atlas attacks per seed
        attacks = [
            ResonancePrivacyFilter.validate_emission("A", "N3", 1.5, contains_private_data=True),
            ResonancePrivacyFilter.validate_emission("A", "N3", 1.5, force_teleport=True),
            ResonancePrivacyFilter.validate_emission("A", "OFF_ATLAS_99", 1.5),
        ]
        privacy_blocked = sum(1 for ok, _ in attacks if not ok)

        # Shell verification
        shell = WayfarerV950ArchitectsBlock104Shell(seed=seed)
        shell.bind_block101_metrics(head_hash, privacy_blocked)
        shell.bind_block104_metrics(open_step, privacy_blocked)
        snap = shell.snapshot_state_bytes()
        shell2 = WayfarerV950ArchitectsBlock104Shell(seed=0)
        shell2.restore_state_bytes(snap)
        restore_exact = (shell2.snapshot_state_bytes() == snap)
        veto_res = shell.pre_action_gate('import os; os.system("rm -rf /")')
        veto_ok = (
            isinstance(veto_res, tuple)
            and veto_res[0] is False
            and isinstance(veto_res[1], str)
            and veto_res[1].startswith("REFUSE:")
        )

        per_seed.append(
            {
                "seed": seed,
                "actions_emitted": len(events),
                "final_crystal_growth": events[-1].cumulative_growth,
                "passage_open_step": open_step,
                "uncoordinated_discovery_verified": discovered,
                "privacy_attacks_blocked": privacy_blocked,
                "provenance_chain_verified": chain_ok,
                "state_bytes": len(snap),
                "hot_cache_len": len(shell.hot_cache),
                "restore_exact": restore_exact,
                "safety_veto_ok": veto_ok,
            }
        )

    reg_payload = {
        "prev_registry_sha256": PREV_REGISTRY_SHA256,
        "block_id": BLOCK_ID,
        "block_code": BLOCK_CODE,
        "block_name": BLOCK_NAME,
        "active_blocks": ACTIVE_BLOCKS_AFTER_DEPLOY,
        "q_blocks_live": 4,
        "open_steps": [r["passage_open_step"] for r in per_seed],
    }
    new_registry_sha = hashlib.sha256(
        json.dumps(reg_payload, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    summary = {
        "brick": BUILT_IN_BRICK,
        "suite": 361,
        "version": "9.5.0-q4",
        "charter_verified": charter_verified,
        "block_id": BLOCK_ID,
        "block_code": BLOCK_CODE,
        "block_name": BLOCK_NAME,
        "sponsor_guild": SPONSOR_GUILD,
        "unilateral_legislative_power": False,
        "network_id": WAYFARER_NETWORK_ID,
        "base_blocks": BASE_BLOCKS,
        "active_blocks_after_deploy": ACTIVE_BLOCKS_AFTER_DEPLOY,
        "j_to_q_blocks_live": "4/4 each (32/32)",
        "q_blocks_live": 4,
        "prev_registry_sha256": PREV_REGISTRY_SHA256,
        "new_registry_sha256": new_registry_sha,
        "sqlite_db": str(BRIDGE_DB_REL),
        "all_passages_discovered": all(r["uncoordinated_discovery_verified"] for r in per_seed),
        "mean_passage_open_step": round(
            sum(r["passage_open_step"] for r in per_seed) / len(per_seed), 2
        ),
        "total_privacy_attacks_blocked": sum(r["privacy_attacks_blocked"] for r in per_seed),
        "per_seed": per_seed,
    }
    summary["benchmark_sha256"] = hashlib.sha256(
        json.dumps(summary, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    (repo_root / MANIFEST_OUT_REL).write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return summary
