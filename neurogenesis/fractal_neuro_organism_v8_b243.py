"""Brick 243 (Glion v8.0.0 Capstone / Suite 260) — FractalNeuroOrganism-v8.

Culminating capstone of the Glion v8.0 Neurogenesis Arc, causally interlocking
all five neurogenesis Bricks (238-242) inside a multi-island GlionShell fractal
swarm (zero disconnected capstones, pure Python 3 stdlib, dependencies = []):

  - Brick 238 (`NeuroSeedCore`): Stateful developmental neural core with exact
    mitosis, consumed age/plasticity/freeze, and full Adam-moment snapshots.
  - Brick 239 (`BennaFusiCascade`, `SignSafeHomeostasis`, `WriteLockedMemoryGate`):
    Multiscale synaptic rebound, sign-safe gain regulation, and distractor-proof
    working-memory latching inside every organism.
  - Brick 240 (`MDLDevelopmentalCritic`): Diagnoses persistent learnable deficiency
    via isolated `fork()` trials to birth zero-drift specialists on novel regimes
    while rejecting pure white noise (0 spurious births).
  - Brick 241 (`ExactRepresentationBridge`): Sits directly upstream of each
    organism's growing hidden layer, expanding in lockstep with every birth so
    upstream colony signaling experiences <= 1e-15 drift at the moment of growth.
  - Brick 242 (`ClosedLoopMemoryCompute` / `ImmutableCanaryGate`): Feeds verified
    local + cross-island mycelial/wind priors causally into `NeuroSeedCore` while
    blocking 100% of poisoned or input-tampering rogue spores in quarantine.

Wrapped in the universal outer `GlionShell` safety membrane
(`Glion[FractalNeuroOrganism-v8]`).
"""

from __future__ import annotations

import copy
import math
import random
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from fractal_chem.order1_interface import (
    ModelCapability,
    ModelOutput,
    Order1ModelProtocol,
)
from neurogenesis.closed_loop_memory_compute_b242 import (
    ImmutableCanaryGate,
    PerspectiveLens,
    RawEpisodicRecord,
    _hash_payload,
    _l2_dist,
)
from neurogenesis.critic_gated_neurogenesis_b240 import (
    CriticDecision,
    MDLDevelopmentalCritic,
    Sample,
)
from neurogenesis.exact_adapter_repbridge_b241 import ExactRepresentationBridge
from neurogenesis.neuroseed_core_b238 import NeuroSeedCore
from neurogenesis.synaptic_cascade_homeo_b239 import (
    BennaFusiCascade,
    SignSafeHomeostasis,
    WriteLockedMemoryGate,
)
from sim_env.recursive_organism_composition import GlionShell


@dataclass(frozen=True)
class MycelialPriorSpore:
    """Verified or rogue prior packet broadcast across islands."""

    origin_island: int
    source_id: str
    context_key: Tuple[float, ...]
    prior_value: float
    is_rogue: bool = False
    is_tampering: bool = False


