"""Analytically derived Bayes-optimal HMM policy (CC0-1.0).

Zero fitted parameters: computes the exact filtering posterior
    b_t(r) = P(s_t = r | x_{0:t})
from the known CrucibleSpec (pi_0, A, mu, sigma) and chooses
    a_t* = argmax_a sum_r b_t(r) U(a, r).
"""
from __future__ import annotations

import numpy as np

from .environment import CrucibleSpec


class BayesOptimalPolicy:
    """Exact forward-filtering Bayes-optimal policy for CrucibleSpec."""

    name: str = "Bayes-Optimal-Ceiling"
    param_count: int = 0
    dev_updates: int = 0

    def __init__(self, spec: CrucibleSpec | None = None) -> None:
        self.spec = spec or CrucibleSpec()
        self._prior = self.spec.prior()
        self._trans = self.spec.transition_matrix()
        self._means = self.spec.emission_means()
        self._inv_2var = 1.0 / (2.0 * (self.spec.sigma ** 2))
        self._utility = self.spec.utility_matrix()
        self._belief = self._prior.copy()
        self._started = False

    def reset(self) -> None:
        self._belief = self._prior.copy()
        self._started = False

    def act(self, obs: np.ndarray, step: int) -> int:
        x = np.asarray(obs, dtype=np.float64)
        # Predict step: b_hat_t = b_{t-1} @ A  (or pi_0 at t = 0)
        if not self._started:
            pred = self._prior
            self._started = True
        else:
            pred = self._belief @ self._trans

        # Gaussian log-likelihood up to additive constant independent of regime r:
        # log p(x_t | s_t = r) = -||x_t - mu_r||^2 / (2 * sigma^2) + const
        diff = x[None, :] - self._means
        log_lik = -self._inv_2var * np.sum(diff * diff, axis=1)

        # Log-space posterior normalization (log-sum-exp)
        log_unnorm = np.log(np.maximum(pred, 1e-300)) + log_lik
        log_unnorm -= np.max(log_unnorm)
        post = np.exp(log_unnorm)
        post /= np.sum(post)
        self._belief = post

        # Expected utility maximization: a* = argmax_a (U @ b_t)[a]
        expected_u = self._utility @ self._belief
        return int(np.argmax(expected_u))
