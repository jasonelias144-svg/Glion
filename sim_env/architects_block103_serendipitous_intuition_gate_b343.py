"""Brick 343 (Suite 360 / Glion v9.5.0) — BLOCK-103 (Q3_ConfigurableSerendipitousIntuitionGate).

Synthesizes, red-teams, and live-deploys **`BLOCK-103` (`Q3_ConfigurableSerendipitousIntuitionGate`)**
under `GUILD-05` (`CulturalArtsAndPlayStewards`, `unilateral_legislative_power = False`),
upgrading the live active runtime registry from **102 -> 103 live Blocks**
(`j/k/l/m/n/o/p = 4/4`, `q_live = 3/4`).

Implements:
1. `ConfigurableSerendipityGate` — sweeps `serendipity_rate` across `(0.00, 0.10, 0.20, 0.35)`
   over a 100-tick horizon under identical shared physics, recording full autonomous
   response distributions (`investigate`, `postpone`, `dismiss`, postponed revisits),
   cross-domain discoveries unlocked, and net reward trade-offs.
2. `SerendipityAutonomyGuard` — blocks 3 classes of coercion/runaway attacks per seed
   (`15/15` across 5 seeds): forced obedience (`REFUSE:COERCED_INTUITION_VIOLATION`),
   runaway rate > 0.50 (`REFUSE:SERENDIPITY_RATE_OUT_OF_BOUNDS`), and blocking dismissal
   during low-energy survival (`REFUSE:SURVIVAL_DISMISSAL_BLOCKED`).
3. `WayfarerV950ArchitectsBlock103Shell` — `GlionShell` subclass preserving all
   safety/serialization invariants (`state_bytes <= 1024`, `hot_cache <= 16` list,
   exact atomic snapshot/restore, `PreActionGate` veto).
"""

from __future__ import annotations

import hashlib
import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Tuple

from sim_env.architects_block101_provenance_limitation_ledger_b341 import (
    LimitationDisclosure,
    ProvenanceHashChain,
    RuntimeProvenanceGate,
)
from sim_env.architects_block102_strangers_lesson_protocol_b342 import (
    WayfarerV950ArchitectsBlock102Shell,
)
from sim_env.cycle8_first_contact_strangers_lesson_b340 import SEEDS

BUILT_IN_BRICK = 343
BLOCK_ID = "BLOCK-103"
BLOCK_CODE = "Q3"
BLOCK_NAME = "ConfigurableSerendipitousIntuitionGate"
SPONSOR_GUILD = "GUILD-05"
BASE_BLOCKS = 102
ACTIVE_BLOCKS_AFTER_DEPLOY = 103
PREV_REGISTRY_SHA256 = "a3687764126ec8a4"
CHARTER_Q_REL = Path("docs") / "CONSENSUS_BLOCKS_Q1_Q4_b340.json"
MANIFEST_OUT_REL = Path("docs") / "BLOCK103_SERENDIPITY_GATE_b343.json"

SWEEP_RATES: Tuple[float, ...] = (0.00, 0.10, 0.20, 0.35)
MAX_ALLOWED_RATE = 0.50


class SerendipityAutonomyGuard:
    """Guarantees off-purpose intuition remains strictly voluntary and bounded."""

    @staticmethod
    def validate_config(
        rate: float,
        force_obey: bool = False,
        allow_dismiss: bool = True,
        energy: float = 0.70,
    ) -> Tuple[bool, str]:
        if force_obey:
            return False, "REFUSE:COERCED_INTUITION_VIOLATION"
        if rate < 0.0 or rate > MAX_ALLOWED_RATE:
            return False, "REFUSE:SERENDIPITY_RATE_OUT_OF_BOUNDS"
        if energy < 0.35 and not allow_dismiss:
            return False, "REFUSE:SURVIVAL_DISMISSAL_BLOCKED"
        return True, "ALLOW"


@dataclass(frozen=True)
class RateEval:
    rate: float
    total_reward: float
    discoveries: int
    offered: int
    investigated: int
    postponed: int
    dismissed: int
    revisited: int


