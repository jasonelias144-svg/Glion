"""Honest MycoNet v1.1 controller and leave-one-out ablation suite (CC0-1.0).

Operates strictly on noisy 4D observations x_t = (harvest, storm, reversal, lesion).
Never reads the hidden regime, uses no fixed bonuses, and implements the 5
biological mechanisms from MycoNet v1.1:
  1. Murray's-Law Conductances (8-sector radial flow-reinforced memory)
  2. Spitzenkorper Filter (apical momentum + lateral noise rejection)
  3. Epigenetic Priming (multiplicative stress-amplification gate)
  4. Bidirectional Cytoplasmic Shuttle (diametric sector swap on observed reversal)
  5. Ashby Ultrastable Reorganization (step-function homeostatic shift on low viability)
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Sequence, Tuple

import numpy as np

from .environment import EpisodeData


@dataclass(frozen=True)
class MycoNetV11Params:
    """Physiological parameters (all tuned on dev seeds 0..99 only)."""

    spitz_momentum: float = 0.72
    spitz_lateral_inh: float = 0.15
    cond_reinforce: float = 0.30
    cond_decay: float = 0.22
    cond_weight: float = 0.45
    prime_onset: float = 0.40
    prime_decay: float = 0.18
    prime_gain: float = 0.35
    shuttle_threshold: float = 0.58
    shuttle_gain: float = 0.30
    ultra_viability_floor: float = 0.42
    ultra_gain: float = 0.30


class MycoNetV11Policy:
    """MycoNet v1.1 biological controller with per-component ablation toggles."""

    def __init__(
        self,
        params: MycoNetV11Params | None = None,
        *,
        use_shuttle: bool = True,
        use_priming: bool = True,
        use_ultrastable: bool = True,
        use_spitzenkorper: bool = True,
        use_conductance: bool = True,
        name: str = "MycoNet-v1.1-Full",
        dev_updates: int = 0,
    ) -> None:
        self.params = params or MycoNetV11Params()
        self.use_shuttle = bool(use_shuttle)
        self.use_priming = bool(use_priming)
        self.use_ultrastable = bool(use_ultrastable)
        self.use_spitzenkorper = bool(use_spitzenkorper)
        self.use_conductance = bool(use_conductance)
        self.name = name
        self.param_count = 12
        self.dev_updates = int(dev_updates)
        self.reset()

    def reset(self) -> None:
        # 8-sector Murray's-Law conductance vector (2 sectors per drive channel)
        self._G = np.full(8, 0.25, dtype=np.float64)
        # 4D Spitzenkorper apical momentum state
        self._apical = np.zeros(4, dtype=np.float64)
        # Scalar epigenetic storm priming trace
        self._priming = 0.0
        # Scalar shuttle polarity phase (+1 normal, -1 reversed) & reversal trace
        self._shuttle_trace = 0.0
        self._polarity_flipped = False
        # Scalar Ashby ultrastable viability & reorganization trace
        self._viability = 0.85
        self._ultra_trace = 0.0
        self._started = False

    def act(self, obs: np.ndarray, step: int) -> int:
        p = self.params
        x = np.asarray(obs, dtype=np.float64)

        # 1. Spitzenkorper filter: mechanical apical momentum & lateral inhibition
        if self.use_spitzenkorper:
            if not self._started:
                self._apical = x.copy()
                self._started = True
            else:
                mean_x = float(np.mean(x))
                inhibited = x - p.spitz_lateral_inh * mean_x
                self._apical = p.spitz_momentum * self._apical + (1.0 - p.spitz_momentum) * inhibited
            drive = self._apical.copy()
        else:
            self._started = True
            drive = x.copy()

        # 2. Epigenetic priming: multiplicative stress-amplification on storm channel
        if self.use_priming:
            storm_obs = max(0.0, float(x[1]))
            if storm_obs > 0.50:
                self._priming = min(1.0, self._priming + p.prime_onset * (storm_obs - 0.50))
            else:
                self._priming *= (1.0 - p.prime_decay)
            drive[1] = drive[1] * (1.0 + p.prime_gain * self._priming)

        # 3. Bidirectional cytoplasmic shuttle: diametric conductance swap on observed reversal
        if self.use_shuttle:
            rev_obs = float(x[2])
            self._shuttle_trace = 0.70 * self._shuttle_trace + 0.30 * rev_obs
            if self._shuttle_trace > p.shuttle_threshold and not self._polarity_flipped:
                # Diametric swap: sector i <-> (i + 4) % 8
                self._G = np.roll(self._G, 4)
                self._polarity_flipped = True
            elif self._shuttle_trace <= p.shuttle_threshold * 0.75 and self._polarity_flipped:
                self._G = np.roll(self._G, 4)
                self._polarity_flipped = False
            if self._polarity_flipped:
                drive[2] += p.shuttle_gain * (self._shuttle_trace - p.shuttle_threshold * 0.5)

        # 4. Ashby ultrastable reorganization: step-function shift when viability drops
        if self.use_ultrastable:
            lesion_obs = max(0.0, float(x[3]))
            # Viability drops under sustained observed lesion signal, recovers otherwise
            self._viability = float(np.clip(self._viability - 0.35 * lesion_obs + 0.18, 0.0, 1.0))
            if self._viability < p.ultra_viability_floor:
                self._ultra_trace = min(1.0, self._ultra_trace + 0.45)
            else:
                self._ultra_trace *= 0.65
            drive[3] += p.ultra_gain * self._ultra_trace

        # 5. Murray's-Law radial conductances: 8-sector flow-reinforced memory
        if self.use_conductance:
            flow = np.maximum(0.0, drive)
            # Map 4 drives onto 8 radial sectors (paired sectors [k, k+4])
            sector_flow = np.concatenate([flow, flow])
            self._G = (1.0 - p.cond_decay) * self._G + p.cond_reinforce * sector_flow
            g_sum = float(np.sum(self._G))
            if g_sum > 1e-12:
                self._G /= g_sum
            cond_support = 0.5 * (self._G[:4] + self._G[4:])
            score = (1.0 - p.cond_weight) * drive + p.cond_weight * (4.0 * cond_support)
        else:
            score = drive

        return int(np.argmax(score))

    @classmethod
    def fit_on_dev(
        cls,
        dev_episodes: Sequence[EpisodeData],
        n_trials: int = 200,
        search_seed: int = 20261220,
    ) -> Tuple[MycoNetV11Params, int]:
        """Tune MycoNetV11Params strictly on dev episodes (0..99) with fixed budget."""
        rng = np.random.default_rng(search_seed)
        best_params = MycoNetV11Params()

        def eval_params(cand: MycoNetV11Params) -> float:
            pol = cls(params=cand, dev_updates=0)
            tot = 0.0
            for ep in dev_episodes:
                pol.reset()
                acts = np.array(
                    [pol.act(ep.observations[t], t) for t in range(len(ep.observations))],
                    dtype=np.int64,
                )
                tot += float(np.mean(acts == ep._hidden_regimes))
            return tot / len(dev_episodes)

        best_score = eval_params(best_params)
        for _ in range(n_trials - 1):
            cand = MycoNetV11Params(
                spitz_momentum=float(rng.uniform(0.35, 0.90)),
                spitz_lateral_inh=float(rng.uniform(0.0, 0.35)),
                cond_reinforce=float(rng.uniform(0.05, 0.60)),
                cond_decay=float(rng.uniform(0.05, 0.50)),
                cond_weight=float(rng.uniform(0.05, 0.65)),
                prime_onset=float(rng.uniform(0.05, 0.60)),
                prime_decay=float(rng.uniform(0.05, 0.45)),
                prime_gain=float(rng.uniform(0.0, 0.50)),
                shuttle_threshold=float(rng.uniform(0.35, 0.80)),
                shuttle_gain=float(rng.uniform(0.0, 0.45)),
                ultra_viability_floor=float(rng.uniform(0.25, 0.70)),
                ultra_gain=float(rng.uniform(0.0, 0.45)),
            )
            sc = eval_params(cand)
            if sc > best_score:
                best_score = sc
                best_params = cand
        return best_params, n_trials


def build_myconet_ablation_suite(
    params: MycoNetV11Params,
    dev_updates: int,
) -> Dict[str, MycoNetV11Policy]:
    """Construct MycoNet v1.1 full model and all 5 leave-one-out ablations."""
    return {
        "MycoNet-v1.1-Full": MycoNetV11Policy(
            params=params,
            name="MycoNet-v1.1-Full",
            dev_updates=dev_updates,
        ),
        "MycoNet-Abl-NoShuttle": MycoNetV11Policy(
            params=params,
            use_shuttle=False,
            name="MycoNet-Abl-NoShuttle",
            dev_updates=dev_updates,
        ),
        "MycoNet-Abl-NoPriming": MycoNetV11Policy(
            params=params,
            use_priming=False,
            name="MycoNet-Abl-NoPriming",
            dev_updates=dev_updates,
        ),
        "MycoNet-Abl-NoUltrastable": MycoNetV11Policy(
            params=params,
            use_ultrastable=False,
            name="MycoNet-Abl-NoUltrastable",
            dev_updates=dev_updates,
        ),
        "MycoNet-Abl-NoSpitzenkorper": MycoNetV11Policy(
            params=params,
            use_spitzenkorper=False,
            name="MycoNet-Abl-NoSpitzenkorper",
            dev_updates=dev_updates,
        ),
        "MycoNet-Abl-NoConductance": MycoNetV11Policy(
            params=params,
            use_conductance=False,
            name="MycoNet-Abl-NoConductance",
            dev_updates=dev_updates,
        ),
    }
