"""Fair baselines for the Honest Crucible (CC0-1.0).

All baselines observe ONLY the 4D noisy observation vector x_t.
Any tunable parameters are fit strictly on dev seeds (0..99).
"""
from __future__ import annotations

from typing import Sequence

import numpy as np

from .environment import EpisodeData


class RandomPolicy:
    """Uniform random action baseline (0 learned parameters)."""

    name: str = "Baseline-Random"
    param_count: int = 0
    dev_updates: int = 0

    def __init__(self, n_actions: int = 4, policy_seed: int = 0) -> None:
        self.n_actions = n_actions
        self._base_seed = int(policy_seed)
        self._rng = np.random.default_rng(self._base_seed)

    def reset(self, episode_seed: int | None = None) -> None:
        s = self._base_seed if episode_seed is None else (self._base_seed * 1000003 + int(episode_seed))
        self._rng = np.random.default_rng(s & 0xFFFFFFFF)

    def act(self, obs: np.ndarray, step: int) -> int:
        return int(self._rng.integers(0, self.n_actions))


class SingleStepArgmaxPolicy:
    """Stateless 1-step sensor argmax baseline (0 parameters)."""

    name: str = "Baseline-1Step-Argmax"
    param_count: int = 0
    dev_updates: int = 0

    def reset(self) -> None:
        pass

    def act(self, obs: np.ndarray, step: int) -> int:
        return int(np.argmax(obs))


class OneStepEMAFilterPolicy:
    """Simple 1-step causal exponential moving average filter (1 scalar parameter alpha)."""

    name: str = "Baseline-1Step-EMA"
    param_count: int = 1

    def __init__(self, alpha: float = 0.35, dev_updates: int = 0) -> None:
        self.alpha = float(alpha)
        self.dev_updates = int(dev_updates)
        self._state: np.ndarray | None = None

    def reset(self) -> None:
        self._state = None

    def act(self, obs: np.ndarray, step: int) -> int:
        x = np.asarray(obs, dtype=np.float64)
        if self._state is None:
            self._state = x.copy()
        else:
            self._state = (1.0 - self.alpha) * self._state + self.alpha * x
        return int(np.argmax(self._state))

    @classmethod
    def fit_on_dev(cls, dev_episodes: Sequence[EpisodeData]) -> "OneStepEMAFilterPolicy":
        """Grid-search scalar alpha on dev episodes only."""
        grid = np.linspace(0.05, 0.95, 37)
        best_alpha = 0.35
        best_score = -1.0
        for a in grid:
            pol = cls(alpha=float(a), dev_updates=len(grid))
            scores = []
            for ep in dev_episodes:
                pol.reset()
                acts = np.array([pol.act(ep.observations[t], t) for t in range(len(ep.observations))], dtype=np.int64)
                scores.append(float(np.mean(acts == ep._hidden_regimes)))
            mean_s = float(np.mean(scores))
            if mean_s > best_score:
                best_score = mean_s
                best_alpha = float(a)
        return cls(alpha=best_alpha, dev_updates=len(grid))


class LogisticWindowPolicy:
    """Multinomial logistic policy over [x_t, ema(x_{0:t})] (36 parameters).

    Trained with standard Adam on cross-entropy loss over dev episodes (0..99),
    then evaluated strictly frozen on held-out test episodes (1000..1999).
    """

    name: str = "Baseline-Logistic-EMA"
    param_count: int = 4 * 8 + 4  # W (4x8) + b (4) = 36

    def __init__(
        self,
        W: np.ndarray | None = None,
        b: np.ndarray | None = None,
        ema_alpha: float = 0.30,
        dev_updates: int = 0,
    ) -> None:
        self.W = np.zeros((4, 8), dtype=np.float64) if W is None else np.array(W, dtype=np.float64)
        self.b = np.zeros(4, dtype=np.float64) if b is None else np.array(b, dtype=np.float64)
        self.ema_alpha = float(ema_alpha)
        self.dev_updates = int(dev_updates)
        self._ema: np.ndarray | None = None

    def reset(self) -> None:
        self._ema = None

    def act(self, obs: np.ndarray, step: int) -> int:
        x = np.asarray(obs, dtype=np.float64)
        if self._ema is None:
            self._ema = x.copy()
        else:
            self._ema = (1.0 - self.ema_alpha) * self._ema + self.ema_alpha * x
        feat = np.concatenate([x, self._ema])
        logits = self.W @ feat + self.b
        return int(np.argmax(logits))

    @classmethod
    def fit_on_dev(
        cls,
        dev_episodes: Sequence[EpisodeData],
        ema_alpha: float = 0.30,
        steps: int = 200,
        lr: float = 0.08,
        l2: float = 1e-3,
    ) -> "LogisticWindowPolicy":
        """Fit multinomial logistic weights strictly on dev episodes via Adam."""
        xs = []
        ys = []
        for ep in dev_episodes:
            ema = None
            for t in range(len(ep.observations)):
                x = ep.observations[t]
                ema = x.copy() if ema is None else (1.0 - ema_alpha) * ema + ema_alpha * x
                xs.append(np.concatenate([x, ema]))
                ys.append(int(ep._hidden_regimes[t]))
        X = np.asarray(xs, dtype=np.float64)  # (N, 8)
        y = np.asarray(ys, dtype=np.int64)    # (N,)
        N = X.shape[0]
        Y_oh = np.zeros((N, 4), dtype=np.float64)
        Y_oh[np.arange(N), y] = 1.0

        W = np.zeros((4, 8), dtype=np.float64)
        b = np.zeros(4, dtype=np.float64)
        mW = np.zeros_like(W)
        vW = np.zeros_like(W)
        mb = np.zeros_like(b)
        vb = np.zeros_like(b)
        b1, b2, eps = 0.9, 0.999, 1e-8

        for k in range(1, steps + 1):
            logits = X @ W.T + b[None, :]
            logits -= np.max(logits, axis=1, keepdims=True)
            probs = np.exp(logits)
            probs /= np.sum(probs, axis=1, keepdims=True)
            diff = (probs - Y_oh) / N
            gW = diff.T @ X + l2 * W
            gb = np.sum(diff, axis=0)

            mW = b1 * mW + (1.0 - b1) * gW
            vW = b2 * vW + (1.0 - b2) * (gW * gW)
            mb = b1 * mb + (1.0 - b1) * gb
            vb = b2 * vb + (1.0 - b2) * (gb * gb)

            mW_h = mW / (1.0 - b1 ** k)
            vW_h = vW / (1.0 - b2 ** k)
            mb_h = mb / (1.0 - b1 ** k)
            vb_h = vb / (1.0 - b2 ** k)

            W -= lr * mW_h / (np.sqrt(vW_h) + eps)
            b -= lr * mb_h / (np.sqrt(vb_h) + eps)

        return cls(W=W, b=b, ema_alpha=ema_alpha, dev_updates=steps)
