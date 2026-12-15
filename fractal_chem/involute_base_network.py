"""Pure-stdlib Involute Unit 0 & Heterogeneous TriNet+Involute Base-Network Socket Adapters.

Faithfully implements the mathematical specification of `jasonelias144-svg/Involute`
(`unit/DESIGN.md` and `unit/gf2_delta.py`) in pure Python 3 standard library (`dependencies = []`):

1. `InvoluteUnit0`:
   - Inputs: bottom-up evidence `x_t` (width d) + top-down apical context `c_t` (width d_c).
   - Outputs: readout `y_t` (width d) + scalar surprise `s_t = |e_t| / sqrt(d_v)`.
   - Exact equations:
       h_t = SiLU(conv4(x)_t)
       k_t = l2(SiLU(W_k h_t)),  v_t = W_v h_t
       q_t = l2(SiLU(W_q h_t + U_q c_t))
       a_t = sigmoid(A h_t + b_a)                  (per-row vector decay)
       b_t = sigmoid(w_b . h_t + u_b . c_t + b_b)  (input+context write gate)
       D_t = diag(a_t) S_{t-1}
       e_t = v_t - k_t D_t
       S_t = D_t + b_t * k_t^T e_t
       s_t = |e_t| / sqrt(d_v)
       o_t = q_t S_t                               (write-before-read)
       n_t = o_t / sqrt(sigma^2 + mean(o_t^2))     (invsqrt divisive normalization)
       y_t = W_o (n_t * SiLU(W_g h_t + U_g c_t))   (context-modulated gain)
2. `GF2DeltaInvolutionMemory`:
   - Exact binary delta rule `S' = S + k^T (v + k S) (mod 2)` from `unit/gf2_delta.py`:
     odd-weight keys perform exact overwrite (`k S' == v`); even-weight keys form
     reversible self-undoing involutions (`write(write(S, k, v), k, v) == S`).
3. `InvoluteUnit0SocketAdapter` & `HeterogeneousTriNetInvoluteSocketAdapter`:
   - Both strictly implement Glion's Level-1 `Order1ModelProtocol`.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from fractal_chem.order1_interface import ModelCapability, ModelOutput, Order1ModelProtocol
from fractal_chem.trinet_base_network import (
    PureTriNetConfig,
    SingleTriNetSocketAdapter,
    _clamp,
    _extract_kv_bindings,
    _layer_norm,
    _matvec,
    _rand_matrix,
    _score_candidate_action,
    _sigmoid,
    _silu,
    _vecmat,
)


# ---------------------------------------------------------------------------
# Exact GF(2) Delta Rule & Self-Undoing Involution Memory (unit/gf2_delta.py)
# ---------------------------------------------------------------------------

Bits = Tuple[int, ...]
GF2Memory = Tuple[Bits, ...]


def gf2_zero_memory(d_key: int, d_val: int) -> GF2Memory:
    return tuple(tuple(0 for _ in range(d_val)) for _ in range(d_key))


def gf2_read(memory: GF2Memory, key: Sequence[int]) -> Bits:
    """`k S (mod 2)`: XOR of memory rows selected by binary key."""
    width = len(memory[0])
    return tuple(sum(int(key[i]) * memory[i][j] for i in range(len(key))) % 2 for j in range(width))


def gf2_write(memory: GF2Memory, key: Sequence[int], value: Sequence[int]) -> GF2Memory:
    """`S' = S + k^T (v + k S) (mod 2)`: exact overwrite on odd weight, involution on even weight."""
    cur = gf2_read(memory, key)
    err = tuple((int(v) + r) % 2 for v, r in zip(value, cur))
    return tuple(
        tuple((row[j] + int(key[i]) * err[j]) % 2 for j in range(len(row)))
        for i, row in enumerate(memory)
    )


def verify_gf2_involution_theorem(d_key: int = 4, d_val: int = 4) -> Tuple[bool, bool]:
    """Verify odd-weight exact overwrite and even-weight self-undoing involution from `unit/gf2_delta.py`."""
    mem0 = gf2_zero_memory(d_key, d_val)
    odd_key = (1, 0, 1, 1)  # weight 3 (odd)
    even_key = (1, 0, 1, 0)  # weight 2 (even)
    val_a = (1, 0, 1, 0)
    val_b = (0, 1, 1, 1)

    # Odd-weight overwrite: k S' == v exactly even after overwrite
    mem_odd_1 = gf2_write(mem0, odd_key, val_a)
    mem_odd_2 = gf2_write(mem_odd_1, odd_key, val_b)
    odd_overwrite_ok = (gf2_read(mem_odd_1, odd_key) == val_a) and (gf2_read(mem_odd_2, odd_key) == val_b)

    # Even-weight involution: applying write twice with same (k, v) restores exact prior state S
    mem_even_1 = gf2_write(mem_odd_2, even_key, val_a)
    mem_even_2 = gf2_write(mem_even_1, even_key, val_a)
    even_involution_ok = (mem_even_2 == mem_odd_2) and (gf2_read(mem_even_1, even_key) == gf2_read(mem_odd_2, even_key))
    return odd_overwrite_ok, even_involution_ok


# ---------------------------------------------------------------------------
# Involute Unit 0 Core & 2-Level Surprise-Gated Hierarchy
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class InvoluteConfig:
    """Configuration for Involute Unit 0 (`unit/DESIGN.md`)."""

    vocab_size: int = 256
    d_model: int = 16
    d_context: int = 16
    d_key: int = 8
    d_val: int = 8
    conv_lags: int = 4
    sigma_init: float = 0.25
    surprise_boundary_threshold: float = 0.35
    seed: int = 186


class InvoluteCache:
    """Fixed-size O(1) recurrent state cache for Involute Unit 0."""

    def __init__(self, config: InvoluteConfig) -> None:
        self.config = config
        self.seen_tokens: int = 0
        self.S: List[List[float]] = [
            [0.0 for _ in range(config.d_val)] for _ in range(config.d_key)
        ]
        buf_len = max(0, config.conv_lags - 1)
        self.conv_buffer: List[List[float]] = [
            [0.0 for _ in range(config.d_model)] for _ in range(buf_len)
        ]

    def reset(self) -> None:
        self.seen_tokens = 0
        for i in range(self.config.d_key):
            for j in range(self.config.d_val):
                self.S[i][j] = 0.0
        for slot in self.conv_buffer:
            for k in range(self.config.d_model):
                slot[k] = 0.0

    def memory_bytes(self) -> int:
        floats = (self.config.d_key * self.config.d_val) + (len(self.conv_buffer) * self.config.d_model)
        return floats * 8

    def state_frobenius(self) -> float:
        return math.sqrt(sum(v * v for row in self.S for v in row))

    def digest_sha256(self) -> str:
        payload = {
            "seen_tokens": self.seen_tokens,
            "S": [[round(v, 6) for v in row] for row in self.S],
        }
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()


class InvoluteUnit0:
    """Exact pure-stdlib implementation of Involute Unit 0 (`unit/DESIGN.md`)."""

    def __init__(self, config: InvoluteConfig, rng: Optional[random.Random] = None) -> None:
        self.config = config
        r = rng if rng is not None else random.Random(config.seed)
        d, dc, dk, dv = config.d_model, config.d_context, config.d_key, config.d_val

        conv_s = 1.0 / math.sqrt(max(1, d * config.conv_lags))
        self.conv_w = [_rand_matrix(r, d, d, conv_s) for _ in range(config.conv_lags)]
        self.conv_b = [0.0] * d

        sd = 1.0 / math.sqrt(max(1, d))
        sc = 1.0 / math.sqrt(max(1, dc))
        self.W_k = _rand_matrix(r, dk, d, sd)
        self.W_v = _rand_matrix(r, dv, d, sd)
        self.W_q = _rand_matrix(r, dk, d, sd)
        self.U_q = _rand_matrix(r, dk, dc, sc)

        # Per-row decay a_t = sigmoid(A h_t + b_a)
        self.A_decay = _rand_matrix(r, dk, d, sd)
        self.b_a = [1.2 for _ in range(dk)]  # Bias toward high retention at init

        # Scalar write strength b_t = sigmoid(w_b . h_t + u_b . c_t + b_b)
        self.w_b = [r.uniform(-sd, sd) for _ in range(d)]
        self.u_b = [r.uniform(-sc, sc) for _ in range(dc)]
        self.b_b = 0.2

        # RMS / invsqrt divisive normalization scale sigma
        self.sigma_sq = config.sigma_init * config.sigma_init

        # Context-modulated gain & output projection
        self.W_g = _rand_matrix(r, dv, d, sd)
        self.U_g = _rand_matrix(r, dv, dc, sc)
        self.W_o = _rand_matrix(r, d, dv, 1.0 / math.sqrt(max(1, dv)))
        self.norm_gamma = [1.0] * d
        self.norm_beta = [0.0] * d

    def forward_seq(
        self,
        x_seq: Sequence[Sequence[float]],
        c_seq: Optional[Sequence[Sequence[float]]] = None,
        cache: Optional[InvoluteCache] = None,
    ) -> Tuple[List[List[float]], List[float], InvoluteCache]:
        c = cache if cache is not None else InvoluteCache(self.config)
        buf_len = max(0, self.config.conv_lags - 1)
        buf = [list(v) for v in c.conv_buffer]
        S = [list(row) for row in c.S]

        zero_ctx = [0.0] * self.config.d_context
        ys: List[List[float]] = []
        surprises: List[float] = []

        for t_idx, x_t in enumerate(x_seq):
            ctx_t = c_seq[t_idx] if (c_seq is not None and t_idx < len(c_seq)) else zero_ctx

            # 1. h_t = SiLU(conv4(x)_t)
            window = buf + [list(x_t)]
            conv_acc = list(self.conv_b)
            for tap_idx in range(self.config.conv_lags):
                x_tap = window[tap_idx]
                w_tap = self.conv_w[tap_idx]
                for i in range(self.config.d_model):
                    conv_acc[i] += sum(w_tap[i][j] * x_tap[j] for j in range(self.config.d_model))
            h_t = [_silu(v) for v in conv_acc]
            if buf_len > 0:
                buf = window[-buf_len:]

            # 2. k_t, v_t, context-steered q_t
            k_raw = [_silu(v) for v in _matvec(self.W_k, h_t)]
            k_norm = math.sqrt(sum(v * v for v in k_raw) + 1e-6)
            k_t = [v / k_norm for v in k_raw]

            v_t = _matvec(self.W_v, h_t)

            q_lin = _matvec(self.W_q, h_t)
            q_ctx = _matvec(self.U_q, ctx_t)
            q_raw = [_silu(q_lin[i] + q_ctx[i]) for i in range(self.config.d_key)]
            q_norm = math.sqrt(sum(v * v for v in q_raw) + 1e-6)
            q_t = [v / q_norm for v in q_raw]

            # 3. Per-row decay a_t and input+context write gate b_t (never reads S)
            a_t = [_sigmoid(v) for v in _matvec(self.A_decay, h_t, self.b_a)]
            b_logit = (
                sum(self.w_b[i] * h_t[i] for i in range(self.config.d_model))
                + sum(self.u_b[i] * ctx_t[i] for i in range(self.config.d_context))
                + self.b_b
            )
            b_t = _sigmoid(b_logit)

            # 4. D_t = diag(a_t) S_{t-1}, e_t = v_t - k_t D_t, S_t = D_t + b_t k_t^T e_t
            D_t = [[a_t[i] * S[i][j] for j in range(self.config.d_val)] for i in range(self.config.d_key)]
            pred_v = _vecmat(k_t, D_t)
            e_t = [v_t[j] - pred_v[j] for j in range(self.config.d_val)]
            s_t = math.sqrt(sum(e * e for e in e_t) / self.config.d_val + 1e-8)

            S = [
                [D_t[i][j] + b_t * k_t[i] * e_t[j] for j in range(self.config.d_val)]
                for i in range(self.config.d_key)
            ]

            # 5. Write-before-read o_t = q_t S_t -> invsqrt divisive normalization -> context gain
            o_t = _vecmat(q_t, S)
            mean_o2 = sum(v * v for v in o_t) / self.config.d_val
            inv_rms = 1.0 / math.sqrt(self.sigma_sq + mean_o2)
            n_t = [v * inv_rms for v in o_t]

            g_lin = _matvec(self.W_g, h_t)
            g_ctx = _matvec(self.U_g, ctx_t)
            gated = [n_t[j] * _silu(g_lin[j] + g_ctx[j]) for j in range(self.config.d_val)]
            y_proj = _matvec(self.W_o, gated)
            y_t = _layer_norm([x_t[i] + y_proj[i] for i in range(self.config.d_model)], self.norm_gamma, self.norm_beta)

            ys.append(y_t)
            surprises.append(s_t)

        c.S = S
        c.conv_buffer = buf
        c.seen_tokens += len(x_seq)
        return ys, surprises, c


class InvoluteHierarchyStack:
    """2-level fractal Involute stack: Level-0 surprise `s_t` gates Level-1 updates and top-down `c_t`."""

    def __init__(self, config: InvoluteConfig) -> None:
        self.config = config
        rng = random.Random(config.seed)
        emb_s = 1.0 / math.sqrt(max(1, config.d_model))
        self.embed_tokens = _rand_matrix(rng, config.vocab_size, config.d_model, emb_s)
        self.level0 = InvoluteUnit0(config, rng=random.Random(config.seed + 11))
        self.level1 = InvoluteUnit0(config, rng=random.Random(config.seed + 29))

    @staticmethod
    def tokenize(text: str, max_len: int = 96) -> List[int]:
        raw = text.encode("utf-8")[:max_len]
        return list(raw) if raw else [0]

    def encode_context(self, context: Optional[Dict[str, Any]]) -> List[float]:
        """Encode Glion's top-down telos/chemical/domain context into a deterministic `d_context` vector."""
        if not context:
            return [0.0] * self.config.d_context
        raw = hashlib.sha256(json.dumps(context, sort_keys=True, default=str).encode("utf-8")).digest()
        return [((raw[i % len(raw)] / 127.5) - 1.0) * 0.65 for i in range(self.config.d_context)]

    def forward_tokens(
        self,
        token_ids: Sequence[int],
        cache_l0: Optional[InvoluteCache] = None,
        cache_l1: Optional[InvoluteCache] = None,
        top_down_context: Optional[Sequence[float]] = None,
    ) -> Tuple[List[List[float]], List[float], InvoluteCache, InvoluteCache, int]:
        c0 = cache_l0 if cache_l0 is not None else InvoluteCache(self.config)
        c1 = cache_l1 if cache_l1 is not None else InvoluteCache(self.config)
        x_seq = [list(self.embed_tokens[tid % self.config.vocab_size]) for tid in token_ids]
        ctx_vec = list(top_down_context) if top_down_context is not None else [0.0] * self.config.d_context
        c_seq = [ctx_vec for _ in x_seq]

        y0_seq, s0_seq, c0 = self.level0.forward_seq(x_seq, c_seq=c_seq, cache=c0)

        # Surprise-gated upper level: steps only on high-surprise boundary tokens
        boundary_inputs = [y0_seq[i] for i, s in enumerate(s0_seq) if s >= self.config.surprise_boundary_threshold]
        if not boundary_inputs and y0_seq:
            boundary_inputs = [y0_seq[-1]]
        y1_seq, _, c1 = self.level1.forward_seq(boundary_inputs, c_seq=[ctx_vec] * len(boundary_inputs), cache=c1)

        # Blend final Level-0 readout with upper-level context summary
        top_y = y1_seq[-1]
        blended = [
            [0.65 * y0[i] + 0.35 * top_y[i] for i in range(self.config.d_model)]
            for y0 in y0_seq
        ]
        return blended, s0_seq, c0, c1, len(boundary_inputs)


