"""Fair simple baselines with matched static readout bias search box for OP-60 (CC0-1.0).

Includes vectorized run_batch(obs_batch) strictly verified bit-exact against step-by-step act().
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np

from .environment import CrucibleV3Spec

# Shared wide static readout bias search box used identically by every bias-equipped
# baseline and every MycoNet variant in OP-60 (b0 anchored at 0.0 by shift-invariance).
BIAS_BOUNDS: Tuple[Tuple[float, float], Tuple[float, float], Tuple[float, float]] = (
    (-0.30, 0.80),  # bias_1 (STORM / BRACE)
    (-0.30, 0.50),  # bias_2 (DRIFT / STEER)
    (-0.30, 1.00),  # bias_3 (LESION / REPAIR)
)


class NaiveInstantV3Policy:
    """Zero-parameter instantaneous sign-decoded argmax baseline."""

    name: str = "Naive-Instant-Argmax"
    param_count: int = 0
    dev_updates: int = 0

    def reset(self) -> None:
        pass

    def act(self, obs: np.ndarray, step: int) -> int:
        x = np.asarray(obs, dtype=np.float64)
        sign = 1.0 if float(x[4]) >= 0.0 else -1.0
        return int(np.argmax(sign * x[:4]))

    def run_batch(self, obs_batch: np.ndarray) -> np.ndarray:
        signs = np.where(obs_batch[:, :, 4] >= 0.0, 1.0, -1.0)[:, :, None]
        return np.argmax(signs * obs_batch[:, :, :4], axis=2).astype(np.int64)


class DualEMAV3Policy:
    """Symmetric 2-parameter Dual-EMA baseline (no static bias; anchor to OP-35)."""

    def __init__(
        self,
        alpha_sub: float = 0.30,
        alpha_meta: float = 0.12,
        *,
        name: str = "Dual-EMA-Symmetric",
        dev_updates: int = 0,
    ) -> None:
        self.alpha_sub = float(alpha_sub)
        self.alpha_meta = float(alpha_meta)
        self.name = name
        self.param_count = 2
        self.dev_updates = int(dev_updates)
        self.reset()

    def reset(self) -> None:
        self._meta = 0.0
        self._sub = np.zeros(4, dtype=np.float64)
        self._started = False

    def act(self, obs: np.ndarray, step: int) -> int:
        x = np.asarray(obs, dtype=np.float64)
        self._meta = (1.0 - self.alpha_meta) * self._meta + self.alpha_meta * float(x[4])
        sign = 1.0 if self._meta >= 0.0 else -1.0
        decoded = sign * x[:4]
        if not self._started:
            self._sub = decoded.copy()
            self._started = True
        else:
            self._sub = (1.0 - self.alpha_sub) * self._sub + self.alpha_sub * decoded
        return int(np.argmax(self._sub))

    def run_batch(self, obs_batch: np.ndarray) -> np.ndarray:
        n_ep, n_steps, _ = obs_batch.shape
        meta = np.zeros(n_ep, dtype=np.float64)
        sub = np.zeros((n_ep, 4), dtype=np.float64)
        acts = np.empty((n_ep, n_steps), dtype=np.int64)
        a_m = self.alpha_meta
        a_s = self.alpha_sub
        for t in range(n_steps):
            meta = (1.0 - a_m) * meta + a_m * obs_batch[:, t, 4]
            sign = np.where(meta >= 0.0, 1.0, -1.0)[:, None]
            decoded = sign * obs_batch[:, t, :4]
            if t == 0:
                sub = decoded.copy()
            else:
                sub = (1.0 - a_s) * sub + a_s * decoded
            acts[:, t] = np.argmax(sub, axis=1)
        return acts

    @classmethod
    def fit_on_dev(
        cls,
        dev_obs: np.ndarray,
        dev_hidden: np.ndarray,
        spec: CrucibleV3Spec,
        *,
        n_trials: int = 240,
        search_seed: int = 101,
    ) -> "DualEMAV3Policy":
        rng = np.random.default_rng(search_seed)
        u_joint = spec.utility_matrix_joint()
        best = (0.30, 0.12)
        n_global = (2 * n_trials) // 3

        def evaluate(a_sub: float, a_meta: float) -> float:
            acts = cls(a_sub, a_meta).run_batch(dev_obs)
            return float(np.mean(u_joint[acts, dev_hidden]))

        best_score = evaluate(*best)
        for trial in range(1, n_trials):
            if trial < n_global:
                a_sub = float(rng.uniform(0.05, 0.70))
                a_meta = float(rng.uniform(0.03, 0.35))
            else:
                a_sub = float(np.clip(best[0] + rng.normal(0.0, 0.06), 0.05, 0.70))
                a_meta = float(np.clip(best[1] + rng.normal(0.0, 0.03), 0.03, 0.35))
            sc = evaluate(a_sub, a_meta)
            if sc > best_score:
                best_score = sc
                best = (a_sub, a_meta)
        return cls(best[0], best[1], dev_updates=n_trials)


class DualEMABiasPolicy:
    """5-parameter Dual-EMA + static per-channel readout bias (shared sub EMA + b1,b2,b3)."""

    def __init__(
        self,
        alpha_sub: float = 0.30,
        alpha_meta: float = 0.12,
        biases: Tuple[float, float, float, float] = (0.0, 0.08, 0.0, 0.25),
        *,
        name: str = "Dual-EMA+Bias",
        dev_updates: int = 0,
    ) -> None:
        self.alpha_sub = float(alpha_sub)
        self.alpha_meta = float(alpha_meta)
        self.biases = tuple(float(b) for b in biases)
        self._biases = np.asarray(self.biases, dtype=np.float64)
        self.name = name
        self.param_count = 5
        self.dev_updates = int(dev_updates)
        self.reset()

    def reset(self) -> None:
        self._meta = 0.0
        self._sub = np.zeros(4, dtype=np.float64)
        self._started = False

    def act(self, obs: np.ndarray, step: int) -> int:
        x = np.asarray(obs, dtype=np.float64)
        self._meta = (1.0 - self.alpha_meta) * self._meta + self.alpha_meta * float(x[4])
        sign = 1.0 if self._meta >= 0.0 else -1.0
        decoded = sign * x[:4]
        if not self._started:
            self._sub = decoded.copy()
            self._started = True
        else:
            self._sub = (1.0 - self.alpha_sub) * self._sub + self.alpha_sub * decoded
        return int(np.argmax(self._sub + self._biases))

    def run_batch(self, obs_batch: np.ndarray) -> np.ndarray:
        n_ep, n_steps, _ = obs_batch.shape
        meta = np.zeros(n_ep, dtype=np.float64)
        sub = np.zeros((n_ep, 4), dtype=np.float64)
        acts = np.empty((n_ep, n_steps), dtype=np.int64)
        a_m = self.alpha_meta
        a_s = self.alpha_sub
        biases = self._biases[None, :]
        for t in range(n_steps):
            meta = (1.0 - a_m) * meta + a_m * obs_batch[:, t, 4]
            sign = np.where(meta >= 0.0, 1.0, -1.0)[:, None]
            decoded = sign * obs_batch[:, t, :4]
            if t == 0:
                sub = decoded.copy()
            else:
                sub = (1.0 - a_s) * sub + a_s * decoded
            acts[:, t] = np.argmax(sub + biases, axis=1)
        return acts

    @classmethod
    def fit_on_dev(
        cls,
        dev_obs: np.ndarray,
        dev_hidden: np.ndarray,
        spec: CrucibleV3Spec,
        *,
        n_trials: int = 240,
        search_seed: int = 101,
    ) -> "DualEMABiasPolicy":
        rng = np.random.default_rng(search_seed)
        u_joint = spec.utility_matrix_joint()
        best_a_sub, best_a_meta = 0.30, 0.12
        best_b = (0.0, 0.08, 0.0, 0.25)
        n_global = (2 * n_trials) // 3
        b1_lo, b1_hi = BIAS_BOUNDS[0]
        b2_lo, b2_hi = BIAS_BOUNDS[1]
        b3_lo, b3_hi = BIAS_BOUNDS[2]

        def evaluate(a_sub: float, a_meta: float, b: Tuple[float, float, float, float]) -> float:
            acts = cls(a_sub, a_meta, b).run_batch(dev_obs)
            return float(np.mean(u_joint[acts, dev_hidden]))

        best_score = evaluate(best_a_sub, best_a_meta, best_b)
        for trial in range(1, n_trials):
            if trial < n_global:
                a_sub = float(rng.uniform(0.05, 0.70))
                a_meta = float(rng.uniform(0.03, 0.35))
                b = (
                    0.0,
                    float(rng.uniform(b1_lo, b1_hi)),
                    float(rng.uniform(b2_lo, b2_hi)),
                    float(rng.uniform(b3_lo, b3_hi)),
                )
            else:
                a_sub = float(np.clip(best_a_sub + rng.normal(0.0, 0.06), 0.05, 0.70))
                a_meta = float(np.clip(best_a_meta + rng.normal(0.0, 0.03), 0.03, 0.35))
                b = (
                    0.0,
                    float(np.clip(best_b[1] + rng.normal(0.0, 0.08), b1_lo, b1_hi)),
                    float(np.clip(best_b[2] + rng.normal(0.0, 0.06), b2_lo, b2_hi)),
                    float(np.clip(best_b[3] + rng.normal(0.0, 0.10), b3_lo, b3_hi)),
                )
            sc = evaluate(a_sub, a_meta, b)
            if sc > best_score:
                best_score = sc
                best_a_sub, best_a_meta, best_b = a_sub, a_meta, b
        return cls(best_a_sub, best_a_meta, best_b, dev_updates=n_trials)


@dataclass(frozen=True)
class PerChannelEMAParams:
    alpha_meta: float = 0.12
    alpha_sub: Tuple[float, float, float, float] = (0.28, 0.38, 0.35, 0.16)
    biases: Tuple[float, float, float, float] = (0.0, 0.08, 0.0, 0.25)


class PerChannelEMABiasPolicy:
    """8-parameter asymmetric linear rival: per-channel EMA decay rates + wide static biases."""

    def __init__(
        self,
        params: PerChannelEMAParams | None = None,
        *,
        spec: CrucibleV3Spec | None = None,
        name: str = "PerChannel-EMA+Bias",
        dev_updates: int = 0,
    ) -> None:
        self.params = params or PerChannelEMAParams()
        self.spec = spec or CrucibleV3Spec()
        self._alphas = np.asarray(self.params.alpha_sub, dtype=np.float64)
        self._biases = np.asarray(self.params.biases, dtype=np.float64)
        self.name = name
        self.param_count = 8
        self.dev_updates = int(dev_updates)
        self.reset()

    def reset(self) -> None:
        self._meta = 0.0
        self._sub = np.zeros(4, dtype=np.float64)
        self._started = False

    def act(self, obs: np.ndarray, step: int) -> int:
        x = np.asarray(obs, dtype=np.float64)
        self._meta = (1.0 - self.params.alpha_meta) * self._meta + self.params.alpha_meta * float(x[4])
        sign = 1.0 if self._meta >= 0.0 else -1.0
        decoded = sign * x[:4]
        if not self._started:
            self._sub = decoded.copy()
            self._started = True
        else:
            self._sub = (1.0 - self._alphas) * self._sub + self._alphas * decoded
        return int(np.argmax(self._sub + self._biases))

    def run_batch(self, obs_batch: np.ndarray) -> np.ndarray:
        n_ep, n_steps, _ = obs_batch.shape
        meta = np.zeros(n_ep, dtype=np.float64)
        sub = np.zeros((n_ep, 4), dtype=np.float64)
        acts = np.empty((n_ep, n_steps), dtype=np.int64)
        a_m = self.params.alpha_meta
        alphas = self._alphas[None, :]
        biases = self._biases[None, :]
        for t in range(n_steps):
            meta = (1.0 - a_m) * meta + a_m * obs_batch[:, t, 4]
            sign = np.where(meta >= 0.0, 1.0, -1.0)[:, None]
            decoded = sign * obs_batch[:, t, :4]
            if t == 0:
                sub = decoded.copy()
            else:
                sub = (1.0 - alphas) * sub + alphas * decoded
            acts[:, t] = np.argmax(sub + biases, axis=1)
        return acts

    @classmethod
    def fit_on_dev(
        cls,
        dev_obs: np.ndarray,
        dev_hidden: np.ndarray,
        spec: CrucibleV3Spec,
        *,
        n_trials: int = 240,
        search_seed: int = 101,
    ) -> "PerChannelEMABiasPolicy":
        rng = np.random.default_rng(search_seed)
        u_joint = spec.utility_matrix_joint()
        best_params = PerChannelEMAParams()
        n_global = (2 * n_trials) // 3
        b1_lo, b1_hi = BIAS_BOUNDS[0]
        b2_lo, b2_hi = BIAS_BOUNDS[1]
        b3_lo, b3_hi = BIAS_BOUNDS[2]

        def evaluate(cand: PerChannelEMAParams) -> float:
            acts = cls(cand, spec=spec).run_batch(dev_obs)
            return float(np.mean(u_joint[acts, dev_hidden]))

        best_score = evaluate(best_params)
        for trial in range(1, n_trials):
            if trial < n_global:
                cand = PerChannelEMAParams(
                    alpha_meta=float(rng.uniform(0.03, 0.30)),
                    alpha_sub=(
                        float(rng.uniform(0.06, 0.65)),
                        float(rng.uniform(0.06, 0.65)),
                        float(rng.uniform(0.06, 0.65)),
                        float(rng.uniform(0.04, 0.55)),
                    ),
                    biases=(
                        0.0,
                        float(rng.uniform(b1_lo, b1_hi)),
                        float(rng.uniform(b2_lo, b2_hi)),
                        float(rng.uniform(b3_lo, b3_hi)),
                    ),
                )
            else:
                bp = best_params
                cand = PerChannelEMAParams(
                    alpha_meta=float(np.clip(bp.alpha_meta + rng.normal(0.0, 0.03), 0.03, 0.30)),
                    alpha_sub=(
                        float(np.clip(bp.alpha_sub[0] + rng.normal(0.0, 0.06), 0.06, 0.65)),
                        float(np.clip(bp.alpha_sub[1] + rng.normal(0.0, 0.06), 0.06, 0.65)),
                        float(np.clip(bp.alpha_sub[2] + rng.normal(0.0, 0.06), 0.06, 0.65)),
                        float(np.clip(bp.alpha_sub[3] + rng.normal(0.0, 0.05), 0.04, 0.55)),
                    ),
                    biases=(
                        0.0,
                        float(np.clip(bp.biases[1] + rng.normal(0.0, 0.08), b1_lo, b1_hi)),
                        float(np.clip(bp.biases[2] + rng.normal(0.0, 0.06), b2_lo, b2_hi)),
                        float(np.clip(bp.biases[3] + rng.normal(0.0, 0.10), b3_lo, b3_hi)),
                    ),
                )
            sc = evaluate(cand)
            if sc > best_score:
                best_score = sc
                best_params = cand
        return cls(best_params, spec=spec, dev_updates=n_trials)