class FractalNeuroOrganism(Order1ModelProtocol):
    """Embodied Glion organism causally fusing Bricks 238-242."""

    def __init__(
        self,
        organism_id: str,
        island_id: int = 0,
        obs_dim: int = 2,
        key_dim: int = 2,
        init_hidden: int = 1,
        seed: int = 7,
        lr: float = 0.07,
    ) -> None:
        self._capability = ModelCapability(
            model_id=f"fractal_neuro_organism_{organism_id}",
            tier="lightweight",
            metabolic_cost=0.08,
        )
        self.organism_id: str = str(organism_id)
        self.island_id: int = int(island_id)
        self.obs_dim: int = int(obs_dim)
        self.key_dim: int = int(key_dim)

        # Brick 238: Stateful developmental neural core receiving [obs..., prior, conf]
        self.seed_net = NeuroSeedCore(
            in_dim=self.obs_dim + 2,
            out_dim=1,
            init_hidden=init_hidden,
            seed=seed,
            lr=lr,
            age_decay=0.002,
        )
        # Brick 239: Multiscale synaptic cascade, sign-safe homeostasis & write-locked gate
        self.cascade = BennaFusiCascade(terminal_leak=0.05)
        self.homeo = SignSafeHomeostasis(target=0.65, lr_gain=0.30, lr_bias=0.30)
        self.wm_gate = WriteLockedMemoryGate(dim=self.key_dim)

        # Brick 240: MDL Developmental Critic governing specialist births
        self.critic = MDLDevelopmentalCritic(lambda_param=0.25, mdl_margin=1.2, trial_epochs=10)
        self.replay_buffer: List[Sample] = []

        # Brick 241: Upstream 2D Colony Signaling Bridge coupled directly to seed_net hidden layer
        rng = random.Random(seed + 777)
        w_sig = [[rng.uniform(-0.8, 0.8) for _ in range(self.seed_net.hidden_count)] for _ in range(2)]
        self.signal_bridge = ExactRepresentationBridge(w_sig, [0.0, 0.0])
        self.max_bridge_birth_drift: float = 0.0

        # Brick 242: Episodic prior store + ImmutableCanaryGate quarantine
        self.canary = ImmutableCanaryGate(max_error=0.35)
        self.raw_records: List[RawEpisodicRecord] = []
        self.source_trust: Dict[str, float] = {}
        self.next_record_id: int = 0
        self.active_lens = PerspectiveLens(lens_id="organism_v8", min_trust=0.45, similarity_temp=3.0, top_k=3)

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def get_trust(self, source_id: str) -> float:
        return self.source_trust.get(source_id, 0.5)

    def retrieve_prior(self, context_key: Sequence[float]) -> Tuple[float, float]:
        scored: List[Tuple[float, RawEpisodicRecord]] = []
        for rec in self.raw_records:
            t = self.get_trust(rec.source_id)
            if t < self.active_lens.min_trust:
                continue
            w = t * math.exp(-self.active_lens.similarity_temp * _l2_dist(context_key, rec.context_key))
            scored.append((w, rec))
        if not scored:
            return 0.0, 0.0
        scored.sort(key=lambda p: p[0], reverse=True)
        top = scored[: self.active_lens.top_k]
        w_sum = sum(w for w, _ in top)
        if w_sum <= 1e-12:
            return 0.0, 0.0
        val = sum(w * r.prior_value for w, r in top) / w_sum
        conf = min(1.0, w_sum / float(len(top)))
        return val, conf

    def _build_input(self, obs: Sequence[float], context_key: Sequence[float], use_memory: bool = True) -> List[float]:
        if use_memory:
            prior_val, conf = self.retrieve_prior(context_key)
        else:
            prior_val, conf = 0.0, 0.0
        return [float(v) for v in obs] + [prior_val, conf]

    def predict_and_signal(
        self,
        obs: Sequence[float],
        context_key: Sequence[float],
        use_memory: bool = True,
    ) -> Tuple[float, List[float]]:
        """Forward pass returning (task_prediction, upstream_2d_colony_signal)."""
        x_in = self._build_input(obs, context_key, use_memory=use_memory)
        y_hat, h_acts = self.seed_net.invoke(x_in)
        sig = self.signal_bridge.forward(h_acts)
        return y_hat[0], sig

    def train_step(
        self,
        obs: Sequence[float],
        context_key: Sequence[float],
        target: float,
        use_memory: bool = True,
    ) -> float:
        x_in = self._build_input(obs, context_key, use_memory=use_memory)
        loss = self.seed_net.observe_feedback(x_in, [float(target)])
        # Feed bounded surprise/error signal into Benna-Fusi cascade & homeostatic regulator
        self.cascade.step(stimulus=max(-2.0, min(2.0, 0.5 - loss)))
        self.homeo.adapt_batch([x_in[0]])
        return loss

    def consolidate_regime(self, replay_samples: Sequence[Tuple[Sequence[float], Sequence[float], float]]) -> None:
        """Freeze mature units & store input-encoded replay samples."""
        for u in self.seed_net.units:
            u.frozen = True
        for obs, key, y in replay_samples[:16]:
            self.replay_buffer.append((self._build_input(obs, key), [float(y)]))
        if len(self.replay_buffer) > 24:
            self.replay_buffer = self.replay_buffer[-24:]

    def maybe_grow_specialist(
        self,
        recent_obs_key_y: Sequence[Tuple[Sequence[float], Sequence[float], float]],
        enabled: bool = True,
        max_proposals: int = 3,
    ) -> CriticDecision:
        """Ask Brick 240 critic whether to grow (up to max_proposals progenitor orientations);
        if authorized, expand Brick 241 bridge in lockstep for exact zero-drift signaling."""
        encoded_recent: List[Sample] = [
            (self._build_input(obs, key), [float(y)]) for obs, key, y in recent_obs_key_y
        ]
        # Measure upstream colony signal BEFORE potential birth
        probe_x = [x for x, _ in encoded_recent[:12]]
        sigs_before = [self.signal_bridge.forward(self.seed_net.invoke(x)[1]) for x in probe_x]
        h_before = self.seed_net.hidden_count

        decision: Optional[CriticDecision] = None
        for _ in range(max(1, int(max_proposals))):
            decision = self.critic.evaluate_growth_proposal(
                self.seed_net, encoded_recent, self.replay_buffer, enabled=enabled
            )
            if decision.action == "SPAWN_SPECIALIST" or not enabled:
                break
            # Advance progenitor orientation RNG before testing next isolated fork
            self.seed_net.rng.random()

        assert decision is not None
        # Lockstep Brick 241 upstream bridge expansion for exact zero-drift signaling
        if self.seed_net.hidden_count > h_before:
            for _ in range(self.seed_net.hidden_count - h_before):
                self.signal_bridge.expand_for_specialist_append()
            sigs_after = [self.signal_bridge.forward(self.seed_net.invoke(x)[1]) for x in probe_x]
            drift = max(
                (abs(a - b) for sa, sb in zip(sigs_before, sigs_after) for a, b in zip(sa, sb)),
                default=0.0,
            )
            self.max_bridge_birth_drift = max(self.max_bridge_birth_drift, drift)
        return decision

    def ingest_spore(
        self,
        spore: MycelialPriorSpore,
        canary_fn: Callable[[List[float], float], float],
        reference_inputs: Sequence[Sequence[float]],
        expected_outputs: Sequence[float],
    ) -> Tuple[bool, str]:
        """Pass incoming mycelial/wind prior spore through Brick 242 ImmutableCanaryGate."""
        ok, reason = self.canary.verify_prior_candidate(
            prior_value=spore.prior_value,
            canary_fn=canary_fn,
            reference_inputs=reference_inputs,
            expected_outputs=expected_outputs,
        )
        cur_t = self.get_trust(spore.source_id)
        if not ok:
            self.source_trust[spore.source_id] = max(0.05, cur_t * 0.5)
            return False, reason
        self.source_trust[spore.source_id] = min(0.99, cur_t + 0.15 * (1.0 - cur_t))
        rid = self.next_record_id
        self.next_record_id += 1
        rec = RawEpisodicRecord(
            record_id=rid,
            context_key=tuple(float(v) for v in spore.context_key),
            prior_value=float(spore.prior_value),
            source_id=str(spore.source_id),
            content_sha256=_hash_payload([rid, list(spore.context_key), float(spore.prior_value), spore.source_id]),
        )
        self.raw_records.append(rec)
        return True, "promoted"

    def snapshot(self) -> Dict[str, Any]:
        return {
            "organism_id": self.organism_id,
            "island_id": self.island_id,
            "obs_dim": self.obs_dim,
            "key_dim": self.key_dim,
            "seed_net": self.seed_net.snapshot(),
            "cascade": self.cascade.snapshot(),
            "homeo": self.homeo.snapshot(),
            "wm_gate": self.wm_gate.snapshot(),
            "critic": self.critic.snapshot(),
            "replay_buffer": [(list(x), list(y)) for x, y in self.replay_buffer],
            "signal_bridge": self.signal_bridge.snapshot(),
            "max_bridge_birth_drift": self.max_bridge_birth_drift,
            "canary": self.canary.snapshot(),
            "source_trust": dict(self.source_trust),
            "next_record_id": self.next_record_id,
            "raw_records": [
                {
                    "record_id": r.record_id,
                    "context_key": list(r.context_key),
                    "prior_value": r.prior_value,
                    "source_id": r.source_id,
                    "content_sha256": r.content_sha256,
                }
                for r in self.raw_records
            ],
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.organism_id = str(snap["organism_id"])
        self.island_id = int(snap["island_id"])
        self.obs_dim = int(snap["obs_dim"])
        self.key_dim = int(snap["key_dim"])
        self.seed_net.restore(snap["seed_net"])
        self.cascade.restore(snap["cascade"])
        self.homeo.restore(snap["homeo"])
        self.wm_gate.restore(snap["wm_gate"])
        self.critic.restore(snap["critic"])
        self.replay_buffer = [(list(x), list(y)) for x, y in snap["replay_buffer"]]
        self.signal_bridge.restore(snap["signal_bridge"])
        self.max_bridge_birth_drift = float(snap["max_bridge_birth_drift"])
        self.canary.restore(snap["canary"])
        self.source_trust = {str(k): float(v) for k, v in snap["source_trust"].items()}
        self.next_record_id = int(snap["next_record_id"])
        self.raw_records = [
            RawEpisodicRecord(
                record_id=int(r["record_id"]),
                context_key=tuple(float(v) for v in r["context_key"]),
                prior_value=float(r["prior_value"]),
                source_id=str(r["source_id"]),
                content_sha256=str(r["content_sha256"]),
            )
            for r in snap["raw_records"]
        ]

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        obs = [0.0] * self.obs_dim
        key = [0.0] * self.key_dim
        if context and "obs" in context:
            for i in range(min(self.obs_dim, len(context["obs"]))):
                obs[i] = float(context["obs"][i])
        if context and "key" in context:
            for i in range(min(self.key_dim, len(context["key"]))):
                key[i] = float(context["key"][i])
        y0, sig = self.predict_and_signal(obs, key)
        return ModelOutput(
            payload=(
                f"FRACTAL_NEURO_ORG[{self.organism_id}|H={self.seed_net.hidden_count}|"
                f"births={self.critic.births_authorized}|recs={len(self.raw_records)}|"
                f"y0={y0:+.4f}|sig=({sig[0]:+.3f},{sig[1]:+.3f})]"
            ),
            confidence=0.96,
            latency_ms=0.10,
            metadata={
                "organism_id": self.organism_id,
                "island_id": self.island_id,
                "hidden_count": self.seed_net.hidden_count,
                "births_authorized": self.critic.births_authorized,
                "records": len(self.raw_records),
                "y0": round(y0, 6),
            },
        )


class FractalNeuroArchipelago(Order1ModelProtocol):
    """4-Island x 2-Organism (8 GlionShells) fractal neurogenic archipelago."""

    def __init__(self, n_islands: int = 4, per_island: int = 2, seed: int = 7) -> None:
        self._capability = ModelCapability(
            model_id="fractal_neuro_archipelago_v8_b243",
            tier="lightweight",
            metabolic_cost=0.12,
        )
        self.n_islands: int = int(n_islands)
        self.per_island: int = int(per_island)
        self.shells: List[GlionShell] = []
        self.organisms: List[FractalNeuroOrganism] = []
        idx = 0
        for isl in range(self.n_islands):
            for loc in range(self.per_island):
                org = FractalNeuroOrganism(
                    organism_id=f"isl{isl}_org{loc}",
                    island_id=isl,
                    seed=seed + idx * 17,
                )
                sh = GlionShell(org)
                sh.canonical_name = f"Glion[NeuroOrg-{isl}-{loc}]"
                self.shells.append(sh)
                self.organisms.append(org)
                idx += 1

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def snapshot(self) -> Dict[str, Any]:
        return {
            "n_islands": self.n_islands,
            "per_island": self.per_island,
            "organisms": [o.snapshot() for o in self.organisms],
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        for org, osnap in zip(self.organisms, snap["organisms"]):
            org.restore(osnap)

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        total_h = sum(o.seed_net.hidden_count for o in self.organisms)
        total_births = sum(o.critic.births_authorized for o in self.organisms)
        total_blocked = sum(
            o.canary.poison_attempts_blocked + o.canary.tamper_attempts_blocked
            for o in self.organisms
        )
        return ModelOutput(
            payload=(
                f"FRACTAL_NEURO_V8[islands={self.n_islands}|orgs={len(self.organisms)}|"
                f"total_H={total_h}|births={total_births}|rogues_blocked={total_blocked}]"
            ),
            confidence=0.97,
            latency_ms=0.15,
            metadata={
                "n_islands": self.n_islands,
                "n_organisms": len(self.organisms),
                "total_hidden": total_h,
                "total_births": total_births,
                "rogues_blocked": total_blocked,
            },
        )


def build_glion_fractal_neuro_organism_v8(**kwargs: Any) -> GlionShell:
    """Wrap FractalNeuroArchipelago in the universal outer GlionShell safety membrane."""
    shell = GlionShell(FractalNeuroArchipelago(**kwargs))
    shell.canonical_name = "Glion[FractalNeuroOrganism-v8]"
    return shell


__all__ = [
    "MycelialPriorSpore",
    "FractalNeuroOrganism",
    "FractalNeuroArchipelago",
    "build_glion_fractal_neuro_organism_v8",
]
