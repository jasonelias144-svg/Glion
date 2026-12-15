"""Brick 238 (Glion v8.0.0 Opener / Suite 255) — NeuroSeed-Core.

First Brick of the Glion v8.0 Neurogenesis Arc, harvesting verified pure-Python
mechanisms from the NeuroMod forensic audit (v23/v27) while closing the exact
structural gaps documented in NM-442, NM-450, NM-463, NM-548, NM-549, and
NM-KNOW-000066 / 000089 / 000135:

  1. Unified Stateful Developmental Lifecycle (`invoke`, `observe_feedback`,
     `begin_episode`, `end_episode`, `snapshot`, `restore`, `fork`):
     Owns all mutable state—weights, biases, per-parameter Adam moments (m, v),
     unit age/plasticity/freeze flags, lineage IDs, step counter, operational
     mode, and deterministic RNG state—so training continuation after
     `snapshot -> restore` has exact 0.0 divergence vs. an uninterrupted twin.
  2. Exact Zero-Perturbation Unit Mitosis & Controlled Symmetry-Breaking:
     Splitting unit j into daughters (j_a, j_b) with v_a = v_b = v_j / 2 gives
     exact 0.0 output drift at epsilon=0.0, and O(epsilon^2) bounded drift with
     oppositely perturbed incoming directions (+/- epsilon * delta) so daughters
     immediately break symmetry and differentiate under backprop.
  3. Optimizer Moment Continuity Across Growth:
     Untouched units retain exact Adam (m, v) moments across mitosis; daughter
     units inherit scaled moments (m_out/2, v_out/4) rather than zeroing the
     entire optimizer state (fixing NeuroMod v27 NM-549).
  4. Consumed Age, Plasticity & Freeze Semantics:
     Effective per-unit learning rate is gated by `0.0` when frozen else
     `plasticity / (1.0 + age_decay * age)` (fixing NeuroMod v23 NM-442 where
     plasticity flags were computed but never consumed by any learning rule).
  5. Wrapped in the universal outer `GlionShell` safety membrane
     (`Glion[NeuroSeed-Core]`), pure Python 3 standard library (`dependencies = []`).
"""

from __future__ import annotations

import copy
import math
import random
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

from fractal_chem.order1_interface import (
    ModelCapability,
    ModelOutput,
    Order1ModelProtocol,
)
from sim_env.recursive_organism_composition import GlionShell


