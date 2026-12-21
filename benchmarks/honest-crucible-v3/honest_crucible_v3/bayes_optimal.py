"""Analytically derived Bayes-optimal policy for Honest Crucible v3 (CC0-1.0).

Exact 8-state forward filtering posterior b_t(p, r) = P(s_t = (p, r) | x_{0:t})
with expected-utility maximization a_t* = argmax_a (U_joint @ b_t)[a].
Zero fitted parameters.
"""
from __future__ import annotations

import numpy as np

from .environment import CrucibleV3Spec


class BayesOptimalV3Policy:
    """Exact 8-state HMM Bayes-optimal policy for CrucibleV3Spec."""

    name: str = "Bayes-Optimal-Ceiling"
    param_count: int = 0
    dev_updates: int = 0

    def __init__(self, spec: CrucibleV3Spec | None = None) -> None:
        self.spec = spec or CrucibleV3Spec()
        self._prior = self.spec.prior()
        self._trans = self.spec.transition_matrix()
        self._means = self.spec.emission_means()
        self._inv_2var = 1.0 / (2.0 * (self.spec.sigma ** 2))
        self._u_joint = self.spec.utility_matrix_joint()
        self._belief = self._prior.copy()
        self._started = False

    def reset(self) -> None:
        self._belief = self._prior.copy()
        self._started = False

    def act(self, obs: np.ndarray, step: int) -> int:
        x = np.asarray(obs, dtype=np.float64)
        if not self._started:
            pred = self._prior
            self._started = True
        else:
            pred = self._belief @ self._trans

        diff = x[None, :] - self._means
        log_lik = -self._inv_2var * np.sum(diff * diff, axis=1)

        log_unnorm = np.log(np.maximum(pred, 1e-300)) + log_lik
        log_unnorm -= np.max(log_unnorm)
        post = np.exp(log_unnorm)
        post /= np.sum(post)
        self._belief = post

        expected_u = self._u_joint @ self._belief
        return int(np.argmax(expected_u))