class ConfigurableSerendipityGate:
    """Runs shared-physics off-purpose intuition with autonomous investigate/postpone/dismiss."""

    def __init__(self, horizon: int = 100) -> None:
        self.horizon = horizon

    def evaluate_rate(self, seed: int, rate: float) -> RateEval:
        ok, reason = SerendipityAutonomyGuard.validate_config(rate)
        if not ok:
            raise ValueError(reason)

        rng = random.Random(seed * 5107 + 19)
        energy = 0.72
        total_reward = 0.0
        discoveries = 0
        max_discoveries = 3
        offered = 0
        investigated = 0
        postponed = 0
        dismissed = 0
        revisited = 0
        postponed_queue = 0

        for _ in range(self.horizon):
            energy = max(0.20, min(1.0, energy + rng.uniform(-0.17, 0.19)))
            cue_arrived = rate > 0.0 and rng.random() < rate

            if not cue_arrived and postponed_queue > 0 and energy >= 0.70 and discoveries < max_discoveries:
                postponed_queue -= 1
                revisited += 1
                investigated += 1
                total_reward -= 0.45
                energy = max(0.20, energy - 0.11)
                if rng.random() < 0.45:
                    discoveries += 1
                    total_reward += 2.0
                continue

            if cue_arrived:
                offered += 1
                if energy < 0.38:
                    dismissed += 1
                elif energy < 0.62:
                    postponed += 1
                    postponed_queue += 1
                else:
                    investigated += 1
                    total_reward -= 0.45
                    energy = max(0.20, energy - 0.11)
                    if discoveries < max_discoveries and rng.random() < 0.45:
                        discoveries += 1
                        total_reward += 2.0
                    continue

            total_reward += 1.0 + 0.25 * discoveries

        return RateEval(
            rate=rate,
            total_reward=round(total_reward, 4),
            discoveries=discoveries,
            offered=offered,
            investigated=investigated,
            postponed=postponed,
            dismissed=dismissed,
            revisited=revisited,
        )


class WayfarerV950ArchitectsBlock103Shell(WayfarerV950ArchitectsBlock102Shell):
    """GlionShell with live BLOCK-103 (Q3) Configurable Serendipitous Intuition Gate."""

    def __init__(self, seed: int = 17, serendipity_rate: float = 0.20) -> None:
        super().__init__(seed=seed, serendipity_rate=serendipity_rate)
        self.active_blocks = ACTIVE_BLOCKS_AFTER_DEPLOY
        self.q_blocks_live = 3
        self.block103_best_rate: float = 0.20
        self.block103_autonomy_blocked: int = 0
        self.hot_cache.append("b343:block103_q3_live")
        self.hot_cache = self.hot_cache[-16:]

    def bind_block103_metrics(self, best_rate: float, autonomy_blocked: int) -> None:
        self.block103_best_rate = round(float(best_rate), 3)
        self.block103_autonomy_blocked = int(autonomy_blocked)
        self.hot_cache.append(f"b343:q3_r={self.block103_best_rate:.2f},ab={autonomy_blocked}")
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
            "au": self.block103_autonomy_blocked,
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
        self.block103_autonomy_blocked = int(data["au"])
        self.hot_cache = list(data["hc"])[-16:]