def _dot(a: Sequence[float], b: Sequence[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def _adam_step_scalar(
    param: float,
    grad: float,
    m: float,
    v: float,
    lr: float,
    step: int,
    beta1: float = 0.9,
    beta2: float = 0.999,
    eps: float = 1e-8,
) -> Tuple[float, float, float]:
    m_new = beta1 * m + (1.0 - beta1) * grad
    v_new = beta2 * v + (1.0 - beta2) * (grad * grad)
    m_hat = m_new / (1.0 - beta1 ** step)
    v_hat = v_new / (1.0 - beta2 ** step)
    p_new = param - lr * m_hat / (math.sqrt(v_hat) + eps)
    return p_new, m_new, v_new


@dataclass
class NeuroUnit:
    """Single developmental hidden tanh unit with owned weights, moments & plasticity."""

    unit_id: int
    w_in: List[float]
    b_in: float
    w_out: List[float]
    m_in: List[float]
    v_in: List[float]
    m_b: float = 0.0
    v_b: float = 0.0
    m_out: List[float] = field(default_factory=list)
    v_out: List[float] = field(default_factory=list)
    age: int = 0
    plasticity: float = 1.0
    frozen: bool = False
    parent_id: Optional[int] = None
    birth_step: int = 0

    def effective_plasticity(self, age_decay: float = 0.02) -> float:
        if self.frozen:
            return 0.0
        return self.plasticity / (1.0 + age_decay * float(self.age))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "unit_id": self.unit_id,
            "w_in": list(self.w_in),
            "b_in": self.b_in,
            "w_out": list(self.w_out),
            "m_in": list(self.m_in),
            "v_in": list(self.v_in),
            "m_b": self.m_b,
            "v_b": self.v_b,
            "m_out": list(self.m_out),
            "v_out": list(self.v_out),
            "age": self.age,
            "plasticity": self.plasticity,
            "frozen": self.frozen,
            "parent_id": self.parent_id,
            "birth_step": self.birth_step,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "NeuroUnit":
        return cls(
            unit_id=int(data["unit_id"]),
            w_in=[float(x) for x in data["w_in"]],
            b_in=float(data["b_in"]),
            w_out=[float(x) for x in data["w_out"]],
            m_in=[float(x) for x in data["m_in"]],
            v_in=[float(x) for x in data["v_in"]],
            m_b=float(data["m_b"]),
            v_b=float(data["v_b"]),
            m_out=[float(x) for x in data["m_out"]],
            v_out=[float(x) for x in data["v_out"]],
            age=int(data["age"]),
            plasticity=float(data["plasticity"]),
            frozen=bool(data["frozen"]),
            parent_id=None if data["parent_id"] is None else int(data["parent_id"]),
            birth_step=int(data["birth_step"]),
        )


class NeuroSeedCore(Order1ModelProtocol):
    """Stateful developmental neural seed with exact mitosis and full snapshot continuation."""

    def __init__(
        self,
        in_dim: int = 2,
        out_dim: int = 1,
        init_hidden: int = 1,
        seed: int = 7,
        lr: float = 0.05,
        age_decay: float = 0.01,
        operational_mode: str = "live",
    ) -> None:
        self._capability = ModelCapability(
            model_id="neuroseed_core_b238",
            tier="lightweight",
            metabolic_cost=0.05,
        )
        self.in_dim = int(in_dim)
        self.out_dim = int(out_dim)
        self.lr = float(lr)
        self.age_decay = float(age_decay)
        self.operational_mode = str(operational_mode)
        self.rng = random.Random(seed)
        self.step_count: int = 0
        self.episode_id: int = 0
        self.in_episode: bool = False
        self.next_unit_id: int = 0
        self.mitosis_count: int = 0
        self.last_loss: float = 0.0
        self.b_out: List[float] = [0.0 for _ in range(self.out_dim)]
        self.m_bout: List[float] = [0.0 for _ in range(self.out_dim)]
        self.v_bout: List[float] = [0.0 for _ in range(self.out_dim)]
        self.units: List[NeuroUnit] = []
        for _ in range(max(1, int(init_hidden))):
            self.units.append(self._spawn_initial_unit())

    def _spawn_initial_unit(self) -> NeuroUnit:
        uid = self.next_unit_id
        self.next_unit_id += 1
        scale_in = 1.0 / math.sqrt(max(1, self.in_dim))
        w_in = [self.rng.uniform(-scale_in, scale_in) for _ in range(self.in_dim)]
        b_in = self.rng.uniform(-0.1, 0.1)
        w_out = [self.rng.uniform(-0.4, 0.4) for _ in range(self.out_dim)]
        return NeuroUnit(
            unit_id=uid,
            w_in=w_in,
            b_in=b_in,
            w_out=w_out,
            m_in=[0.0] * self.in_dim,
            v_in=[0.0] * self.in_dim,
            m_b=0.0,
            v_b=0.0,
            m_out=[0.0] * self.out_dim,
            v_out=[0.0] * self.out_dim,
            age=0,
            plasticity=1.0,
            frozen=False,
            parent_id=None,
            birth_step=self.step_count,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    @property
    def hidden_count(self) -> int:
        return len(self.units)

    def parameter_count(self) -> int:
        return self.out_dim + sum(self.in_dim + 1 + self.out_dim for _ in self.units)

    def begin_episode(self) -> int:
        self.episode_id += 1
        self.in_episode = True
        return self.episode_id

    def end_episode(self) -> None:
        self.in_episode = False

    def invoke(self, x: Sequence[float]) -> Tuple[List[float], List[float]]:
        """Pure forward pass: returns (y_hat, hidden_activations)."""
        if len(x) != self.in_dim:
            raise ValueError(f"Expected input dim {self.in_dim}, got {len(x)}")
        h_acts: List[float] = []
        for u in self.units:
            z = _dot(u.w_in, x) + u.b_in
            h_acts.append(math.tanh(z))
        y_hat = list(self.b_out)
        for u, h in zip(self.units, h_acts):
            for k in range(self.out_dim):
                y_hat[k] += u.w_out[k] * h
        return y_hat, h_acts

    def observe_feedback(
        self,
        x: Sequence[float],
        target: Sequence[float],
        lr: Optional[float] = None,
    ) -> float:
        """Exact analytical backprop + Adam with per-unit consumed age/plasticity/freeze."""
        if len(target) != self.out_dim:
            raise ValueError(f"Expected target dim {self.out_dim}, got {len(target)}")
        y_hat, h_acts = self.invoke(x)
        errs = [y_hat[k] - float(target[k]) for k in range(self.out_dim)]
        loss = 0.5 * sum(e * e for e in errs) / float(self.out_dim)

        self.step_count += 1
        t = self.step_count
        base_lr = self.lr if lr is None else float(lr)

        # Update output biases
        for k in range(self.out_dim):
            g_bo = errs[k] / float(self.out_dim)
            self.b_out[k], self.m_bout[k], self.v_bout[k] = _adam_step_scalar(
                self.b_out[k], g_bo, self.m_bout[k], self.v_bout[k], base_lr, t
            )

        # Update each hidden unit gated by its consumed effective plasticity
        for u, h in zip(self.units, h_acts):
            eff_p = u.effective_plasticity(self.age_decay)
            if eff_p > 0.0:
                u_lr = base_lr * eff_p
                # Backprop error to hidden pre-activation
                dh = 0.0
                for k in range(self.out_dim):
                    dh += (errs[k] / float(self.out_dim)) * u.w_out[k]
                dz = dh * (1.0 - h * h)

                # Update outgoing weights
                for k in range(self.out_dim):
                    g_out = (errs[k] / float(self.out_dim)) * h
                    u.w_out[k], u.m_out[k], u.v_out[k] = _adam_step_scalar(
                        u.w_out[k], g_out, u.m_out[k], u.v_out[k], u_lr, t
                    )

                # Update incoming weights and bias
                for i in range(self.in_dim):
                    g_in = dz * float(x[i])
                    u.w_in[i], u.m_in[i], u.v_in[i] = _adam_step_scalar(
                        u.w_in[i], g_in, u.m_in[i], u.v_in[i], u_lr, t
                    )
                u.b_in, u.m_b, u.v_b = _adam_step_scalar(
                    u.b_in, dz, u.m_b, u.v_b, u_lr, t
                )
            u.age += 1

        self.last_loss = loss
        return loss

    def mitosis(
        self,
        unit_index: int,
        epsilon: float = 0.0,
        preserve_moments: bool = True,
    ) -> Tuple[int, int]:
        """Split hidden unit at `unit_index` into two daughter units.

        At epsilon=0.0: exact function preservation (0.0 output drift).
        At epsilon>0.0: opposite unit-norm incoming perturbations (+/- epsilon * delta)
        give O(epsilon^2) initial drift while breaking symmetry for differentiation.
        """
        if not (0 <= unit_index < len(self.units)):
            raise IndexError(f"unit_index {unit_index} out of range for {len(self.units)} units")

        parent = self.units[unit_index]
        id_a = self.next_unit_id
        id_b = self.next_unit_id + 1
        self.next_unit_id += 2

        if epsilon > 0.0:
            raw = [self.rng.gauss(0.0, 1.0) for _ in range(self.in_dim)]
            norm = math.sqrt(sum(v * v for v in raw))
            if norm < 1e-12:
                delta = [1.0] + [0.0] * (self.in_dim - 1)
            else:
                delta = [v / norm for v in raw]
            w_in_a = [w + epsilon * d for w, d in zip(parent.w_in, delta)]
            w_in_b = [w - epsilon * d for w, d in zip(parent.w_in, delta)]
        else:
            w_in_a = list(parent.w_in)
            w_in_b = list(parent.w_in)

        half_out = [0.5 * w for w in parent.w_out]

        if preserve_moments:
            m_in_copy = list(parent.m_in)
            v_in_copy = list(parent.v_in)
            m_b_copy = parent.m_b
            v_b_copy = parent.v_b
            # Outgoing weights halved -> scale first moment by 1/2, second moment by 1/4
            m_out_scaled = [0.5 * m for m in parent.m_out]
            v_out_scaled = [0.25 * v for v in parent.v_out]
        else:
            m_in_copy = [0.0] * self.in_dim
            v_in_copy = [0.0] * self.in_dim
            m_b_copy = 0.0
            v_b_copy = 0.0
            m_out_scaled = [0.0] * self.out_dim
            v_out_scaled = [0.0] * self.out_dim
            # Legacy NeuroMod v27 behavior: zero moments of all untouched units too
            for idx, u in enumerate(self.units):
                if idx != unit_index:
                    u.m_in = [0.0] * self.in_dim
                    u.v_in = [0.0] * self.in_dim
                    u.m_b = 0.0
                    u.v_b = 0.0
                    u.m_out = [0.0] * self.out_dim
                    u.v_out = [0.0] * self.out_dim
            self.m_bout = [0.0] * self.out_dim
            self.v_bout = [0.0] * self.out_dim

        # Daughters are born young and unfrozen even if parent was frozen/aged (NM-442)
        daughter_a = NeuroUnit(
            unit_id=id_a,
            w_in=w_in_a,
            b_in=parent.b_in,
            w_out=list(half_out),
            m_in=list(m_in_copy),
            v_in=list(v_in_copy),
            m_b=m_b_copy,
            v_b=v_b_copy,
            m_out=list(m_out_scaled),
            v_out=list(v_out_scaled),
            age=0,
            plasticity=1.0,
            frozen=False,
            parent_id=parent.unit_id,
            birth_step=self.step_count,
        )
        daughter_b = NeuroUnit(
            unit_id=id_b,
            w_in=w_in_b,
            b_in=parent.b_in,
            w_out=list(half_out),
            m_in=list(m_in_copy),
            v_in=list(v_in_copy),
            m_b=m_b_copy,
            v_b=v_b_copy,
            m_out=list(m_out_scaled),
            v_out=list(v_out_scaled),
            age=0,
            plasticity=1.0,
            frozen=False,
            parent_id=parent.unit_id,
            birth_step=self.step_count,
        )

        self.units[unit_index : unit_index + 1] = [daughter_a, daughter_b]
        self.mitosis_count += 1
        return (id_a, id_b)

    def snapshot(self) -> Dict[str, Any]:
        """Complete training-continuation snapshot (weights, Adam moments, RNG, mode, lineage)."""
        return {
            "in_dim": self.in_dim,
            "out_dim": self.out_dim,
            "lr": self.lr,
            "age_decay": self.age_decay,
            "operational_mode": self.operational_mode,
            "step_count": self.step_count,
            "episode_id": self.episode_id,
            "in_episode": self.in_episode,
            "next_unit_id": self.next_unit_id,
            "mitosis_count": self.mitosis_count,
            "last_loss": self.last_loss,
            "b_out": list(self.b_out),
            "m_bout": list(self.m_bout),
            "v_bout": list(self.v_bout),
            "units": [u.to_dict() for u in self.units],
            "rng_state": copy.deepcopy(self.rng.getstate()),
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        """Restore exact training-continuation state from a snapshot."""
        self.in_dim = int(snap["in_dim"])
        self.out_dim = int(snap["out_dim"])
        self.lr = float(snap["lr"])
        self.age_decay = float(snap["age_decay"])
        self.operational_mode = str(snap["operational_mode"])
        self.step_count = int(snap["step_count"])
        self.episode_id = int(snap["episode_id"])
        self.in_episode = bool(snap["in_episode"])
        self.next_unit_id = int(snap["next_unit_id"])
        self.mitosis_count = int(snap["mitosis_count"])
        self.last_loss = float(snap["last_loss"])
        self.b_out = [float(x) for x in snap["b_out"]]
        self.m_bout = [float(x) for x in snap["m_bout"]]
        self.v_bout = [float(x) for x in snap["v_bout"]]
        self.units = [NeuroUnit.from_dict(u) for u in snap["units"]]
        self.rng.setstate(copy.deepcopy(snap["rng_state"]))

    def fork(self, mode: str = "eval_fork") -> "NeuroSeedCore":
        """Create an isolated deep-cloned evaluation fork without mutating the parent."""
        clone = NeuroSeedCore(
            in_dim=self.in_dim,
            out_dim=self.out_dim,
            init_hidden=1,
            seed=0,
            lr=self.lr,
            age_decay=self.age_decay,
            operational_mode=mode,
        )
        snap = self.snapshot()
        snap["operational_mode"] = str(mode)
        clone.restore(snap)
        return clone

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        vec = [0.0] * self.in_dim
        if context and "x" in context:
            raw = context["x"]
            for i in range(min(self.in_dim, len(raw))):
                vec[i] = float(raw[i])
        y_hat, _ = self.invoke(vec)
        return ModelOutput(
            payload=(
                f"NEUROSEED_CORE[H={self.hidden_count}|params={self.parameter_count()}|"
                f"mitoses={self.mitosis_count}|step={self.step_count}|mode={self.operational_mode}|"
                f"y0={y_hat[0]:.4f}]"
            ),
            confidence=0.95,
            latency_ms=0.08,
            metadata={
                "hidden_count": self.hidden_count,
                "parameter_count": self.parameter_count(),
                "mitosis_count": self.mitosis_count,
                "step_count": self.step_count,
                "operational_mode": self.operational_mode,
                "y_hat": [round(v, 6) for v in y_hat],
            },
        )


def build_glion_neuroseed_core(**kwargs: Any) -> GlionShell:
    """Wrap NeuroSeedCore in the universal outer GlionShell safety membrane."""
    shell = GlionShell(NeuroSeedCore(**kwargs))
    shell.canonical_name = "Glion[NeuroSeed-Core]"
    return shell


__all__ = [
    "NeuroUnit",
    "NeuroSeedCore",
    "build_glion_neuroseed_core",
]
