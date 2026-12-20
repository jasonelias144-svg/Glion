"""Hidden-regime Crucible environment (CC0-1.0).

Contenders receive ONLY noisy 4D sensor observations (harvest, storm, reversal,
lesion). The true regime is never passed to any contender.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np

REGIME_NAMES: Tuple[str, ...] = (
    "EQUILIBRIUM_HARVEST",
    "ADVERSARIAL_STORM",
    "POLARITY_REVERSAL",
    "LESION_CONSOLIDATION",
)

ACTION_NAMES: Tuple[str, ...] = (
    "HARVEST",
    "SHIELD_PRIME",
    "SHUTTLE_REVERSE",
    "REPAIR_CONSOLIDATE",
)


@dataclass(frozen=True)
class CrucibleSpec:
    """Exact generative parameters of the Hidden-Regime Crucible HMM."""

    n_regimes: int = 4
    n_actions: int = 4
    n_steps: int = 120
    p_stay: float = 0.88
    mu_low: float = 0.20
    mu_high: float = 0.80
    sigma: float = 0.42

    def prior(self) -> np.ndarray:
        """Uniform initial regime distribution pi_0."""
        return np.full(self.n_regimes, 1.0 / self.n_regimes, dtype=np.float64)

    def transition_matrix(self) -> np.ndarray:
        """Markov transition matrix A where A[i, j] = P(s_t = j | s_{t-1} = i)."""
        p_switch = (1.0 - self.p_stay) / (self.n_regimes - 1)
        mat = np.full((self.n_regimes, self.n_regimes), p_switch, dtype=np.float64)
        np.fill_diagonal(mat, self.p_stay)
        return mat

    def emission_means(self) -> np.ndarray:
        """Emission mean matrix M of shape (n_regimes, 4)."""
        means = np.full((self.n_regimes, self.n_regimes), self.mu_low, dtype=np.float64)
        np.fill_diagonal(means, self.mu_high)
        return means

    def utility_matrix(self) -> np.ndarray:
        """Utility U[a, r] = 1.0 if action a matches regime r, else 0.0."""
        return np.eye(self.n_actions, self.n_regimes, dtype=np.float64)


@dataclass(frozen=True)
class EpisodeData:
    """Pre-generated episode separating hidden regimes from public observations."""

    seed: int
    observations: np.ndarray  # shape (T, 4), float64 — visible to contenders
    _hidden_regimes: np.ndarray  # shape (T,), int64 — NEVER passed to contenders


def generate_episode(seed: int, spec: CrucibleSpec | None = None) -> EpisodeData:
    """Deterministically generate one hidden-regime episode from a seed."""
    cfg = spec or CrucibleSpec()
    rng = np.random.default_rng(int(seed))
    prior = cfg.prior()
    trans = cfg.transition_matrix()
    means = cfg.emission_means()

    regimes = np.empty(cfg.n_steps, dtype=np.int64)
    obs = np.empty((cfg.n_steps, cfg.n_regimes), dtype=np.float64)

    regimes[0] = int(rng.choice(cfg.n_regimes, p=prior))
    obs[0] = means[regimes[0]] + rng.normal(0.0, cfg.sigma, size=cfg.n_regimes)

    for t in range(1, cfg.n_steps):
        regimes[t] = int(rng.choice(cfg.n_regimes, p=trans[regimes[t - 1]]))
        obs[t] = means[regimes[t]] + rng.normal(0.0, cfg.sigma, size=cfg.n_regimes)

    # Make arrays read-only so no contender can mutate shared episode buffers.
    obs.setflags(write=False)
    regimes.setflags(write=False)
    return EpisodeData(seed=int(seed), observations=obs, _hidden_regimes=regimes)


def score_actions(
    actions: np.ndarray,
    episode: EpisodeData,
    spec: CrucibleSpec | None = None,
) -> float:
    """Compute mean step utility of an action trajectory against hidden regimes."""
    cfg = spec or CrucibleSpec()
    u_mat = cfg.utility_matrix()
    acts = np.asarray(actions, dtype=np.int64)
    if acts.shape != (cfg.n_steps,):
        raise ValueError(f"Expected actions shape {(cfg.n_steps,)}, got {acts.shape}")
    if np.any((acts < 0) | (acts >= cfg.n_actions)):
        raise ValueError("Action index out of bounds [0, n_actions)")
    step_utilities = u_mat[acts, episode._hidden_regimes]
    return float(np.mean(step_utilities))