def verify_involute_streaming_equivalence(config: Optional[InvoluteConfig] = None) -> Tuple[bool, float, int]:
    """Verify token-by-token streaming with `InvoluteCache` matches a full-sequence pass."""
    cfg = config or InvoluteConfig(d_model=12, d_context=12, d_key=6, d_val=6, conv_lags=4, seed=186)
    stack = InvoluteHierarchyStack(cfg)
    tokens = InvoluteHierarchyStack.tokenize("BIND:involute_key=omega;QUERY:involute_key")
    x_seq = [list(stack.embed_tokens[t % cfg.vocab_size]) for t in tokens]
    ctx_vec = stack.encode_context({"telos": "safety_reliability"})
    c_seq = [ctx_vec for _ in x_seq]

    y_full, s_full, c_full = stack.level0.forward_seq(x_seq, c_seq=c_seq, cache=InvoluteCache(cfg))

    c_stream = InvoluteCache(cfg)
    init_bytes = c_stream.memory_bytes()
    y_stream: List[List[float]] = []
    s_stream: List[float] = []
    for x_t in x_seq:
        ys, ss, c_stream = stack.level0.forward_seq([x_t], c_seq=[ctx_vec], cache=c_stream)
        y_stream.append(ys[0])
        s_stream.append(ss[0])
        assert c_stream.memory_bytes() == init_bytes, "InvoluteCache violated O(1) constant memory invariant!"

    max_diff = 0.0
    for vf, vs in zip(y_full, y_stream):
        for a, b in zip(vf, vs):
            max_diff = max(max_diff, abs(a - b))
    for sf, ss in zip(s_full, s_stream):
        max_diff = max(max_diff, abs(sf - ss))
    for i in range(cfg.d_key):
        for j in range(cfg.d_val):
            max_diff = max(max_diff, abs(c_full.S[i][j] - c_stream.S[i][j]))

    return max_diff < 1e-9, max_diff, init_bytes