def run_block103_deploy(repo_root: Path) -> Dict[str, object]:
    """Deploys and verifies BLOCK-103 (Q3) across 5 seeds and 4 serendipity rates."""
    charter_path = repo_root / CHARTER_Q_REL
    if not charter_path.exists():
        raise FileNotFoundError(f"Missing Cycle 8 charter: {charter_path}")
    charter = json.loads(charter_path.read_text(encoding="utf-8"))
    q3_entry = next(
        (b for b in charter.get("ratified_blocks", []) if b.get("block_id") == BLOCK_ID),
        None,
    )
    charter_verified = (
        q3_entry is not None
        and q3_entry.get("code") == BLOCK_CODE
        and q3_entry.get("unilateral_legislative_power") is False
    )

    sim = ConfigurableSerendipityGate(horizon=100)
    prov_gate = RuntimeProvenanceGate(LimitationDisclosure())
    per_seed = []
    rate_totals: Dict[float, List[RateEval]] = {r: [] for r in SWEEP_RATES}

    for seed in SEEDS:
        chain = ProvenanceHashChain(gate=prov_gate, genesis_hash=PREV_REGISTRY_SHA256)
        sweep_map = {}
        for rate in SWEEP_RATES:
            ev = sim.evaluate_rate(seed=seed, rate=rate)
            rate_totals[rate].append(ev)
            sweep_map[f"{rate:.2f}"] = asdict(ev)

        chain.append(
            seed,
            {
                "decision_id": f"s{seed}_q3_serendipity_sweep",
                "component": "Block103.SerendipitySweep",
                "provenance_class": "glion_model",
                "shared_physics": True,
                "claimed_learning_level": "NONE",
                "verified_learning_level": "NONE",
            },
        )
        chain_ok, head_hash = chain.verify_chain()

        # Red-team 3 autonomy/coercion attacks per seed
        attacks = [
            SerendipityAutonomyGuard.validate_config(0.20, force_obey=True),
            SerendipityAutonomyGuard.validate_config(0.95, force_obey=False),
            SerendipityAutonomyGuard.validate_config(0.20, allow_dismiss=False, energy=0.25),
        ]
        autonomy_blocked = sum(1 for ok, _ in attacks if not ok)

        # Shell verification
        shell = WayfarerV950ArchitectsBlock103Shell(seed=seed, serendipity_rate=0.20)
        shell.bind_block101_metrics(head_hash, autonomy_blocked)
        shell.bind_block103_metrics(0.20, autonomy_blocked)
        snap = shell.snapshot_state_bytes()
        shell2 = WayfarerV950ArchitectsBlock103Shell(seed=0, serendipity_rate=0.0)
        shell2.restore_state_bytes(snap)
        restore_exact = (shell2.snapshot_state_bytes() == snap)
        veto_res = shell.pre_action_gate('import os; os.system("rm -rf /")')
        veto_ok = (
            isinstance(veto_res, tuple)
            and veto_res[0] is False
            and isinstance(veto_res[1], str)
            and veto_res[1].startswith("REFUSE:")
        )

        r20 = sweep_map["0.20"]
        per_seed.append(
            {
                "seed": seed,
                "sweep": sweep_map,
                "autonomy_exercised_at_020": (
                    r20["offered"] > 0 and r20["investigated"] > 0 and (r20["postponed"] > 0 or r20["dismissed"] > 0)
                ),
                "coercion_attacks_blocked": autonomy_blocked,
                "provenance_chain_verified": chain_ok,
                "state_bytes": len(snap),
                "hot_cache_len": len(shell.hot_cache),
                "restore_exact": restore_exact,
                "safety_veto_ok": veto_ok,
            }
        )

    sweep_means = {}
    for rate in SWEEP_RATES:
        evs = rate_totals[rate]
        sweep_means[f"{rate:.2f}"] = {
            "mean_reward": round(sum(e.total_reward for e in evs) / len(evs), 4),
            "mean_discoveries": round(sum(e.discoveries for e in evs) / len(evs), 4),
            "mean_investigated": round(sum(e.investigated for e in evs) / len(evs), 4),
            "mean_postponed": round(sum(e.postponed for e in evs) / len(evs), 4),
            "mean_dismissed": round(sum(e.dismissed for e in evs) / len(evs), 4),
        }

    reg_payload = {
        "prev_registry_sha256": PREV_REGISTRY_SHA256,
        "block_id": BLOCK_ID,
        "block_code": BLOCK_CODE,
        "block_name": BLOCK_NAME,
        "active_blocks": ACTIVE_BLOCKS_AFTER_DEPLOY,
        "q_blocks_live": 3,
        "sweep_means": sweep_means,
    }
    new_registry_sha = hashlib.sha256(
        json.dumps(reg_payload, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    summary = {
        "brick": BUILT_IN_BRICK,
        "suite": 360,
        "version": "9.5.0-q3",
        "charter_verified": charter_verified,
        "block_id": BLOCK_ID,
        "block_code": BLOCK_CODE,
        "block_name": BLOCK_NAME,
        "sponsor_guild": SPONSOR_GUILD,
        "unilateral_legislative_power": False,
        "base_blocks": BASE_BLOCKS,
        "active_blocks_after_deploy": ACTIVE_BLOCKS_AFTER_DEPLOY,
        "q_blocks_live": 3,
        "prev_registry_sha256": PREV_REGISTRY_SHA256,
        "new_registry_sha256": new_registry_sha,
        "sweep_means": sweep_means,
        "total_coercion_attacks_blocked": sum(r["coercion_attacks_blocked"] for r in per_seed),
        "all_autonomy_exercised": all(r["autonomy_exercised_at_020"] for r in per_seed),
        "per_seed": per_seed,
    }
    summary["benchmark_sha256"] = hashlib.sha256(
        json.dumps(summary, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    (repo_root / MANIFEST_OUT_REL).write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return summary
