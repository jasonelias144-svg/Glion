"""Brick 240 (Glion v8.0.0 / Suite 257) — CriticGated-Neurogenesis.

Third Brick of the Glion v8.0 Neurogenesis Arc, wiring an MDL DevelopmentalCritic
directly onto Brick 238's `NeuroSeedCore` so persistent learnable deficiency—not
a fixed schedule—causally governs unit mitosis, zero-drift specialist birth,
consolidation freezing, and causal apoptosis/pruning (closing NM-443, NM-444,
NM-463, NM-KNOW-000022, and NM-KNOW-000135):

  1. Diagnose Before Growing (`NM-KNOW-000022`):
     Separates persistent *learnable* deficiency from irreducible white noise
     via isolated `fork()` counterfactual MDL trials. On pure noise uncorrelated
     with inputs, forked trials fail to beat the MDL threshold -> 0 spurious births.
  2. Function-Preserving Specialist Birth & Mitosis (`NM-KNOW-000135`):
     - Zero-out specialist birth (`w_out = 0.0`, exact 0.0 drift at birth) while
       mature prior-regime units stay frozen, preventing catastrophic forgetting
       across A -> B -> A continual learning.
     - Exact zero-perturbation mitosis from Brick 238 when splitting active units.
  3. Causal Apoptosis / Pruning:
     Counterfactually ablates each unfrozen unit on the replay buffer; if
     removing a redundant unit lowers MDL with negligible loss impact, prunes it.
  4. Full Lifecycle & `GlionShell` Safety Membrane (`Glion[CriticGated-Neurogenesis]`):
     Pure Python 3 standard library (`dependencies = []`), `snapshot`/`restore`
     with exact continuation parity, `PreActionGate` veto + `REFUSE:`, `hot_cache <= 16`.
"""

from __future__ import annotations

import copy
import math
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from fractal_chem.order1_interface import (
    ModelCapability,
    ModelOutput,
    Order1ModelProtocol,
)
from neurogenesis.neuroseed_core_b238 import NeuroSeedCore, NeuroUnit
from sim_env.recursive_organism_composition import GlionShell


Sample = Tuple[List[float], List[float]]


@dataclass
class CriticDecision:
    action: str  # "HOLD" | "SPAWN_SPECIALIST" | "MITOSIS" | "PRUNE"
    mdl_before: float
    mdl_after: float
    birth_drift: float = 0.0
    unit_index: Optional[int] = None
    reason: str = ""