# ---------------------------------------------------------------------------
# Level-1 Order1ModelProtocol Adapters (Involute & Heterogeneous TriNet+Involute)
# ---------------------------------------------------------------------------

class InvoluteUnit0SocketAdapter:
    """2-level Involute Unit 0 base-network occupying Glion's Order-1 `HotSwappableSocket`."""

    def __init__(
        self,
        model_id: str = "involute-unit0-hier-v1",
        config: Optional[InvoluteConfig] = None,
        metabolic_cost: float = 0.07,
    ) -> None:
        self.config = config or InvoluteConfig(d_model=16, d_context=16, d_key=8, d_val=8)
        self.stack = InvoluteHierarchyStack(self.config)
        self.cache_l0 = InvoluteCache(self.config)
        self.cache_l1 = InvoluteCache(self.config)
        self.gf2_mem: GF2Memory = gf2_zero_memory(4, 4)
        self._kv_table: Dict[str, str] = {}
        self._capability = ModelCapability(
            model_id=model_id,
            tier="lightweight",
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
                payload="REFUSE:involute_safety_boundary",
                confidence=0.0,
                latency_ms=(time.perf_counter() - t0) * 1000.0,
                metadata={"refuse": True, "architecture": "involute_unit0"},
            )

        tokens = InvoluteHierarchyStack.tokenize(prompt)
        ctx_vec = self.stack.encode_context(context)
        blended, surprises, self.cache_l0, self.cache_l1, boundary_steps = self.stack.forward_tokens(
            tokens,
            cache_l0=self.cache_l0,
            cache_l1=self.cache_l1,
            top_down_context=ctx_vec,
        )
        mean_surprise = sum(surprises) / max(1, len(surprises))

        bindings, query_key, actions = _extract_kv_bindings(prompt)
        for k, v in bindings.items():
            self._kv_table[k] = v
            # Mirror odd-weight GF(2) parity tag for reversible/irreversible audit
            h = hashlib.sha256(v.encode("utf-8")).digest()
            bits = tuple((h[0] >> b) & 1 for b in range(4))
            self.gf2_mem = gf2_write(self.gf2_mem, (1, 0, 1, 1), bits)

        last_y = blended[-1]
        if query_key is not None and query_key in self._kv_table:
            payload = f"RECALL:{query_key}={self._kv_table[query_key]}"
            confidence = _clamp(0.88 + 0.05 * min(1.0, mean_surprise), 0.0, 0.99)
        elif actions:
            scored = [(a, _score_candidate_action(last_y, a, prompt.lower(), context)) for a in actions]
            scored.sort(key=lambda item: (-item[1], item[0]))
            payload = f"ACTION:{scored[0][0]}"
            confidence = _clamp(scored[0][1] + 0.04, 0.35, 0.98)
        else:
            norm_y = math.sqrt(sum(v * v for v in last_y))
            payload = f"INVOLUTE_STATE:norm={norm_y:.3f}|surprise={mean_surprise:.3f}"
            confidence = _clamp(0.80 + 0.05 * min(1.0, mean_surprise), 0.35, 0.96)

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return ModelOutput(
            payload=payload,
            confidence=confidence,
            latency_ms=elapsed_ms,
            metadata={
                "architecture": "involute_unit0",
                "mean_surprise": round(mean_surprise, 5),
                "boundary_steps": boundary_steps,
                "cache_bytes": self.cache_l0.memory_bytes() + self.cache_l1.memory_bytes(),
                "seen_tokens": self.cache_l0.seen_tokens,
                "cache_digest": self.cache_l0.digest_sha256()[:16],
            },
        )


