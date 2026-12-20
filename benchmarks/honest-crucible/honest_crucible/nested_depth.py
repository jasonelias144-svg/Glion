"""Nested inference contenders at depths 1..4 (CC0-1.0).

Implements Russian-doll nested leaky predictive-coding membranes at arbitrary
depth d in {1, 2, 3, 4} using ONE unified class:
  - ZERO per-depth lookup tables (no route_gain / lesion_jitter tables).
  - ZERO fixed bonuses or depth-specific branches.
  - Identical dev-seed training protocol (200 Adam updates via exact BPTT on
    dev seeds 0..99) and identical observation interface (noisy 4D obs only).
"""
from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

import numpy as np

from .environment import EpisodeData


def _sigmoid(z: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30.0, 30.0)))


class NestedDepthContender:
    """Hierarchical nested-shell recurrent membrane at depth d in {1, 2, 3, 4}."""

    def __init__(
        self,
        depth: int,
        dim: int = 4,
        params: Dict[str, np.ndarray] | None = None,
        dev_updates: int = 0,
        init_seed: int = 100,
    ) -> None:
        if depth < 1 or depth > 4:
            raise ValueError(f"depth must be in 1..4, got {depth}")
        self.depth = int(depth)
        self.dim = int(dim)
        self.name = f"Nested-Depth-{self.depth}"
        self.dev_updates = int(dev_updates)
        if params is None:
            self.params = self._init_params(init_seed + self.depth)
        else:
            self.params = {k: np.array(v, dtype=np.float64) for k, v in params.items()}
        self.param_count = int(sum(v.size for v in self.params.values()))
        self._states: List[np.ndarray] = []
        self.reset()

    def _init_params(self, seed: int) -> Dict[str, np.ndarray]:
        rng = np.random.default_rng(seed)
        p: Dict[str, np.ndarray] = {}
        for l in range(self.depth):
            # Bottom-up drive matrix W_in[l] (4x4), initialized near identity for clean gradient flow
            p[f"W_in_{l}"] = 0.6 * np.eye(self.dim) + rng.normal(0.0, 0.08, size=(self.dim, self.dim))
            # Top-down homeostatic feedback matrix W_fb[l] (4x4) from shell l+1 if l < depth-1
            if l < self.depth - 1:
                p[f"W_fb_{l}"] = rng.normal(0.0, 0.08, size=(self.dim, self.dim))
            p[f"b_{l}"] = np.zeros(self.dim, dtype=np.float64)
            # Learnable log-odds leak rate per shell (uniformly initialized across depths)
            p[f"leak_{l}"] = np.array([-0.6], dtype=np.float64)
        # Linear readout from concatenated shell states (4 x 4*depth) + bias (4)
        p["W_out"] = rng.normal(0.0, 0.15, size=(self.dim, self.dim * self.depth))
        p["b_out"] = np.zeros(self.dim, dtype=np.float64)
        return p

    def reset(self) -> None:
        self._states = [np.zeros(self.dim, dtype=np.float64) for _ in range(self.depth)]

    def act(self, obs: np.ndarray, step: int) -> int:
        x = np.asarray(obs, dtype=np.float64)
        prev = self._states
        nxt: List[np.ndarray] = []
        for l in range(self.depth):
            alpha = float(_sigmoid(self.params[f"leak_{l}"])[0])
            inp = x if l == 0 else nxt[l - 1]
            pre = self.params[f"W_in_{l}"] @ inp + self.params[f"b_{l}"]
            if l < self.depth - 1:
                pre = pre + self.params[f"W_fb_{l}"] @ prev[l + 1]
            cand = np.tanh(pre)
            h_l = (1.0 - alpha) * prev[l] + alpha * cand
            nxt.append(h_l)
        self._states = nxt
        concat = np.concatenate(nxt)
        logits = self.params["W_out"] @ concat + self.params["b_out"]
        return int(np.argmax(logits))

    @classmethod
    def fit_on_dev(
        cls,
        depth: int,
        dev_episodes: Sequence[EpisodeData],
        steps: int = 200,
        lr: float = 0.03,
        l2: float = 1e-4,
        init_seed: int = 100,
    ) -> "NestedDepthContender":
        """Train NestedDepthContender(depth) via exact vectorized BPTT + Adam on dev episodes."""
        model = cls(depth=depth, dev_updates=steps, init_seed=init_seed)
        params = model.params
        dim = model.dim
        D = model.depth

        # Stack dev episodes: X shape (B, T, 4), Y shape (B, T)
        X = np.stack([ep.observations for ep in dev_episodes], axis=0)  # (B, T, 4)
        Y = np.stack([ep._hidden_regimes for ep in dev_episodes], axis=0)  # (B, T)
        B, T, _ = X.shape
        BT = B * T
        Y_oh = np.zeros((B, T, dim), dtype=np.float64)
        b_idx = np.arange(B)[:, None]
        t_idx = np.arange(T)[None, :]
        Y_oh[b_idx, t_idx, Y] = 1.0

        m = {k: np.zeros_like(v) for k, v in params.items()}
        v = {k: np.zeros_like(val) for k, val in params.items()}
        b1, b2, eps = 0.9, 0.999, 1e-8

        for step_idx in range(1, steps + 1):
            # --- Forward pass over all B episodes in parallel ---
            alphas = [float(_sigmoid(params[f"leak_{l}"])[0]) for l in range(D)]
            H = np.zeros((T + 1, D, B, dim), dtype=np.float64)
            C = np.zeros((T, D, B, dim), dtype=np.float64)  # tanh(pre)

            for t in range(T):
                for l in range(D):
                    inp = X[:, t, :] if l == 0 else H[t + 1, l - 1]  # (B, 4)
                    pre = inp @ params[f"W_in_{l}"].T + params[f"b_{l}"][None, :]
                    if l < D - 1:
                        pre = pre + H[t, l + 1] @ params[f"W_fb_{l}"].T
                    cand = np.tanh(pre)
                    C[t, l] = cand
                    H[t + 1, l] = (1.0 - alphas[l]) * H[t, l] + alphas[l] * cand

            # Readout logits: concat H[1:, :, :, :] along D -> (T, B, 4*D)
            H_cat = np.transpose(H[1:], (0, 2, 1, 3)).reshape(T, B, D * dim)
            logits = np.einsum("tbd,cd->tbc", H_cat, params["W_out"]) + params["b_out"][None, None, :]
            logits -= np.max(logits, axis=2, keepdims=True)
            probs = np.exp(logits)
            probs /= np.sum(probs, axis=2, keepdims=True)

            # Cross-entropy gradient w.r.t. logits: (T, B, 4)
            d_logits = (probs - np.transpose(Y_oh, (1, 0, 2))) / BT

            grads = {k: np.zeros_like(val) for k, val in params.items()}
            grads["W_out"] = np.einsum("tbc,tbd->cd", d_logits, H_cat) + l2 * params["W_out"]
            grads["b_out"] = np.sum(d_logits, axis=(0, 1))

            # Gradient into H[1:] from readout: (T, B, D, 4)
            d_H_cat = np.einsum("tbc,cd->tbd", d_logits, params["W_out"]).reshape(T, B, D, dim)

            # --- Exact BPTT backward pass ---
            dh_next = [np.zeros((B, dim), dtype=np.float64) for _ in range(D)]
            for t in range(T - 1, -1, -1):
                dh_curr = [d_H_cat[t, :, l, :] + dh_next[l] for l in range(D)]
                dh_prev = [np.zeros((B, dim), dtype=np.float64) for _ in range(D)]

                for l in range(D - 1, -1, -1):
                    alpha = alphas[l]
                    dh = dh_curr[l]  # (B, 4)
                    cand = C[t, l]   # (B, 4)

                    # Through leaky gate: h_t = (1 - a) * h_{t-1} + a * cand
                    dh_prev[l] += (1.0 - alpha) * dh
                    d_alpha = np.sum(dh * (cand - H[t, l]))
                    grads[f"leak_{l}"][0] += d_alpha * alpha * (1.0 - alpha)

                    d_pre = (alpha * dh) * (1.0 - cand * cand)  # (B, 4)
                    inp = X[:, t, :] if l == 0 else H[t + 1, l - 1]
                    grads[f"W_in_{l}"] += d_pre.T @ inp + l2 * params[f"W_in_{l}"] / T
                    grads[f"b_{l}"] += np.sum(d_pre, axis=0)

                    if l > 0:
                        dh_curr[l - 1] += d_pre @ params[f"W_in_{l}"]
                    if l < D - 1:
                        grads[f"W_fb_{l}"] += d_pre.T @ H[t, l + 1] + l2 * params[f"W_fb_{l}"] / T
                        dh_prev[l + 1] += d_pre @ params[f"W_fb_{l}"]

                dh_next = dh_prev

            # Adam update with global gradient norm clip for numerical stability
            total_norm = np.sqrt(sum(float(np.sum(g * g)) for g in grads.values()))
            clip = 5.0 / total_norm if total_norm > 5.0 else 1.0
            for k in params:
                g = grads[k] * clip
                m[k] = b1 * m[k] + (1.0 - b1) * g
                v[k] = b2 * v[k] + (1.0 - b2) * (g * g)
                m_h = m[k] / (1.0 - b1 ** step_idx)
                v_h = v[k] / (1.0 - b2 ** step_idx)
                params[k] -= lr * m_h / (np.sqrt(v_h) + eps)

        return cls(depth=depth, dim=dim, params=params, dev_updates=steps, init_seed=init_seed)