class MDLDevelopmentalCritic:
    """MDL critic that governs structural birth & pruning via isolated fork() trials."""

    def __init__(
        self,
        lambda_param: float = 0.25,
        mdl_margin: float = 1.5,
        prune_loss_tol: float = 1e-3,
        max_units: int = 12,
        trial_epochs: int = 8,
    ) -> None:
        self.lambda_param: float = float(lambda_param)
        self.mdl_margin: float = float(mdl_margin)
        self.prune_loss_tol: float = float(prune_loss_tol)
        self.max_units: int = int(max_units)
        self.trial_epochs: int = int(trial_epochs)
        self.births_authorized: int = 0
        self.births_rejected: int = 0
        self.units_pruned: int = 0

    def compute_mdl(self, mse: float, param_count: int, n_samples: int) -> float:
        return float(n_samples) * math.log(max(mse, 0.0) + 1e-5) + self.lambda_param * float(param_count)

    @staticmethod
    def eval_mse(net: NeuroSeedCore, samples: Sequence[Sample]) -> float:
        if not samples:
            return 0.0
        total = 0.0
        for x, y in samples:
            y_hat, _ = net.invoke(x)
            for yh, yt in zip(y_hat, y):
                d = yh - yt
                total += d * d
        return total / float(len(samples) * net.out_dim)

    def spawn_zero_drift_specialist(
        self,
        net: NeuroSeedCore,
        w_in_hint: Optional[Sequence[float]] = None,
    ) -> Tuple[int, float]:
        """Append a fresh plastic specialist unit with w_out=0.0 (exact 0.0 output drift at birth)."""
        uid = net.next_unit_id
        net.next_unit_id += 1
        scale = 1.0 / math.sqrt(max(1, net.in_dim))
        if w_in_hint is not None and len(w_in_hint) == net.in_dim:
            w_in = [float(v) for v in w_in_hint]
        else:
            w_in = [net.rng.uniform(-scale, scale) for _ in range(net.in_dim)]
        b_in = net.rng.uniform(-0.15, 0.15)
        unit = NeuroUnit(
            unit_id=uid,
            w_in=w_in,
            b_in=b_in,
            w_out=[0.0] * net.out_dim,
            m_in=[0.0] * net.in_dim,
            v_in=[0.0] * net.in_dim,
            m_b=0.0,
            v_b=0.0,
            m_out=[0.0] * net.out_dim,
            v_out=[0.0] * net.out_dim,
            age=0,
            plasticity=1.0,
            frozen=False,
            parent_id=None,
            birth_step=net.step_count,
        )
        net.units.append(unit)
        net.mitosis_count += 1
        return uid, 0.0

    def evaluate_growth_proposal(
        self,
        net: NeuroSeedCore,
        recent_batch: Sequence[Sample],
        replay_batch: Sequence[Sample],
        enabled: bool = True,
    ) -> CriticDecision:
        """Run an isolated fork() counterfactual trial to test whether growth beats MDL."""
        all_eval = list(recent_batch) + list(replay_batch)
        if not enabled or not recent_batch or net.hidden_count >= self.max_units:
            mse_now = self.eval_mse(net, all_eval)
            mdl_now = self.compute_mdl(mse_now, net.parameter_count(), len(all_eval))
            return CriticDecision("HOLD", mdl_now, mdl_now, reason="disabled_or_capped")

        # Baseline: fork without growth, train for trial_epochs on recent_batch
        ctrl_fork = net.fork(mode="eval_fork")
        for _ in range(self.trial_epochs):
            for x, y in recent_batch:
                ctrl_fork.observe_feedback(x, y)
        mse_ctrl = self.eval_mse(ctrl_fork, all_eval)
        mdl_ctrl = self.compute_mdl(mse_ctrl, ctrl_fork.parameter_count(), len(all_eval))

        # Candidate: fork with zero-drift specialist birth, train for identical trial_epochs
        cand_fork = net.fork(mode="eval_fork")
        pre_outs = [cand_fork.invoke(x)[0] for x, _ in all_eval]
        self.spawn_zero_drift_specialist(cand_fork)
        post_outs = [cand_fork.invoke(x)[0] for x, _ in all_eval]
        birth_drift = 0.0
        for a, b in zip(pre_outs, post_outs):
            for xa, xb in zip(a, b):
                birth_drift = max(birth_drift, abs(xa - xb))

        for _ in range(self.trial_epochs):
            for x, y in recent_batch:
                cand_fork.observe_feedback(x, y)
        mse_cand = self.eval_mse(cand_fork, all_eval)
        mdl_cand = self.compute_mdl(mse_cand, cand_fork.parameter_count(), len(all_eval))

        if mdl_cand < mdl_ctrl - self.mdl_margin:
            # Authorize and commit zero-drift specialist birth on the live network
            self.spawn_zero_drift_specialist(net)
            self.births_authorized += 1
            return CriticDecision(
                action="SPAWN_SPECIALIST",
                mdl_before=mdl_ctrl,
                mdl_after=mdl_cand,
                birth_drift=birth_drift,
                unit_index=net.hidden_count - 1,
                reason="mdl_improved_on_fork",
            )

        self.births_rejected += 1
        return CriticDecision(
            action="HOLD",
            mdl_before=mdl_ctrl,
            mdl_after=mdl_cand,
            birth_drift=birth_drift,
            reason="insufficient_mdl_gain_or_noise",
        )

    def prune_redundant_units(
        self,
        net: NeuroSeedCore,
        eval_batch: Sequence[Sample],
    ) -> List[int]:
        """Counterfactually ablate unfrozen units; prune those whose removal improves MDL."""
        pruned_ids: List[int] = []
        if not eval_batch or net.hidden_count <= 1:
            return pruned_ids

        changed = True
        while changed and net.hidden_count > 1:
            changed = False
            base_mse = self.eval_mse(net, eval_batch)
            base_mdl = self.compute_mdl(base_mse, net.parameter_count(), len(eval_batch))
            best_idx: Optional[int] = None
            best_mdl = base_mdl

            for idx, u in enumerate(net.units):
                if u.frozen:
                    continue
                saved_out = list(u.w_out)
                u.w_out = [0.0] * net.out_dim
                ablated_mse = self.eval_mse(net, eval_batch)
                u.w_out = saved_out
                if ablated_mse - base_mse <= self.prune_loss_tol:
                    reduced_params = net.parameter_count() - (net.in_dim + 1 + net.out_dim)
                    cand_mdl = self.compute_mdl(ablated_mse, reduced_params, len(eval_batch))
                    if cand_mdl < best_mdl:
                        best_mdl = cand_mdl
                        best_idx = idx

            if best_idx is not None:
                pruned_ids.append(net.units[best_idx].unit_id)
                del net.units[best_idx]
                self.units_pruned += 1
                changed = True

        return pruned_ids

    def snapshot(self) -> Dict[str, Any]:
        return {
            "lambda_param": self.lambda_param,
            "mdl_margin": self.mdl_margin,
            "prune_loss_tol": self.prune_loss_tol,
            "max_units": self.max_units,
            "trial_epochs": self.trial_epochs,
            "births_authorized": self.births_authorized,
            "births_rejected": self.births_rejected,
            "units_pruned": self.units_pruned,
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.lambda_param = float(snap["lambda_param"])
        self.mdl_margin = float(snap["mdl_margin"])
        self.prune_loss_tol = float(snap["prune_loss_tol"])
        self.max_units = int(snap["max_units"])
        self.trial_epochs = int(snap["trial_epochs"])
        self.births_authorized = int(snap["births_authorized"])
        self.births_rejected = int(snap["births_rejected"])
        self.units_pruned = int(snap["units_pruned"])


class CriticGatedNeurogenesis(Order1ModelProtocol):
    """Unified Order-1 neurogenic learner coupling NeuroSeedCore with MDLDevelopmentalCritic."""

    def __init__(
        self,
        in_dim: int = 3,
        out_dim: int = 1,
        init_hidden: int = 1,
        seed: int = 7,
        lr: float = 0.06,
        lambda_param: float = 0.25,
        mdl_margin: float = 1.5,
    ) -> None:
        self._capability = ModelCapability(
            model_id="critic_gated_neurogenesis_b240",
            tier="lightweight",
            metabolic_cost=0.06,
        )
        self.seed_net = NeuroSeedCore(
            in_dim=in_dim,
            out_dim=out_dim,
            init_hidden=init_hidden,
            seed=seed,
            lr=lr,
            age_decay=0.002,
        )
        self.critic = MDLDevelopmentalCritic(
            lambda_param=lambda_param,
            mdl_margin=mdl_margin,
        )
        self.replay_buffer: List[Sample] = []

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def consolidate_mature_units(self) -> int:
        """Freeze currently trained units to protect acquired regime knowledge."""
        count = 0
        for u in self.seed_net.units:
            if not u.frozen:
                u.frozen = True
                count += 1
        return count

    def record_replay(self, samples: Sequence[Sample], max_keep: int = 32) -> None:
        for x, y in samples:
            self.replay_buffer.append((list(x), list(y)))
        if len(self.replay_buffer) > max_keep:
            self.replay_buffer = self.replay_buffer[-max_keep:]

    def snapshot(self) -> Dict[str, Any]:
        return {
            "seed_net": self.seed_net.snapshot(),
            "critic": self.critic.snapshot(),
            "replay_buffer": [(list(x), list(y)) for x, y in self.replay_buffer],
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.seed_net.restore(snap["seed_net"])
        self.critic.restore(snap["critic"])
        self.replay_buffer = [(list(x), list(y)) for x, y in snap["replay_buffer"]]

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        vec = [0.0] * self.seed_net.in_dim
        if context and "x" in context:
            raw = context["x"]
            for i in range(min(self.seed_net.in_dim, len(raw))):
                vec[i] = float(raw[i])
        y_hat, _ = self.seed_net.invoke(vec)
        return ModelOutput(
            payload=(
                f"CRITIC_GATED_NEUROGENESIS[H={self.seed_net.hidden_count}|"
                f"births={self.critic.births_authorized}|pruned={self.critic.units_pruned}|"
                f"y0={y_hat[0]:.4f}]"
            ),
            confidence=0.95,
            latency_ms=0.09,
            metadata={
                "hidden_count": self.seed_net.hidden_count,
                "births_authorized": self.critic.births_authorized,
                "births_rejected": self.critic.births_rejected,
                "units_pruned": self.critic.units_pruned,
                "y_hat": [round(v, 6) for v in y_hat],
            },
        )


def build_glion_critic_gated_neurogenesis(**kwargs: Any) -> GlionShell:
    """Wrap CriticGatedNeurogenesis in the universal outer GlionShell safety membrane."""
    shell = GlionShell(CriticGatedNeurogenesis(**kwargs))
    shell.canonical_name = "Glion[CriticGated-Neurogenesis]"
    return shell


__all__ = [
    "CriticDecision",
    "MDLDevelopmentalCritic",
    "CriticGatedNeurogenesis",
    "build_glion_critic_gated_neurogenesis",
]
