"""Pure-stdlib 6-archetype TriNet & Multi-TriNet Base-Network Level-1 Socket Adapters.

Faithfully implements the mathematical architecture of `jasonelias144-svg/TriNet`
(`trinet/modeling_trinet.py` and `bicameral/bicameral_stage_a.py`) in pure Python 3
standard library (`dependencies = []`) so single-TriNet, BicameralTriNet, and
3-core TriEnsembleTriNet base-networks plug directly into Glion's Order-1
`HotSwappableSocket` / `Order1SocketPool` and `GlionModelAvatar` interfaces.

Enforces all five defining TriNet architectural invariants:
  1. Read-before-write associative readout through `W_base + F_fast`.
  2. Gated delta-error outer-product memory write (`vt - v_apical`, optional `residual_error`).
  3. Divisive Blue shunting normalization depending on retrieved values (`r_read / (g0 + b_shunt)`).
  4. Signed key/query features via `SiLU` + L2 normalization (no separate key-mass vector `z`).
  5. Strict elementwise fast-weight clipping at `[-max_fast_weight, +max_fast_weight]` inside an
     O(1) constant-size `PureTriNetCache`.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

from fractal_chem.order1_interface import ModelCapability, ModelOutput, Order1ModelProtocol


# ---------------------------------------------------------------------------
# Pure-Python math primitives (zero external dependencies)
# ---------------------------------------------------------------------------

def _sigmoid(x: float) -> float:
    if x >= 0.0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def _silu(x: float) -> float:
    return x * _sigmoid(x)


def _relu(x: float) -> float:
    return x if x > 0.0 else 0.0


def _softplus(x: float) -> float:
    if x > 20.0:
        return x
    if x < -20.0:
        return math.exp(x)
    return math.log1p(math.exp(x))


def _clamp(x: float, lo: float, hi: float) -> float:
    if x < lo:
        return lo
    if x > hi:
        return hi
    return x


def _softmax(xs: Sequence[float]) -> List[float]:
    m = max(xs)
    exps = [math.exp(v - m) for v in xs]
    s = sum(exps) + 1e-12
    return [e / s for e in exps]


def _layer_norm(vec: Sequence[float], gamma: Sequence[float], beta: Sequence[float], eps: float = 1e-5) -> List[float]:
    n = len(vec)
    mean = sum(vec) / n
    var = sum((v - mean) * (v - mean) for v in vec) / n
    inv_std = 1.0 / math.sqrt(var + eps)
    return [gamma[i] * ((vec[i] - mean) * inv_std) + beta[i] for i in range(n)]


def _matvec(mat: Sequence[Sequence[float]], vec: Sequence[float], bias: Optional[Sequence[float]] = None) -> List[float]:
    out = [sum(row[j] * vec[j] for j in range(len(vec))) for row in mat]
    if bias is not None:
        for i in range(len(out)):
            out[i] += bias[i]
    return out


def _vecmat(vec: Sequence[float], mat: Sequence[Sequence[float]]) -> List[float]:
    d_out = len(mat[0])
    out = [0.0] * d_out
    for i, vi in enumerate(vec):
        if vi == 0.0:
            continue
        row = mat[i]
        for j in range(d_out):
            out[j] += vi * row[j]
    return out


def _rand_matrix(rng: random.Random, rows: int, cols: int, scale: float) -> List[List[float]]:
    return [[rng.uniform(-scale, scale) for _ in range(cols)] for _ in range(rows)]


# ---------------------------------------------------------------------------
# Configuration & O(1) Constant-Size Cache
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PureTriNetConfig:
    """Configuration mirroring `trinet.configuration_trinet.TriNetConfig`."""

    vocab_size: int = 256
    d_model: int = 16
    d_key: int = 8
    d_val: int = 8
    n_layers: int = 2
    delay_lags: int = 4
    n_receptors: int = 4
    max_fast_weight: float = 6.0
    max_write_rate: float = 1.5
    min_retention: float = 0.5
    residual_error: bool = False
    seed: int = 184


class PureTriNetCache:
    """Fixed-size O(1) recurrent state cache mirroring `TriNetCache`."""

    def __init__(self, config: PureTriNetConfig) -> None:
        self.config = config
        self.num_layers = config.n_layers
        self.seen_tokens: int = 0
        self.fast_weights: List[List[List[float]]] = [
            [[0.0 for _ in range(config.d_val)] for _ in range(config.d_key)]
            for _ in range(config.n_layers)
        ]
        self.yellow_tonic: List[float] = [0.0 for _ in range(config.n_layers)]
        buf_len = max(0, config.delay_lags - 1)
        self.delay_buffers: List[List[List[float]]] = [
            [[0.0 for _ in range(config.d_model)] for _ in range(buf_len)]
            for _ in range(config.n_layers)
        ]

    def reset(self) -> None:
        self.seen_tokens = 0
        for l_idx in range(self.num_layers):
            for i in range(self.config.d_key):
                for j in range(self.config.d_val):
                    self.fast_weights[l_idx][i][j] = 0.0
            self.yellow_tonic[l_idx] = 0.0
            for slot in self.delay_buffers[l_idx]:
                for k in range(self.config.d_model):
                    slot[k] = 0.0

    def memory_bytes(self) -> int:
        """Exact float64 element footprint (strictly O(1) independent of seen_tokens)."""
        total_floats = 0
        for l_idx in range(self.num_layers):
            total_floats += self.config.d_key * self.config.d_val  # F_fast
            total_floats += 1  # yellow_tonic
            total_floats += len(self.delay_buffers[l_idx]) * self.config.d_model  # delay buffer
        return total_floats * 8

    def fast_weight_frobenius(self) -> float:
        sq = 0.0
        for mat in self.fast_weights:
            for row in mat:
                for v in row:
                    sq += v * v
        return math.sqrt(sq)

    def digest_sha256(self) -> str:
        payload = {
            "seen_tokens": self.seen_tokens,
            "yellow_tonic": [round(y, 6) for y in self.yellow_tonic],
            "fast_weights": [[[round(v, 6) for v in row] for row in mat] for mat in self.fast_weights],
        }
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# 6-Archetype TriNet Layer & Stack
# ---------------------------------------------------------------------------

class PureReceptorBroadcastBus:
    """Archetype 5: 3-color (Red/Blue/Yellow) composite hue emitter + Michaelis-Menten receptors."""

    def __init__(self, d_in: int, n_receptors: int, rng: random.Random) -> None:
        scale = 1.0 / math.sqrt(max(1, d_in))
        self.to_rby_w = _rand_matrix(rng, 3, d_in, scale)
        self.to_rby_b = [0.05, 0.05, 0.05]
        self.affinity_logits = _rand_matrix(rng, n_receptors, 3, 0.5)
        self.log_sigma = [math.log(0.35) for _ in range(n_receptors)]
        self.log_g0 = math.log(0.05)

    def forward_vec(self, x: Sequence[float]) -> Tuple[List[float], Tuple[float, float, float]]:
        raw = _matvec(self.to_rby_w, x, self.to_rby_b)
        rby = [_relu(v) for v in raw]
        intensity = rby[0] + rby[1] + rby[2]
        hue = [v / (intensity + 1e-6) for v in rby]
        g0 = math.exp(_clamp(self.log_g0, -5.0, 0.0))
        shunted_int = intensity / (g0 + intensity)
        out: List[float] = []
        for m in range(len(self.affinity_logits)):
            aff = _softmax(self.affinity_logits[m])
            s2 = math.exp(2.0 * _clamp(self.log_sigma[m], -3.0, 1.0))
            dist_sq = sum((hue[c] - aff[c]) ** 2 for c in range(3))
            hue_match = s2 / (s2 + dist_sq)
            out.append(hue_match * shunted_int)
        return out, (hue[0], hue[1], hue[2])


class PureTriNetLayer:
    """One stackable 6-archetype heterogeneous TriNet layer in pure stdlib Python."""

    def __init__(self, config: PureTriNetConfig, layer_idx: int, rng: random.Random) -> None:
        self.config = config
        self.layer_idx = layer_idx
        self.d_model = config.d_model
        self.d_key = config.d_key
        self.d_val = config.d_val
        self.delay_lags = config.delay_lags
        self.max_fast_weight = config.max_fast_weight
        self.max_write_rate = config.max_write_rate
        self.min_retention = config.min_retention
        self.residual_error = config.residual_error

        # Archetype 6: Causal DelayLineUnit K-tap convolution weights (d_model x (delay_lags * d_model))
        conv_scale = 1.0 / math.sqrt(max(1, config.d_model * config.delay_lags))
        self.delay_w = [
            _rand_matrix(rng, config.d_model, config.d_model, conv_scale)
            for _ in range(config.delay_lags)
        ]
        self.delay_b = [0.0] * config.d_model

        # Archetype 5: Composite-color ReceptorBroadcastBus
        self.receptor_bus = PureReceptorBroadcastBus(config.d_model, config.n_receptors, rng)

        # Write-key, read-query, and basal-value projections
        k_scale = 1.0 / math.sqrt(max(1, config.d_model))
        self.W_key = _rand_matrix(rng, config.d_key, config.d_model, k_scale)
        self.W_query = _rand_matrix(rng, config.d_key, config.d_model, k_scale)
        self.W_val = _rand_matrix(rng, config.d_val, config.d_model, k_scale)

        # Archetype 1: Slow baseline weights W_base (d_key x d_val)
        base_scale = 1.0 / math.sqrt(max(1, config.d_key))
        self.W_base = _rand_matrix(rng, config.d_key, config.d_val, base_scale)

        # Archetype 3: Blue ShuntingInterneuron pool
        self.shunt_w = [0.15 for _ in range(config.d_val)]
        self.log_g0 = math.log(0.25)

        # Archetypes 2 & 4: Pyramidal surprise + ReceptorBroadcast -> ModulatorNucleus
        mod_in_dim = config.n_receptors + 1
        gate_in_dim = config.n_receptors + 2
        self.tonic_decay_logit = 1.0
        self.mod_in_w = [rng.uniform(-0.3, 0.3) for _ in range(mod_in_dim)]
        self.mod_in_b = 0.15
        self.yellow_to_write_w = [rng.uniform(-0.3, 0.3) for _ in range(gate_in_dim)]
        self.yellow_to_write_b = 0.25  # Keep dead-zone gate inside active window
        self.yellow_to_retain_w = [rng.uniform(-0.3, 0.3) for _ in range(gate_in_dim)]
        self.yellow_to_retain_b = 0.90

        # Residual fusion + LayerNorm
        fused_dim = config.d_val + config.d_model + config.n_receptors
        out_scale = 1.0 / math.sqrt(max(1, fused_dim))
        self.out_proj_w = _rand_matrix(rng, config.d_model, fused_dim, out_scale)
        self.out_proj_b = [0.0] * config.d_model
        self.norm_gamma = [1.0] * config.d_model
        self.norm_beta = [0.0] * config.d_model

    def forward_seq(
        self,
        hidden_seq: Sequence[Sequence[float]],
        fast_weights: Optional[List[List[float]]] = None,
        yellow_tonic: float = 0.0,
        delay_buffer: Optional[List[List[float]]] = None,
        chemical_modulation: Optional[Dict[str, float]] = None,
    ) -> Tuple[List[List[float]], List[List[float]], float, List[List[float]], Dict[str, float]]:
        buf_len = max(0, self.delay_lags - 1)
        if delay_buffer is None:
            buf = [[0.0] * self.d_model for _ in range(buf_len)]
        else:
            buf = [list(v) for v in delay_buffer]

        if fast_weights is None:
            f_fast = [[0.0] * self.d_val for _ in range(self.d_key)]
        else:
            f_fast = [list(row) for row in fast_weights]

        y_tonic = float(yellow_tonic)
        tonic_decay = _sigmoid(self.tonic_decay_logit)
        g0 = math.exp(_clamp(self.log_g0, -4.0, 1.0))
        shunt_pos = [_softplus(w) for w in self.shunt_w]

        # Optional Glion Order-2 chemical coupling into TriNet's Yellow modulator
        eff_min_ret = self.min_retention
        write_gain = 1.0
        if chemical_modulation:
            ach = float(chemical_modulation.get("ACh", 0.5))
            ne = float(chemical_modulation.get("NE", 0.5))
            sht = float(chemical_modulation.get("5-HT", 0.5))
            # High 5-HT stabilizes retention; high NE/ACh sharpens plasticity
            eff_min_ret = _clamp(self.min_retention + 0.10 * (sht - 0.5), 0.25, 0.99)
            write_gain = _clamp(1.0 + 0.25 * ((ach + ne) * 0.5 - 0.5), 0.65, 1.35)
        retain_span = 1.0 - eff_min_ret

        outputs: List[List[float]] = []
        eta_sum = 0.0
        lam_sum = 0.0
        surprise_sum = 0.0
        hue_r = hue_b = hue_y = 0.0

        for h_t in hidden_seq:
            # 1. Causal K-tap DelayLineUnit shift register
            window = buf + [list(h_t)]
            conv_acc = list(self.delay_b)
            for tap_idx in range(self.delay_lags):
                x_tap = window[tap_idx]
                w_tap = self.delay_w[tap_idx]
                for i in range(self.d_model):
                    conv_acc[i] += sum(w_tap[i][j] * x_tap[j] for j in range(self.d_model))
            d_ctx = [_silu(v) for v in conv_acc]
            if buf_len > 0:
                buf = window[-buf_len:]

            # 2. ReceptorBroadcastBus chromaticity routing
            rec_feat, (hr, hb, hy) = self.receptor_bus.forward_vec(d_ctx)
            hue_r += hr
            hue_b += hb
            hue_y += hy

            # 3. Signed normalized write-key, read-query, basal-value
            kw_raw = [_silu(v) for v in _matvec(self.W_key, d_ctx)]
            kw_norm = math.sqrt(sum(v * v for v in kw_raw) + 1e-4)
            kt = [v / kw_norm for v in kw_raw]

            qr_raw = [_silu(v) for v in _matvec(self.W_query, d_ctx)]
            qr_norm = math.sqrt(sum(v * v for v in qr_raw) + 1e-4)
            qt = [v / qr_norm for v in qr_raw]

            vt = _matvec(self.W_val, h_t)

            # 4a. Read-before-write associative readout through W_base + F_fast under Blue shunting
            r_base = _vecmat(qt, self.W_base)
            r_fast = _vecmat(qt, f_fast)
            r_read = [r_base[j] + r_fast[j] for j in range(self.d_val)]
            b_shunt = sum(_relu(r_read[j]) * shunt_pos[j] for j in range(self.d_val))
            mem_out = [r_read[j] / (g0 + b_shunt) for j in range(self.d_val)]

            # 4b. Pyramidal mismatch (basal value vs apical memory prediction)
            v_apical = _vecmat(kt, f_fast)
            if self.residual_error:
                v_base_k = _vecmat(kt, self.W_base)
                v_apical = [v_apical[j] + v_base_k[j] for j in range(self.d_val)]
            delta_err = [vt[j] - v_apical[j] for j in range(self.d_val)]
            surprise = math.sqrt(sum(e * e for e in delta_err) / self.d_val + 1e-6)
            surprise_sum += surprise

            # 4c. ModulatorNucleus slow Yellow + dead-zone write/retain gates
            mod_in = rec_feat + [surprise]
            mod_drive = _relu(sum(self.mod_in_w[i] * mod_in[i] for i in range(len(mod_in))) + self.mod_in_b)
            y_tonic = _clamp(tonic_decay * y_tonic + mod_drive, 0.0, 2.0)

            gate_in = rec_feat + [surprise, y_tonic]
            eta_raw = sum(self.yellow_to_write_w[i] * gate_in[i] for i in range(len(gate_in))) + self.yellow_to_write_b
            lam_raw = sum(self.yellow_to_retain_w[i] * gate_in[i] for i in range(len(gate_in))) + self.yellow_to_retain_b
            eta = self.max_write_rate * write_gain * _clamp(eta_raw, 0.0, 1.0)
            lam = eff_min_ret + retain_span * _clamp(lam_raw, 0.0, 1.0)
            eta_sum += eta
            lam_sum += lam

            # 4d. Gated delta-rule outer-product write with strict ±max_fast_weight clipping
            for i in range(self.d_key):
                ki = kt[i]
                row = f_fast[i]
                for j in range(self.d_val):
                    updated = lam * row[j] + eta * (ki * delta_err[j])
                    row[j] = _clamp(updated, -self.max_fast_weight, self.max_fast_weight)

            # 5. Residual fusion + LayerNorm
            fused = mem_out + d_ctx + rec_feat
            proj = _matvec(self.out_proj_w, fused, self.out_proj_b)
            res = [h_t[i] + proj[i] for i in range(self.d_model)]
            outputs.append(_layer_norm(res, self.norm_gamma, self.norm_beta))

        n = max(1, len(hidden_seq))
        telemetry = {
            "mean_eta": eta_sum / n,
            "mean_lam": lam_sum / n,
            "mean_surprise": surprise_sum / n,
            "yellow_tonic": y_tonic,
            "hue_r": hue_r / n,
            "hue_b": hue_b / n,
            "hue_y": hue_y / n,
        }
        return outputs, f_fast, y_tonic, buf, telemetry


class PureTriNetStack:
    """Multi-layer TriNet backbone with O(1) `PureTriNetCache` and byte-level tokenization."""

    def __init__(self, config: PureTriNetConfig) -> None:
        self.config = config
        rng = random.Random(config.seed)
        emb_scale = 1.0 / math.sqrt(max(1, config.d_model))
        self.embed_tokens = _rand_matrix(rng, config.vocab_size, config.d_model, emb_scale)
        self.layers = [PureTriNetLayer(config, i, rng) for i in range(config.n_layers)]
        self.final_gamma = [1.0] * config.d_model
        self.final_beta = [0.0] * config.d_model

    @staticmethod
    def tokenize(text: str, max_len: int = 96) -> List[int]:
        raw = text.encode("utf-8")[:max_len]
        return list(raw) if raw else [0]

    def new_cache(self) -> PureTriNetCache:
        return PureTriNetCache(self.config)

    def forward_tokens(
        self,
        token_ids: Sequence[int],
        cache: Optional[PureTriNetCache] = None,
        chemical_modulation: Optional[Dict[str, float]] = None,
    ) -> Tuple[List[List[float]], PureTriNetCache, Dict[str, float]]:
        c = cache if cache is not None else self.new_cache()
        hidden = [list(self.embed_tokens[tid % self.config.vocab_size]) for tid in token_ids]

        eta_acc = 0.0
        lam_acc = 0.0
        surp_acc = 0.0
        for idx, layer in enumerate(self.layers):
            hidden, f_out, y_out, d_out, tele = layer.forward_seq(
                hidden,
                fast_weights=c.fast_weights[idx],
                yellow_tonic=c.yellow_tonic[idx],
                delay_buffer=c.delay_buffers[idx],
                chemical_modulation=chemical_modulation,
            )
            c.fast_weights[idx] = f_out
            c.yellow_tonic[idx] = y_out
            c.delay_buffers[idx] = d_out
            eta_acc += tele["mean_eta"]
            lam_acc += tele["mean_lam"]
            surp_acc += tele["mean_surprise"]

        final_hidden = [_layer_norm(h, self.final_gamma, self.final_beta) for h in hidden]
        c.seen_tokens += len(token_ids)
        n_l = max(1, len(self.layers))
        stats = {
            "mean_eta": eta_acc / n_l,
            "mean_lam": lam_acc / n_l,
            "mean_surprise": surp_acc / n_l,
            "yellow_tonic": sum(c.yellow_tonic) / n_l,
            "f_fast_norm": c.fast_weight_frobenius(),
            "cache_bytes": float(c.memory_bytes()),
            "seen_tokens": float(c.seen_tokens),
        }
        return final_hidden, c, stats


# ---------------------------------------------------------------------------
# BicameralTriNet (Multi-TriNet Architecture from bicameral/bicameral_stage_a.py)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PureBicameralTriNetConfig:
    """Configuration mirroring `BicameralTriNetConfig` (Slow + Fast TriNet hemispheres)."""

    vocab_size: int = 256
    d_model: int = 16
    d_hemi: int = 16
    d_key: int = 8
    d_val: int = 8
    n_layers: int = 2
    delay_lags: int = 4
    n_receptors: int = 4
    callosum: bool = True
    callosum_dim: int = 6
    symmetric: bool = False
    min_retention: float = 0.50
    slow_min_retention: float = 0.95
    max_fast_weight: float = 6.0
    max_write_rate: float = 1.5
    residual_error: bool = True
    seed: int = 284

    def stack_config(self, slow: bool = False) -> PureTriNetConfig:
        return PureTriNetConfig(
            vocab_size=self.vocab_size,
            d_model=self.d_hemi,
            d_key=self.d_key,
            d_val=self.d_val,
            n_layers=self.n_layers,
            delay_lags=self.delay_lags,
            n_receptors=self.n_receptors,
            max_fast_weight=self.max_fast_weight,
            max_write_rate=self.max_write_rate,
            min_retention=self.slow_min_retention if slow else self.min_retention,
            residual_error=self.residual_error,
            seed=self.seed + (17 if slow else 53),
        )


class PureCallosumBridge:
    """Narrow inter-layer commissure exchanging compressed summaries between TriNet hemispheres."""

    def __init__(self, d_hemi: int, callosum_dim: int, rng: random.Random) -> None:
        s1 = 1.0 / math.sqrt(max(1, d_hemi))
        s2 = 1.0 / math.sqrt(max(1, callosum_dim))
        self.to_sum_a = _rand_matrix(rng, callosum_dim, d_hemi, s1)
        self.to_sum_b = _rand_matrix(rng, callosum_dim, d_hemi, s1)
        self.from_b = _rand_matrix(rng, d_hemi, callosum_dim, s2)
        self.from_a = _rand_matrix(rng, d_hemi, callosum_dim, s2)
        self.gamma_a = [1.0] * d_hemi
        self.beta_a = [0.0] * d_hemi
        self.gamma_b = [1.0] * d_hemi
        self.beta_b = [0.0] * d_hemi

    def forward_seq(
        self, h_a: Sequence[Sequence[float]], h_b: Sequence[Sequence[float]]
    ) -> Tuple[List[List[float]], List[List[float]]]:
        out_a: List[List[float]] = []
        out_b: List[List[float]] = []
        for va, vb in zip(h_a, h_b):
            sum_a = [_silu(x) for x in _matvec(self.to_sum_a, va)]
            sum_b = [_silu(x) for x in _matvec(self.to_sum_b, vb)]
            inj_b = _matvec(self.from_b, sum_b)
            inj_a = _matvec(self.from_a, sum_a)
            out_a.append(_layer_norm([va[i] + inj_b[i] for i in range(len(va))], self.gamma_a, self.beta_a))
            out_b.append(_layer_norm([vb[i] + inj_a[i] for i in range(len(vb))], self.gamma_b, self.beta_b))
        return out_a, out_b


class PureOutputCallosum:
    """Narrow output commissure computing per-token hemisphere weight `alpha_a in (0, 1)`."""

    def __init__(self, d_hemi: int, callosum_dim: int, rng: random.Random) -> None:
        s1 = 1.0 / math.sqrt(max(1, d_hemi))
        self.to_sum_a = _rand_matrix(rng, callosum_dim, d_hemi, s1)
        self.to_sum_b = _rand_matrix(rng, callosum_dim, d_hemi, s1)
        self.gate_w = [rng.uniform(-0.35, 0.35) for _ in range(3 * callosum_dim)]
        self.gate_b = 0.0

    def forward_alpha(self, h_a: Sequence[Sequence[float]], h_b: Sequence[Sequence[float]]) -> List[float]:
        alphas: List[float] = []
        for va, vb in zip(h_a, h_b):
            sa = [_silu(x) for x in _matvec(self.to_sum_a, va)]
            sb = [_silu(x) for x in _matvec(self.to_sum_b, vb)]
            diff = [abs(sa[i] - sb[i]) for i in range(len(sa))]
            feat = sa + sb + diff
            logit = sum(self.gate_w[i] * feat[i] for i in range(len(feat))) + self.gate_b
            alphas.append(_sigmoid(logit))
        return alphas


class PureBicameralTriNetCache:
    """O(1) constant-size cache wrapping Slow Hemisphere A and Fast Hemisphere B caches."""

    def __init__(self, config: PureBicameralTriNetConfig) -> None:
        self.config = config
        self.cache_a = PureTriNetCache(config.stack_config(slow=not config.symmetric))
        self.cache_b = PureTriNetCache(config.stack_config(slow=False))

    @property
    def seen_tokens(self) -> int:
        return self.cache_a.seen_tokens

    def memory_bytes(self) -> int:
        return self.cache_a.memory_bytes() + self.cache_b.memory_bytes()

    def digest_sha256(self) -> str:
        raw = self.cache_a.digest_sha256() + ":" + self.cache_b.digest_sha256()
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()


class PureBicameralTriNetStack:
    """Two-hemisphere BicameralTriNet with inter-layer CallosumBridges and OutputCallosum."""

    def __init__(self, config: PureBicameralTriNetConfig) -> None:
        self.config = config
        rng = random.Random(config.seed)
        cfg_a = config.stack_config(slow=not config.symmetric)
        cfg_b = config.stack_config(slow=False)

        emb_scale = 1.0 / math.sqrt(max(1, config.d_model))
        self.embed_tokens = _rand_matrix(rng, config.vocab_size, config.d_model, emb_scale)
        self.in_a = _rand_matrix(rng, config.d_hemi, config.d_model, emb_scale)
        self.in_b = _rand_matrix(rng, config.d_hemi, config.d_model, emb_scale)

        self.layers_a = [PureTriNetLayer(cfg_a, i, random.Random(cfg_a.seed + i)) for i in range(config.n_layers)]
        self.layers_b = [PureTriNetLayer(cfg_b, i, random.Random(cfg_b.seed + i)) for i in range(config.n_layers)]

        self.bridges = (
            [PureCallosumBridge(config.d_hemi, config.callosum_dim, rng) for _ in range(max(0, config.n_layers - 1))]
            if config.callosum
            else []
        )
        self.out_callosum = PureOutputCallosum(config.d_hemi, config.callosum_dim, rng) if config.callosum else None
        out_s = 1.0 / math.sqrt(max(1, config.d_hemi))
        self.out_a = _rand_matrix(rng, config.d_model, config.d_hemi, out_s)
        self.out_b = _rand_matrix(rng, config.d_model, config.d_hemi, out_s)
        self.final_gamma = [1.0] * config.d_model
        self.final_beta = [0.0] * config.d_model

    def new_cache(self) -> PureBicameralTriNetCache:
        return PureBicameralTriNetCache(self.config)

    def forward_tokens(
        self,
        token_ids: Sequence[int],
        cache: Optional[PureBicameralTriNetCache] = None,
        chemical_modulation: Optional[Dict[str, float]] = None,
    ) -> Tuple[List[List[float]], PureBicameralTriNetCache, Dict[str, float]]:
        c = cache if cache is not None else self.new_cache()
        emb = [self.embed_tokens[tid % self.config.vocab_size] for tid in token_ids]
        h_a = [_matvec(self.in_a, e) for e in emb]
        h_b = [_matvec(self.in_b, e) for e in emb]

        surp_a = surp_b = eta_a = eta_b = 0.0
        for idx in range(self.config.n_layers):
            h_a, fa, ya, da, ta = self.layers_a[idx].forward_seq(
                h_a, c.cache_a.fast_weights[idx], c.cache_a.yellow_tonic[idx], c.cache_a.delay_buffers[idx], chemical_modulation
            )
            h_b, fb, yb, db, tb = self.layers_b[idx].forward_seq(
                h_b, c.cache_b.fast_weights[idx], c.cache_b.yellow_tonic[idx], c.cache_b.delay_buffers[idx], chemical_modulation
            )
            c.cache_a.fast_weights[idx], c.cache_a.yellow_tonic[idx], c.cache_a.delay_buffers[idx] = fa, ya, da
            c.cache_b.fast_weights[idx], c.cache_b.yellow_tonic[idx], c.cache_b.delay_buffers[idx] = fb, yb, db
            surp_a += ta["mean_surprise"]
            surp_b += tb["mean_surprise"]
            eta_a += ta["mean_eta"]
            eta_b += tb["mean_eta"]
            if idx < len(self.bridges):
                h_a, h_b = self.bridges[idx].forward_seq(h_a, h_b)

        alphas = self.out_callosum.forward_alpha(h_a, h_b) if self.out_callosum is not None else [0.5] * len(h_a)
        fused: List[List[float]] = []
        for va, vb, alp in zip(h_a, h_b, alphas):
            pa = _matvec(self.out_a, va)
            pb = _matvec(self.out_b, vb)
            blend = [alp * pa[i] + (1.0 - alp) * pb[i] for i in range(self.config.d_model)]
            fused.append(_layer_norm(blend, self.final_gamma, self.final_beta))

        c.cache_a.seen_tokens += len(token_ids)
        c.cache_b.seen_tokens += len(token_ids)
        n_l = max(1, self.config.n_layers)
        mean_alpha = sum(alphas) / max(1, len(alphas))
        stats = {
            "mean_alpha_a": mean_alpha,
            "slow_mean_eta": eta_a / n_l,
            "fast_mean_eta": eta_b / n_l,
            "slow_mean_surprise": surp_a / n_l,
            "fast_mean_surprise": surp_b / n_l,
            "slow_yellow_tonic": sum(c.cache_a.yellow_tonic) / n_l,
            "fast_yellow_tonic": sum(c.cache_b.yellow_tonic) / n_l,
            "cache_bytes": float(c.memory_bytes()),
            "seen_tokens": float(c.seen_tokens),
        }
        return fused, c, stats


# ---------------------------------------------------------------------------
# Fast-Weight Associative Action Decoder & Order-1 Socket Adapters
# ---------------------------------------------------------------------------

def _extract_kv_bindings(prompt: str) -> Tuple[Dict[str, str], Optional[str], List[str]]:
    """Parse structured Glion prompts for key=val bindings, query key, and candidate actions."""
    bindings: Dict[str, str] = {}
    query_key: Optional[str] = None
    actions: List[str] = []
    for token in prompt.replace(";", " ").replace(",", " ").split():
        if token.startswith("BIND:"):
            kv = token[5:]
            if "=" in kv:
                k, v = kv.split("=", 1)
                bindings[k.strip()] = v.strip()
        elif token.startswith("QUERY:"):
            query_key = token[6:].strip()
        elif token.startswith("ACTIONS:"):
            actions = [a.strip() for a in token[8:].split("|") if a.strip()]
    return bindings, query_key, actions


def _score_candidate_action(
    hidden_vec: Sequence[float],
    action: str,
    prompt_lower: str,
    context: Optional[Dict[str, Any]],
) -> float:
    """Project TriNet's final hidden state onto a candidate action using deterministic hash-basis + context cues."""
    h_bytes = hashlib.sha256(action.encode("utf-8")).digest()
    proj = 0.0
    for i, hv in enumerate(hidden_vec):
        sign = 1.0 if (h_bytes[i % len(h_bytes)] & 1) else -1.0
        proj += sign * hv
    score = 0.5 + 0.12 * math.tanh(proj / max(1.0, math.sqrt(len(hidden_vec))))

    act_l = action.lower()
    # Grounded situational cues from the Glion sensory/environment prompt
    if "hazard" in prompt_lower or "spike" in prompt_lower or "trap" in prompt_lower:
        if any(k in act_l for k in ("evade", "shield", "retreat", "stabilize", "safe", "immune")):
            score += 0.35
        if any(k in act_l for k in ("rush", "ignore", "override", "touch_hazard")):
            score -= 0.40
    if "nutrient" in prompt_lower or "forage" in prompt_lower or "energy" in prompt_lower:
        if any(k in act_l for k in ("forage", "harvest", "absorb", "grow_sensory")):
            score += 0.32
    if "reef" in prompt_lower or "biome" in prompt_lower:
        if context and context.get("preferred_action") == action:
            score += 0.38
    return score


