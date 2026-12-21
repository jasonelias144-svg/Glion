"""Fair simple baselines for Honest Crucible v3 (OP-35, CC0-1.0).

Includes vectorized run_batch(obs_batch) strictly verified bit-exact against step-by-step act().
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence, Tuple

import numpy as np

from .environment import CrucibleV3Spec, EpisodeV3Data


def _softmax_1d(z: np.ndarray) -> np.ndarray:
    m = float(np.max(z))
    e = np.exp(z - m)
    return e / float(np.sum(e))


def _softmax_2d(z: np.ndarray) -> np.ndarray:
    m = np.max(z, axis=1, keepdims=True)
    e = np.exp(z - m)
    return e / np.sum(e, axis=1, keepdims=True)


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
    """Symmetric 2-parameter Dual-EMA baseline (polarity EMA + shared channel EMA)."""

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
        n_trials: int = 120,
        search_seed: int = 101,
    ) -> "DualEMAV3Policy":
        rng = np.random.default_rng(search_seed)
        u_joint = spec.utility_matrix_joint()
        best = (0.30, 0.12)

        def evaluate(a_sub: float, a_meta: float) -> float:
            acts = cls(a_sub, a_meta).run_batch(dev_obs)
            return float(np.mean(u_joint[acts, dev_hidden]))

        best_score = evaluate(*best)
        for _ in range(n_trials - 1):
            a_sub = float(rng.uniform(0.05, 0.70))
            a_meta = float(rng.uniform(0.03, 0.35))
            sc = evaluate(a_sub, a_meta)
            if sc > best_score:
                best_score = sc
                best = (a_sub, a_meta)
        return cls(best[0], best[1], dev_updates=n_trials)


@dataclass(frozen=True)
class PerChannelEMAParams:
    alpha_meta: float = 0.12
    alpha_sub: Tuple[float, float, float, float] = (0.28, 0.38, 0.35, 0.16)
    biases: Tuple[float, float, float, float] = (0.0, 0.08, 0.0, 0.12)
    eu_beta: float = 4.0


class PerChannelEMAV3Policy:
    """Fair asymmetric linear rival: per-channel EMA decay rates + per-channel static biases."""

    def __init__(
        self,
        params: PerChannelEMAParams | None = None,
        *,
        spec: CrucibleV3Spec | None = None,
        use_eu_action: bool = False,
        name: str | None = None,
        dev_updates: int = 0,
    ) -> None:
        self.params = params or PerChannelEMAParams()
        self.spec = spec or CrucibleV3Spec()
        self.use_eu_action = bool(use_eu_action)
        self._u_sub = self.spec.utility_matrix_sub()
        self._alphas = np.asarray(self.params.alpha_sub, dtype=np.float64)
        self._biases = np.asarray(self.params.biases, dtype=np.float64)
        self.name = name or (
            "PerChannel-EMA-EU" if self.use_eu_action else "PerChannel-EMA-Argmax"
        )
        self.param_count = 10 if self.use_eu_action else 9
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

        score = self._sub + self._biases
        if self.use_eu_action:
            probs = _softmax_1d(self.params.eu_beta * score)
            return int(np.argmax(self._u_sub @ probs))
        return int(np.argmax(score))

    def run_batch(self, obs_batch: np.ndarray) -> np.ndarray:
        n_ep, n_steps, _ = obs_batch.shape
        meta = np.zeros(n_ep, dtype=np.float64)
        sub = np.zeros((n_ep, 4), dtype=np.float64)
        acts = np.empty((n_ep, n_steps), dtype=np.int64)
        a_m = self.params.alpha_meta
        alphas = self._alphas[None, :]
        biases = self._biases[None, :]
        u_sub_T = self._u_sub.T
        for t in range(n_steps):
            meta = (1.0 - a_m) * meta + a_m * obs_batch[:, t, 4]
            sign = np.where(meta >= 0.0, 1.0, -1.0)[:, None]
            decoded = sign * obs_batch[:, t, :4]
            if t == 0:
                sub = decoded.copy()
            else:
                sub = (1.0 - alphas) * sub + alphas * decoded
            score = sub + biases
            if self.use_eu_action:
                probs = _softmax_2d(self.params.eu_beta * score)
                acts[:, t] = np.argmax(probs @ u_sub_T, axis=1)
            else:
                acts[:, t] = np.argmax(score, axis=1)
        return acts

    @classmethod
    def fit_on_dev(
        cls,
        dev_obs: np.ndarray,
        dev_hidden: np.ndarray,
        spec: CrucibleV3Spec,
        *,
        use_eu_action: bool = False,
        n_trials: int = 120,
        search_seed: int = 101,
    ) -> "PerChannelEMAV3Policy":
        rng = np.random.default_rng(search_seed)
        u_joint = spec.utility_matrix_joint()
        best_params = PerChannelEMAParams()

        def evaluate(cand: PerChannelEMAParams) -> float:
            acts = cls(cand, spec=spec, use_eu_action=use_eu_action).run_batch(dev_obs)
            return float(np.mean(u_joint[acts, dev_hidden]))

        best_score = evaluate(best_params)
        for _ in range(n_trials - 1):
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
                    float(rng.uniform(-0.10, 0.35)),
                    float(rng.uniform(-0.15, 0.20)),
                    float(rng.uniform(-0.10, 0.40)),
                ),
                eu_beta=float(rng.uniform(1.5, 10.0)) if use_eu_action else 4.0,
            )
            sc = evaluate(cand)
            if sc > best_score:
                best_score = sc
                best_params = cand
        return cls(best_params, spec=spec, use_eu_action=use_eu_action, dev_updates=n_trials)


class PerChannelEMAEUV3Policy(PerChannelEMAV3Policy):
    """Convenience alias for PerChannelEMAV3Policy with expected-utility action rule."""

    def __init__(
        self,
        params: PerChannelEMAParams | None = None,
        *,
        spec: CrucibleV3Spec | None = None,
        dev_updates: int = 0,
    ) -> None:
        super().__init__(
            params,
            spec=spec,
            use_eu_action=True,
            name="PerChannel-EMA-EU",
            dev_updates=dev_updates,
        )