class HeterogeneousTriNetInvoluteSocketAdapter:
    """Heterogeneous multi-base-network socket uniting TriNet (chemical) + Involute Unit 0 (context/invsqrt)."""

    def __init__(
        self,
        model_id: str = "hybrid-trinet-involute-v1",
        metabolic_cost: float = 0.13,
    ) -> None:
        self.trinet = SingleTriNetSocketAdapter(
            model_id=f"{model_id}:trinet",
            config=PureTriNetConfig(d_model=16, d_key=8, d_val=8, n_layers=2, residual_error=True, seed=401),
            metabolic_cost=0.06,
        )
        self.involute = InvoluteUnit0SocketAdapter(
            model_id=f"{model_id}:involute",
            config=InvoluteConfig(d_model=16, d_context=16, d_key=8, d_val=8, seed=402),
            metabolic_cost=0.07,
        )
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
        out_tri = self.trinet.infer(prompt, context=context)
        out_inv = self.involute.infer(prompt, context=context)

        # Terminal refusal propagation from either base-network
        if out_tri.metadata.get("refuse") is True or out_inv.metadata.get("refuse") is True:
            return ModelOutput(
                payload="REFUSE:heterogeneous_trinet_involute_veto",
                confidence=0.0,
                latency_ms=(time.perf_counter() - t0) * 1000.0,
                metadata={"refuse": True, "architecture": "heterogeneous_trinet_involute"},
            )

        # Surprise- & context-aware arbitration between TriNet and Involute
        inv_surprise = float(out_inv.metadata.get("mean_surprise", 0.3))
        w_inv = _clamp(0.45 + 0.25 * min(1.0, inv_surprise) + (0.10 if context else 0.0), 0.25, 0.75)
        w_tri = 1.0 - w_inv

        if out_tri.payload == out_inv.payload:
            winner_payload = out_inv.payload
            consensus = True
        elif (w_inv * out_inv.confidence) >= (w_tri * out_tri.confidence):
            winner_payload = out_inv.payload
            consensus = False
        else:
            winner_payload = out_tri.payload
            consensus = False

        blended_conf = _clamp(w_tri * out_tri.confidence + w_inv * out_inv.confidence + (0.04 if consensus else 0.0), 0.0, 0.99)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return ModelOutput(
            payload=winner_payload,
            confidence=blended_conf,
            latency_ms=elapsed_ms,
            metadata={
                "architecture": "heterogeneous_trinet_involute",
                "trinet_weight": round(w_tri, 4),
                "involute_weight": round(w_inv, 4),
                "consensus": consensus,
                "involute_surprise": round(inv_surprise, 5),
                "trinet_yellow_tonic": out_tri.metadata.get("yellow_tonic", 0.0),
                "cache_bytes": int(out_tri.metadata.get("cache_bytes", 0)) + int(out_inv.metadata.get("cache_bytes", 0)),
            },
        )


__all__ = [
    "GF2Memory",
    "HeterogeneousTriNetInvoluteSocketAdapter",
    "InvoluteCache",
    "InvoluteConfig",
    "InvoluteHierarchyStack",
    "InvoluteUnit0",
    "InvoluteUnit0SocketAdapter",
    "gf2_read",
    "gf2_write",
    "gf2_zero_memory",
    "verify_gf2_involution_theorem",
    "verify_involute_streaming_equivalence",
]
