"""Honest MycoNet v1.1 + Tuned Static Readout Bias for OP-60 (CC0-1.0).

Every variant and ablation carries the exact same 3-parameter static readout bias
b = (0.0, bias_1, bias_2, bias_3) tuned over the shared BIAS_BOUNDS search box so
each dynamic mechanism is measured strictly over what a constant bias can already do.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .baselines import BIAS_BOUNDS
from .environment import CrucibleV3Spec


@dataclass(frozen=True)
class MycoNetV4Params:
    """Physiological + static readout bias parameters (tuned strictly on dev 0..99)."""

    spitz_momentum: float = 0.65
    spitz_lateral_inh: float = 0.15
    cond_reinforce: float = 0.35
    cond_decay: float = 0.20
    cond_weight: float = 0.50
    prime_onset: float = 0.35
    prime_decay: float = 0.18
    prime_gain: float = 0.28
    shuttle_alpha: float = 0.12
    shuttle_hysteresis: float = 0.08
    ultra_viability_floor: float = 0.55
    ultra_gain: float = 0.30
    bias_1: float = 0.08
    bias_2: float = 0.0
    bias_3: float = 0.25


class MycoNetV11BiasPolicy:
    """MycoNet v1.1 with per-channel static readout bias in every variant & ablation."""

    def __init__(
        self,
        params: MycoNetV4Params | None = None,
        *,
        spec: CrucibleV3Spec | None = None,
        use_polarity_track: bool = True,
        use_conductance_swap: bool = True,
        use_priming: bool = True,
        use_ultrastable: bool = True,
        use_spitzenkorper: bool = True,
        use_conductance: bool = True,
        name: str = "MycoNet-Full+Bias",
        dev_updates: int = 0,
    ) -> None:
        self.params = params or MycoNetV4Params()
        self.spec = spec or CrucibleV3Spec()
        self.use_polarity_track = bool(use_polarity_track)
        self.use_conductance_swap = bool(use_conductance_swap) and bool(use_conductance)
        self.use_priming = bool(use_priming)
        self.use_ultrastable = bool(use_ultrastable)
        self.use_spitzenkorper = bool(use_spitzenkorper)
        self.use_conductance = bool(use_conductance)
        self._biases = np.array(
            [0.0, self.params.bias_1, self.params.bias_2, self.params.bias_3],
            dtype=np.float64,
        )
        self.name = name
        # Count active free parameters honestly per variant
        n_active = 3  # static readout biases (b1, b2, b3) present in every variant
        if self.use_polarity_track:
            n_active += 2
        if self.use_spitzenkorper:
            n_active += 2
        if self.use_conductance:
            n_active += 3
        if self.use_priming:
            n_active += 3
        if self.use_ultrastable:
            n_active += 2
        self.param_count = n_active
        self.dev_updates = int(dev_updates)
        self.swap_count: int = 0
        self.max_pair_gap_at_swap: float = 0.0
        self.priming_active_steps: int = 0
        self.max_priming_delta: float = 0.0
        self.ultra_active_steps: int = 0
        self.max_ultra_delta: float = 0.0
        self.total_steps: int = 0
        self.reset()

    def reset_telemetry(self) -> None:
        self.swap_count = 0
        self.max_pair_gap_at_swap = 0.0
        self.priming_active_steps = 0
        self.max_priming_delta = 0.0
        self.ultra_active_steps = 0
        self.max_ultra_delta = 0.0
        self.total_steps = 0

    def reset(self) -> None:
        self._G = np.full(8, 0.125, dtype=np.float64)
        self._apical = np.zeros(4, dtype=np.float64)
        self._priming = 0.0
        self._polarity_trace = 0.0
        self._polarity_inverted = False
        self._viability = 0.85
        self._ultra_trace = 0.0
        self._started = False

    def act(self, obs: np.ndarray, step: int) -> int:
        p = self.params
        x = np.asarray(obs, dtype=np.float64)
        sensors = x[:4]
        cue = float(x[4])
        self.total_steps += 1

        if self.use_polarity_track:
            self._polarity_trace = (1.0 - p.shuttle_alpha) * self._polarity_trace + p.shuttle_alpha * cue
            if not self._polarity_inverted and self._polarity_trace < -p.shuttle_hysteresis:
                if self.use_conductance_swap:
                    gap = float(np.max(np.abs(self._G[:4] - self._G[4:])))
                    self.max_pair_gap_at_swap = max(self.max_pair_gap_at_swap, gap)
                    self._G = np.roll(self._G, 4)
                    self.swap_count += 1
                self._polarity_inverted = True
            elif self._polarity_inverted and self._polarity_trace > p.shuttle_hysteresis:
                if self.use_conductance_swap:
                    gap = float(np.max(np.abs(self._G[:4] - self._G[4:])))
                    self.max_pair_gap_at_swap = max(self.max_pair_gap_at_swap, gap)
                    self._G = np.roll(self._G, 4)
                    self.swap_count += 1
                self._polarity_inverted = False

        sign = -1.0 if (self.use_polarity_track and self._polarity_inverted) else 1.0
        decoded = sign * sensors

        if self.use_spitzenkorper:
            if not self._started:
                self._apical = decoded.copy()
                self._started = True
            else:
                mean_d = float(np.mean(decoded))
                inhibited = decoded - p.spitz_lateral_inh * mean_d
                self._apical = p.spitz_momentum * self._apical + (1.0 - p.spitz_momentum) * inhibited
            drive = self._apical.copy()
        else:
            self._started = True
            drive = decoded.copy()

        if self.use_conductance:
            pos_flow = np.maximum(0.0, decoded)
            neg_flow = np.maximum(0.0, -decoded)
            sector_flow = np.concatenate([pos_flow, neg_flow])
            self._G = (1.0 - p.cond_decay) * self._G + p.cond_reinforce * sector_flow
            g_sum = float(np.sum(self._G))
            if g_sum > 1e-12:
                self._G /= g_sum
            active_hemisphere = self._G[:4]
            score = (1.0 - p.cond_weight) * drive + p.cond_weight * (4.0 * active_hemisphere)
        else:
            score = drive.copy()

        if self.use_priming:
            storm_in = max(0.0, float(decoded[1]))
            if storm_in > 0.30:
                self._priming = min(1.0, self._priming + p.prime_onset * (storm_in - 0.30))
            else:
                self._priming *= (1.0 - p.prime_decay)
            delta_p = p.prime_gain * self._priming * max(0.0, float(score[1]) + 0.5)
            if delta_p > 1e-6:
                self.priming_active_steps += 1
                if delta_p > self.max_priming_delta:
                    self.max_priming_delta = delta_p
            score[1] = score[1] + delta_p

        if self.use_ultrastable:
            lesion_in = max(0.0, float(decoded[3]))
            self._viability = float(np.clip(self._viability - 0.38 * lesion_in + 0.14, 0.0, 1.0))
            if self._viability < p.ultra_viability_floor:
                self._ultra_trace = min(1.0, self._ultra_trace + 0.45)
            else:
                self._ultra_trace *= 0.72
            delta_u = p.ultra_gain * self._ultra_trace
            if delta_u > 1e-6:
                self.ultra_active_steps += 1
                if delta_u > self.max_ultra_delta:
                    self.max_ultra_delta = delta_u
            score[3] = score[3] + delta_u

        return int(np.argmax(score + self._biases))

    def run_batch(self, obs_batch: np.ndarray, *, record_telemetry: bool = False) -> np.ndarray:
        """Vectorized episode-parallel rollout, bit-exact with step-by-step act()."""
        p = self.params
        n_ep, n_steps, _ = obs_batch.shape
        G = np.full((n_ep, 8), 0.125, dtype=np.float64)
        apical = np.zeros((n_ep, 4), dtype=np.float64)
        priming = np.zeros(n_ep, dtype=np.float64)
        pol_trace = np.zeros(n_ep, dtype=np.float64)
        pol_inv = np.zeros(n_ep, dtype=bool)
        viability = np.full(n_ep, 0.85, dtype=np.float64)
        ultra_trace = np.zeros(n_ep, dtype=np.float64)
        acts = np.empty((n_ep, n_steps), dtype=np.int64)
        biases = self._biases[None, :]

        if record_telemetry:
            self.reset_telemetry()
            self.total_steps = n_ep * n_steps

        for t in range(n_steps):
            sensors = obs_batch[:, t, :4]
            cue = obs_batch[:, t, 4]

            if self.use_polarity_track:
                pol_trace = (1.0 - p.shuttle_alpha) * pol_trace + p.shuttle_alpha * cue
                flip_to_inv = (~pol_inv) & (pol_trace < -p.shuttle_hysteresis)
                flip_to_norm = pol_inv & (pol_trace > p.shuttle_hysteresis)
                any_flip = flip_to_inv | flip_to_norm
                if np.any(any_flip):
                    if self.use_conductance_swap:
                        if record_telemetry:
                            gaps = np.max(np.abs(G[any_flip, :4] - G[any_flip, 4:]), axis=1)
                            self.max_pair_gap_at_swap = max(
                                self.max_pair_gap_at_swap, float(np.max(gaps))
                            )
                            self.swap_count += int(np.sum(any_flip))
                        G[any_flip] = np.roll(G[any_flip], 4, axis=1)
                    pol_inv[flip_to_inv] = True
                    pol_inv[flip_to_norm] = False

            sign = np.where(self.use_polarity_track & pol_inv, -1.0, 1.0)[:, None]
            decoded = sign * sensors

            if self.use_spitzenkorper:
                if t == 0:
                    apical = decoded.copy()
                else:
                    mean_d = np.mean(decoded, axis=1, keepdims=True)
                    inhibited = decoded - p.spitz_lateral_inh * mean_d
                    apical = p.spitz_momentum * apical + (1.0 - p.spitz_momentum) * inhibited
                drive = apical.copy()
            else:
                drive = decoded.copy()

            if self.use_conductance:
                pos_flow = np.maximum(0.0, decoded)
                neg_flow = np.maximum(0.0, -decoded)
                sector_flow = np.concatenate([pos_flow, neg_flow], axis=1)
                G = (1.0 - p.cond_decay) * G + p.cond_reinforce * sector_flow
                g_sum = np.sum(G, axis=1, keepdims=True)
                G = np.where(g_sum > 1e-12, G / np.maximum(g_sum, 1e-12), G)
                score = (1.0 - p.cond_weight) * drive + p.cond_weight * (4.0 * G[:, :4])
            else:
                score = drive.copy()

            if self.use_priming:
                storm_in = np.maximum(0.0, decoded[:, 1])
                priming = np.where(
                    storm_in > 0.30,
                    np.minimum(1.0, priming + p.prime_onset * (storm_in - 0.30)),
                    priming * (1.0 - p.prime_decay),
                )
                delta_p = p.prime_gain * priming * np.maximum(0.0, score[:, 1] + 0.5)
                if record_telemetry:
                    active_p = delta_p > 1e-6
                    if np.any(active_p):
                        self.priming_active_steps += int(np.sum(active_p))
                        mp = float(np.max(delta_p))
                        if mp > self.max_priming_delta:
                            self.max_priming_delta = mp
                score[:, 1] = score[:, 1] + delta_p

            if self.use_ultrastable:
                lesion_in = np.maximum(0.0, decoded[:, 3])
                viability = np.clip(viability - 0.38 * lesion_in + 0.14, 0.0, 1.0)
                ultra_trace = np.where(
                    viability < p.ultra_viability_floor,
                    np.minimum(1.0, ultra_trace + 0.45),
                    ultra_trace * 0.72,
                )
                delta_u = p.ultra_gain * ultra_trace
                if record_telemetry:
                    active_u = delta_u > 1e-6
                    if np.any(active_u):
                        self.ultra_active_steps += int(np.sum(active_u))
                        mu = float(np.max(delta_u))
                        if mu > self.max_ultra_delta:
                            self.max_ultra_delta = mu
                score[:, 3] = score[:, 3] + delta_u

            acts[:, t] = np.argmax(score + biases, axis=1)

        return acts

    @classmethod
    def fit_variant_on_dev(
        cls,
        dev_obs: np.ndarray,
        dev_hidden: np.ndarray,
        spec: CrucibleV3Spec,
        *,
        use_polarity_track: bool = True,
        use_conductance_swap: bool = True,
        use_priming: bool = True,
        use_ultrastable: bool = True,
        use_spitzenkorper: bool = True,
        use_conductance: bool = True,
        name: str = "MycoNet-Full+Bias",
        n_trials: int = 240,
        search_seed: int = 101,
    ) -> "MycoNetV11BiasPolicy":
        """Tune a MycoNet+Bias variant strictly on dev episodes (0..99) with matched budget."""
        rng = np.random.default_rng(search_seed)
        u_joint = spec.utility_matrix_joint()
        best_params = MycoNetV4Params()
        n_global = (2 * n_trials) // 3
        b1_lo, b1_hi = BIAS_BOUNDS[0]
        b2_lo, b2_hi = BIAS_BOUNDS[1]
        b3_lo, b3_hi = BIAS_BOUNDS[2]

        def eval_params(cand: MycoNetV4Params) -> float:
            pol = cls(
                params=cand,
                spec=spec,
                use_polarity_track=use_polarity_track,
                use_conductance_swap=use_conductance_swap,
                use_priming=use_priming,
                use_ultrastable=use_ultrastable,
                use_spitzenkorper=use_spitzenkorper,
                use_conductance=use_conductance,
                name=name,
                dev_updates=0,
            )
            acts = pol.run_batch(dev_obs, record_telemetry=False)
            return float(np.mean(u_joint[acts, dev_hidden]))

        best_score = eval_params(best_params)
        for trial in range(1, n_trials):
            if trial < n_global:
                cand = MycoNetV4Params(
                    spitz_momentum=float(rng.uniform(0.25, 0.88)),
                    spitz_lateral_inh=float(rng.uniform(0.0, 0.35)),
                    cond_reinforce=float(rng.uniform(0.05, 0.65)),
                    cond_decay=float(rng.uniform(0.05, 0.50)),
                    cond_weight=float(rng.uniform(0.05, 0.70)),
                    prime_onset=float(rng.uniform(0.05, 0.75)),
                    prime_decay=float(rng.uniform(0.04, 0.45)),
                    prime_gain=float(rng.uniform(0.0, 0.65)),
                    shuttle_alpha=float(rng.uniform(0.04, 0.32)),
                    shuttle_hysteresis=float(rng.uniform(0.01, 0.25)),
                    ultra_viability_floor=float(rng.uniform(0.30, 0.85)),
                    ultra_gain=float(rng.uniform(0.0, 0.75)),
                    bias_1=float(rng.uniform(b1_lo, b1_hi)),
                    bias_2=float(rng.uniform(b2_lo, b2_hi)),
                    bias_3=float(rng.uniform(b3_lo, b3_hi)),
                )
            else:
                bp = best_params
                cand = MycoNetV4Params(
                    spitz_momentum=float(np.clip(bp.spitz_momentum + rng.normal(0.0, 0.06), 0.25, 0.88)),
                    spitz_lateral_inh=float(np.clip(bp.spitz_lateral_inh + rng.normal(0.0, 0.04), 0.0, 0.35)),
                    cond_reinforce=float(np.clip(bp.cond_reinforce + rng.normal(0.0, 0.06), 0.05, 0.65)),
                    cond_decay=float(np.clip(bp.cond_decay + rng.normal(0.0, 0.05), 0.05, 0.50)),
                    cond_weight=float(np.clip(bp.cond_weight + rng.normal(0.0, 0.06), 0.05, 0.70)),
                    prime_onset=float(np.clip(bp.prime_onset + rng.normal(0.0, 0.07), 0.05, 0.75)),
                    prime_decay=float(np.clip(bp.prime_decay + rng.normal(0.0, 0.04), 0.04, 0.45)),
                    prime_gain=float(np.clip(bp.prime_gain + rng.normal(0.0, 0.06), 0.0, 0.65)),
                    shuttle_alpha=float(np.clip(bp.shuttle_alpha + rng.normal(0.0, 0.03), 0.04, 0.32)),
                    shuttle_hysteresis=float(np.clip(bp.shuttle_hysteresis + rng.normal(0.0, 0.025), 0.01, 0.25)),
                    ultra_viability_floor=float(np.clip(bp.ultra_viability_floor + rng.normal(0.0, 0.06), 0.30, 0.85)),
                    ultra_gain=float(np.clip(bp.ultra_gain + rng.normal(0.0, 0.07), 0.0, 0.75)),
                    bias_1=float(np.clip(bp.bias_1 + rng.normal(0.0, 0.08), b1_lo, b1_hi)),
                    bias_2=float(np.clip(bp.bias_2 + rng.normal(0.0, 0.06), b2_lo, b2_hi)),
                    bias_3=float(np.clip(bp.bias_3 + rng.normal(0.0, 0.10), b3_lo, b3_hi)),
                )
            sc = eval_params(cand)
            if sc > best_score:
                best_score = sc
                best_params = cand

        return cls(
            params=best_params,
            spec=spec,
            use_polarity_track=use_polarity_track,
            use_conductance_swap=use_conductance_swap,
            use_priming=use_priming,
            use_ultrastable=use_ultrastable,
            use_spitzenkorper=use_spitzenkorper,
            use_conductance=use_conductance,
            name=name,
            dev_updates=n_trials,
        )
