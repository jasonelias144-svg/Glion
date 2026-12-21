"""Honest Crucible v3 (OP-35): Asymmetric Multi-Timescale HMM Environment (CC0-1.0).

Designed specifically to give all three named-signal parts of MycoNet genuine
asymmetric, multi-timescale structure to act on:
  1. Bidirectional Cytoplasmic Shuttle (slow meta-polarity p_t in {+1, -1}):
     - Slowest timescale: p_stay_meta = 0.965 (mean dwell ~28.6 steps).
     - Flips the sign of all four regime sensors x[0..3] and polarity cue x[4].
  2. Epigenetic Priming (channel 1: ADVERSARIAL_STORM):
     - Fast-clustering hazard: shorter dwell (p_stay = 0.72) with elevated
       recurrence from SHIFT (0.16) and HARVEST (0.06), weaker SNR (amp = 0.62),
       and high penalty for unsafe HARVEST during STORM (U[0, 1] = 0.00).
  3. Ashby Ultrastable Reorganization (channel 3: LESION_CONSOLIDATION):
     - Sticky, slow-recovery chronic crisis: longest sub-regime dwell
       (p_stay = 0.93, mean dwell ~14.3 steps), weakest instantaneous SNR
       (amp = 0.56), and highest penalty for inaction (U[0, 3] = 0.00,
       U[3, 3] = 1.00, while HARVEST on HARVEST = 0.85).

Contenders observe ONLY the 5D noisy vector x_t = M[s_t] + N(0, sigma^2 I).
Hidden states (p_t, r_t) are NEVER passed to any contender.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np

SUB_REGIME_NAMES: Tuple[str, ...] = (
    "EQUILIBRIUM_HARVEST",
    "ADVERSARIAL_STORM",
    "POLARITY_SHIFT",
    "LESION_CONSOLIDATION",
)

ACTION_NAMES: Tuple[str, ...] = (
    "HARVEST",
    "SHIELD_PRIME",
    "SHUTTLE_REBALANCE",
    "REPAIR_CONSOLIDATE",
)


@dataclass(frozen=True)
class CrucibleV3Spec:
    """Exact generative parameters of the Asymmetric Multi-Timescale Crucible v3 HMM."""

    n_meta: int = 2
    n_sub: int = 4
    n_actions: int = 4
    n_obs: int = 5
    n_steps: int = 180
    p_stay_meta: float = 0.965
    # Per-channel sensor amplitudes (asymmetric SNR: HARVEST > SHIFT > STORM > LESION)
    channel_amps: Tuple[float, float, float, float] = (0.82, 0.62, 0.74, 0.56)
    polarity_cue_amp: float = 0.45
    sigma: float = 0.48
    # Optional flags for negative controls
    symmetric_sub_control: bool = False
    zero_signal_control: bool = False

    @property
    def n_states(self) -> int:
        return self.n_meta * self.n_sub  # 8 joint states: s = p * 4 + r

    def prior(self) -> np.ndarray:
        """Stationary-like uniform prior over the 8 joint states."""
        return np.full(self.n_states, 1.0 / self.n_states, dtype=np.float64)

    def sub_transition_matrix(self) -> np.ndarray:
        """4x4 sub-regime transition matrix A_sub[i, j] = P(r_{t+1}=j | r_t=i)."""
        if self.symmetric_sub_control:
            p_stay = 0.85
            p_sw = (1.0 - p_stay) / (self.n_sub - 1)
            a_sub = np.full((self.n_sub, self.n_sub), p_sw, dtype=np.float64)
            np.fill_diagonal(a_sub, p_stay)
            return a_sub

        # Asymmetric multi-timescale sub-regime transitions:
        # Row 0 (HARVEST): persistent baseline (0.86)
        # Row 1 (STORM):   bursty hazard (0.72), frequently rebounds via SHIFT (0.14)
        # Row 2 (SHIFT):   bridge state (0.74), feeds STORM (0.14) and LESION (0.06)
        # Row 3 (LESION):  sticky chronic crisis (0.93), slow recovery
        a_sub = np.array(
            [
                [0.86, 0.06, 0.05, 0.03],  # HARVEST
                [0.10, 0.72, 0.14, 0.04],  # STORM (bursty, clusters with SHIFT)
                [0.06, 0.14, 0.74, 0.06],  # SHIFT (bridge)
                [0.02, 0.02, 0.03, 0.93],  # LESION (sticky chronic crisis)
            ],
            dtype=np.float64,
        )
        return a_sub

    def transition_matrix(self) -> np.ndarray:
        """Joint 8x8 Markov transition matrix A = kron(A_meta, A_sub)."""
        a_meta = np.array(
            [
                [self.p_stay_meta, 1.0 - self.p_stay_meta],
                [1.0 - self.p_stay_meta, self.p_stay_meta],
            ],
            dtype=np.float64,
        )
        return np.kron(a_meta, self.sub_transition_matrix())

    def emission_means(self) -> np.ndarray:
        """Emission mean matrix M of shape (8, 5) for joint state s = p*4 + r."""
        means = np.zeros((self.n_states, self.n_obs), dtype=np.float64)
        if self.zero_signal_control:
            return means
        amps = (0.75, 0.75, 0.75, 0.75) if self.symmetric_sub_control else self.channel_amps
        for p in range(self.n_meta):
            sign = 1.0 if p == 0 else -1.0
            for r in range(self.n_sub):
                s = p * self.n_sub + r
                means[s, r] = sign * amps[r]
                means[s, 4] = sign * self.polarity_cue_amp
        return means

    def utility_matrix_sub(self) -> np.ndarray:
        """Asymmetric 4x4 utility U[a, r] over action a and sub-regime r.

        All entries lie in [0.0, 1.0] so % of Bayes ceiling is cleanly bounded.
        Under asymmetric mode:
          - Exact match on STORM (1) or LESION (3): 1.00 (critical defense/repair)
          - Exact match on HARVEST (0) or SHIFT (2): 0.85
          - Defensive cross-cover (SHIELD on LESION, REPAIR on STORM): 0.25
          - Unsafe HARVEST during STORM or LESION: 0.00 (catastrophic miss)
          - Other mismatches: 0.12
        Under symmetric_sub_control:
          - Exact match: 1.00; any mismatch: 0.10.
        """
        if self.symmetric_sub_control:
            u = np.full((self.n_actions, self.n_sub), 0.10, dtype=np.float64)
            np.fill_diagonal(u, 1.00)
            return u

        u = np.full((self.n_actions, self.n_sub), 0.12, dtype=np.float64)
        u[0, 0] = 0.85  # HARVEST on HARVEST
        u[1, 1] = 1.00  # SHIELD on STORM
        u[2, 2] = 0.85  # SHUTTLE on SHIFT
        u[3, 3] = 1.00  # REPAIR on LESION
        u[0, 1] = 0.00  # HARVEST during STORM -> worst penalty
        u[0, 3] = 0.00  # HARVEST during LESION -> worst penalty
        u[1, 3] = 0.25  # SHIELD during LESION -> defensive partial cover
        u[3, 1] = 0.25  # REPAIR during STORM -> defensive partial cover
        return u

    def utility_matrix_joint(self) -> np.ndarray:
        """Utility matrix U_joint[a, s] of shape (4, 8) for joint state s = p*4 + r."""
        u_sub = self.utility_matrix_sub()
        return np.hstack([u_sub, u_sub])


@dataclass(frozen=True)
class EpisodeV3Data:
    """Pre-generated episode separating hidden (meta, sub) states from public observations."""

    seed: int
    observations: np.ndarray       # shape (T, 5), float64 — visible to contenders
    _hidden_states: np.ndarray     # shape (T,), int64 in 0..7 — NEVER passed to contenders
    _hidden_sub: np.ndarray        # shape (T,), int64 in 0..3 — NEVER passed to contenders
    _hidden_meta: np.ndarray       # shape (T,), int64 in 0..1 — NEVER passed to contenders


def generate_episode_v3(seed: int, spec: CrucibleV3Spec | None = None) -> EpisodeV3Data:
    """Deterministically generate one asymmetric multi-timescale hidden-regime episode."""
    cfg = spec or CrucibleV3Spec()
    rng = np.random.default_rng(int(seed))
    prior = cfg.prior()
    trans = cfg.transition_matrix()
    means = cfg.emission_means()

    states = np.empty(cfg.n_steps, dtype=np.int64)
    obs = np.empty((cfg.n_steps, cfg.n_obs), dtype=np.float64)

    states[0] = int(rng.choice(cfg.n_states, p=prior))
    obs[0] = means[states[0]] + rng.normal(0.0, cfg.sigma, size=cfg.n_obs)

    for t in range(1, cfg.n_steps):
        states[t] = int(rng.choice(cfg.n_states, p=trans[states[t - 1]]))
        obs[t] = means[states[t]] + rng.normal(0.0, cfg.sigma, size=cfg.n_obs)

    sub = (states % cfg.n_sub).astype(np.int64)
    meta = (states // cfg.n_sub).astype(np.int64)
    for arr in (obs, states, sub, meta):
        arr.setflags(write=False)
    return EpisodeV3Data(
        seed=int(seed),
        observations=obs,
        _hidden_states=states,
        _hidden_sub=sub,
        _hidden_meta=meta,
    )


def score_actions_v3(
    actions: np.ndarray,
    episode: EpisodeV3Data,
    spec: CrucibleV3Spec | None = None,
) -> float:
    """Compute mean step utility under the Crucible v3 utility matrix."""
    cfg = spec or CrucibleV3Spec()
    u_joint = cfg.utility_matrix_joint()
    acts = np.asarray(actions, dtype=np.int64)
    if acts.shape != (cfg.n_steps,):
        raise ValueError(f"Expected actions shape {(cfg.n_steps,)}, got {acts.shape}")
    if np.any((acts < 0) | (acts >= cfg.n_actions)):
        raise ValueError("Action index out of bounds [0, n_actions)")
    return float(np.mean(u_joint[acts, episode._hidden_states]))