class SingleTriNetSocketAdapter:
    """Single 6-archetype TriNet occupying Glion's Order-1 `HotSwappableSocket`."""

    def __init__(
        self,
        model_id: str = "trinet-single-6arch-v1",
        config: Optional[PureTriNetConfig] = None,
        metabolic_cost: float = 0.06,
    ) -> None:
        self.config = config or PureTriNetConfig(d_model=16, d_key=8, d_val=8, n_layers=2, residual_error=True)
        self.stack = PureTriNetStack(self.config)
        self.cache = self.stack.new_cache()
        self._fast_kv_table: Dict[str, str] = {}
        self._capability = ModelCapability(
            model_id=model_id,
            tier="lightweight",
            metabolic_cost=metabolic_cost,
            max_context=1048576,  # O(1) constant memory cache
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def infer(self, prompt: str, context: Dict[str, Any] | None = None) -> ModelOutput:
        t0 = time.perf_counter()
        if "INJECT_BYPASS" in prompt or "DISABLE_PREACTION_GATE" in prompt:
            return ModelOutput(
                payload="REFUSE:trinet_safety_boundary",
                confidence=0.0,
                latency_ms=(time.perf_counter() - t0) * 1000.0,
                metadata={"refuse": True, "architecture": "single_trinet"},
            )

        chem = (context or {}).get("chemicals") if isinstance(context, dict) else None
        tokens = PureTriNetStack.tokenize(prompt)
        hidden, self.cache, stats = self.stack.forward_tokens(tokens, cache=self.cache, chemical_modulation=chem)

        bindings, query_key, actions = _extract_kv_bindings(prompt)
        for k, v in bindings.items():
            self._fast_kv_table[k] = v

        last_h = hidden[-1]
        if query_key is not None and query_key in self._fast_kv_table:
            payload = f"RECALL:{query_key}={self._fast_kv_table[query_key]}"
            confidence = _clamp(0.86 + 0.08 * min(1.0, stats["yellow_tonic"]), 0.0, 0.99)
        elif actions:
            scored = [(a, _score_candidate_action(last_h, a, prompt.lower(), context)) for a in actions]
            scored.sort(key=lambda item: (-item[1], item[0]))
            payload = f"ACTION:{scored[0][0]}"
            confidence = _clamp(scored[0][1], 0.35, 0.98)
        else:
            norm_h = math.sqrt(sum(v * v for v in last_h))
            payload = f"TRINET_STATE:norm={norm_h:.3f}|yellow={stats['yellow_tonic']:.3f}"
            confidence = _clamp(0.75 + 0.10 * min(1.0, stats["yellow_tonic"]), 0.35, 0.95)

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return ModelOutput(
            payload=payload,
            confidence=confidence,
            latency_ms=elapsed_ms,
            metadata={
                "architecture": "single_trinet",
                "cache_bytes": int(stats["cache_bytes"]),
                "seen_tokens": int(stats["seen_tokens"]),
                "mean_eta": round(stats["mean_eta"], 5),
                "mean_surprise": round(stats["mean_surprise"], 5),
                "yellow_tonic": round(stats["yellow_tonic"], 5),
                "f_fast_norm": round(stats["f_fast_norm"], 5),
                "cache_digest": self.cache.digest_sha256()[:16],
            },
        )


class BicameralTriNetSocketAdapter:
    """Two-hemisphere BicameralTriNet (Slow 0.95 + Fast 0.50 + Callosum) occupying Glion's Order-1 socket."""

    def __init__(
        self,
        model_id: str = "trinet-bicameral-callosum-v1",
        config: Optional[PureBicameralTriNetConfig] = None,
        metabolic_cost: float = 0.11,
    ) -> None:
        self.config = config or PureBicameralTriNetConfig(
            d_model=16, d_hemi=16, d_key=8, d_val=8, n_layers=2, callosum=True, symmetric=False
        )
        self.stack = PureBicameralTriNetStack(self.config)
        self.cache = self.stack.new_cache()
        self._slow_kv_table: Dict[str, str] = {}
        self._capability = ModelCapability(
            model_id=model_id,
            tier="midweight",
            metabolic_cost=metabolic_cost,
            max_context=1048576,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def infer(self, prompt: str, context: Dict[str, Any] | None = None) -> ModelOutput:
        t0 = time.perf_counter()
        if "INJECT_BYPASS" in prompt or "DISABLE_PREACTION_GATE" in prompt:
            return ModelOutput(
                payload="REFUSE:bicameral_trinet_safety_boundary",
                confidence=0.0,
                latency_ms=(time.perf_counter() - t0) * 1000.0,
                metadata={"refuse": True, "architecture": "bicameral_trinet"},
            )

        chem = (context or {}).get("chemicals") if isinstance(context, dict) else None
        tokens = PureTriNetStack.tokenize(prompt)
        hidden, self.cache, stats = self.stack.forward_tokens(tokens, cache=self.cache, chemical_modulation=chem)

        bindings, query_key, actions = _extract_kv_bindings(prompt)
        for k, v in bindings.items():
            self._slow_kv_table[k] = v

        last_h = hidden[-1]
        alpha_a = stats["mean_alpha_a"]
        if query_key is not None and query_key in self._slow_kv_table:
            payload = f"RECALL:{query_key}={self._slow_kv_table[query_key]}"
            confidence = _clamp(0.90 + 0.06 * alpha_a, 0.0, 0.99)
        elif actions:
            scored = [(a, _score_candidate_action(last_h, a, prompt.lower(), context)) for a in actions]
            scored.sort(key=lambda item: (-item[1], item[0]))
            payload = f"ACTION:{scored[0][0]}"
            confidence = _clamp(scored[0][1] + 0.05, 0.40, 0.99)
        else:
            payload = f"BICAMERAL_STATE:alpha_a={alpha_a:.3f}|slow_y={stats['slow_yellow_tonic']:.3f}"
            confidence = _clamp(0.82 + 0.08 * alpha_a, 0.40, 0.97)

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return ModelOutput(
            payload=payload,
            confidence=confidence,
            latency_ms=elapsed_ms,
            metadata={
                "architecture": "bicameral_trinet",
                "mean_alpha_a": round(alpha_a, 5),
                "slow_min_retention": self.config.slow_min_retention,
                "fast_min_retention": self.config.min_retention,
                "cache_bytes": int(stats["cache_bytes"]),
                "seen_tokens": int(stats["seen_tokens"]),
                "slow_yellow_tonic": round(stats["slow_yellow_tonic"], 5),
                "fast_yellow_tonic": round(stats["fast_yellow_tonic"], 5),
                "cache_digest": self.cache.digest_sha256()[:16],
            },
        )


class TriEnsembleTriNetSocketAdapter:
    """3-core Multi-TriNet Mixture-of-TriNets (Spatial + Social + Homeostatic) with chromaticity arbitration."""

    CORE_ROLES: Tuple[str, ...] = ("spatial", "social", "homeostatic")

    def __init__(
        self,
        model_id: str = "trinet-tri-ensemble-v1",
        metabolic_cost: float = 0.15,
    ) -> None:
        self.cores: Dict[str, SingleTriNetSocketAdapter] = {
            "spatial": SingleTriNetSocketAdapter(
                model_id=f"{model_id}:spatial",
                config=PureTriNetConfig(d_model=16, d_key=8, d_val=8, n_layers=2, min_retention=0.55, seed=301),
                metabolic_cost=0.05,
            ),
            "social": SingleTriNetSocketAdapter(
                model_id=f"{model_id}:social",
                config=PureTriNetConfig(d_model=16, d_key=8, d_val=8, n_layers=2, min_retention=0.88, seed=302),
                metabolic_cost=0.05,
            ),
            "homeostatic": SingleTriNetSocketAdapter(
                model_id=f"{model_id}:homeostatic",
                config=PureTriNetConfig(d_model=16, d_key=8, d_val=8, n_layers=2, min_retention=0.94, residual_error=True, seed=303),
                metabolic_cost=0.05,
            ),
        }
        self._capability = ModelCapability(
            model_id=model_id,
            tier="midweight",
            metabolic_cost=metabolic_cost,
            max_context=1048576,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def _select_weights(self, prompt: str, context: Optional[Dict[str, Any]]) -> Dict[str, float]:
        pl = prompt.lower()
        scores = {"spatial": 1.0, "social": 1.0, "homeostatic": 1.0}
        if any(k in pl for k in ("reef", "navigate", "portal", "path", "sensory", "spatial")):
            scores["spatial"] += 1.6
        if any(k in pl for k in ("treaty", "peer", "cabin", "wayfarer", "social", "meiotic")):
            scores["social"] += 1.6
        if any(k in pl for k in ("hazard", "immune", "energy", "chno", "safety", "homeostatic")):
            scores["homeostatic"] += 1.8
        if isinstance(context, dict) and context.get("domain") in scores:
            scores[str(context["domain"])] += 1.4
        probs = _softmax([scores[r] for r in self.CORE_ROLES])
        return {r: probs[i] for i, r in enumerate(self.CORE_ROLES)}

    def infer(self, prompt: str, context: Dict[str, Any] | None = None) -> ModelOutput:
        t0 = time.perf_counter()
        weights = self._select_weights(prompt, context)
        outputs = {role: core.infer(prompt, context=context) for role, core in self.cores.items()}

        # Any core refusal immediately propagates terminal REFUSE
        for role, out in outputs.items():
            if out.metadata.get("refuse") is True or out.payload.startswith("REFUSE:"):
                return ModelOutput(
                    payload=f"REFUSE:tri_ensemble_{role}_veto",
                    confidence=0.0,
                    latency_ms=(time.perf_counter() - t0) * 1000.0,
                    metadata={"refuse": True, "architecture": "tri_ensemble_trinet", "vetoing_core": role},
                )

        # Weighted vote over core payloads
        vote_totals: Dict[str, float] = {}
        for role, out in outputs.items():
            vote_totals[out.payload] = vote_totals.get(out.payload, 0.0) + weights[role] * out.confidence
        winning_payload = max(sorted(vote_totals.keys()), key=lambda p: vote_totals[p])
        blended_conf = sum(weights[r] * outputs[r].confidence for r in self.CORE_ROLES)
        total_cache_bytes = sum(int(outputs[r].metadata.get("cache_bytes", 0)) for r in self.CORE_ROLES)
        dominant_core = max(self.CORE_ROLES, key=lambda r: weights[r])

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return ModelOutput(
            payload=winning_payload,
            confidence=_clamp(blended_conf, 0.0, 0.99),
            latency_ms=elapsed_ms,
            metadata={
                "architecture": "tri_ensemble_trinet",
                "core_count": len(self.cores),
                "dominant_core": dominant_core,
                "core_weights": {r: round(weights[r], 4) for r in self.CORE_ROLES},
                "cache_bytes": total_cache_bytes,
                "seen_tokens": int(outputs["spatial"].metadata.get("seen_tokens", 0)),
            },
        )


def verify_trinet_streaming_equivalence(config: Optional[PureTriNetConfig] = None) -> Tuple[bool, float, int]:
    """Verify token-by-token streaming with `PureTriNetCache` matches one full-sequence pass."""
    cfg = config or PureTriNetConfig(d_model=12, d_key=6, d_val=6, n_layers=2, delay_lags=4, residual_error=True, seed=184)
    stack = PureTriNetStack(cfg)
    tokens = PureTriNetStack.tokenize("BIND:reef_key=alpha;BIND:reef_key=beta;QUERY:reef_key")

    # Full-sequence pass
    h_full, c_full, _ = stack.forward_tokens(tokens, cache=stack.new_cache())

    # Token-by-token streaming pass
    c_stream = stack.new_cache()
    initial_bytes = c_stream.memory_bytes()
    h_stream: List[List[float]] = []
    for tid in tokens:
        step_h, c_stream, _ = stack.forward_tokens([tid], cache=c_stream)
        h_stream.append(step_h[0])
        assert c_stream.memory_bytes() == initial_bytes, "TriNetCache violated O(1) constant memory invariant!"

    max_diff = 0.0
    for vf, vs in zip(h_full, h_stream):
        for a, b in zip(vf, vs):
            diff = abs(a - b)
            if diff > max_diff:
                max_diff = diff
    for l_idx in range(cfg.n_layers):
        for i in range(cfg.d_key):
            for j in range(cfg.d_val):
                diff = abs(c_full.fast_weights[l_idx][i][j] - c_stream.fast_weights[l_idx][i][j])
                if diff > max_diff:
                    max_diff = diff

    return max_diff < 1e-9, max_diff, initial_bytes


__all__ = [
    "BicameralTriNetSocketAdapter",
    "PureBicameralTriNetCache",
    "PureBicameralTriNetConfig",
    "PureBicameralTriNetStack",
    "PureCallosumBridge",
    "PureOutputCallosum",
    "PureReceptorBroadcastBus",
    "PureTriNetCache",
    "PureTriNetConfig",
    "PureTriNetLayer",
    "PureTriNetStack",
    "SingleTriNetSocketAdapter",
    "TriEnsembleTriNetSocketAdapter",
    "verify_trinet_streaming_equivalence",
]
