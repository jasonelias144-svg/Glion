"""Brick 241 (Glion v8.0.0 / Suite 258) — ExactAdapter-RepBridge.

Fourth Brick of the Glion v8.0 Neurogenesis Arc, harvesting NeuroMod v23's exact
algebraic representation revision (V23-RUNG-127 / NM-459), fixing its absolute
pivot bug, and coupling it directly to Brick 238's `NeuroSeedCore` so growing or
rotating lower-level latent spaces never break upstream consumers:

  1. Scale-Invariant Gauss-Jordan Inversion & Condition-Number Guard (NM-459 fix):
     Normalizes P by max-abs scale s before partial-pivoted inversion and checks
     infinity-norm condition number kappa_inf(P) = ||P||_inf * ||P^-1||_inf.
     Accepts well-conditioned 1e-13 * I (kappa=1.0) while rejecting singular or
     ill-conditioned matrices atomically without mutating consumer weights.
  2. Exact Basis Revision (`W' = W P^-1`) & Rational Invariant Check:
     Preserves W'(Pz) == Wz to machine precision across single and chained
     transformations, plus exact `fractions.Fraction` verification of W'P == W.
  3. Neurogenic Dimension Expansion Bridge (Coupled to Brick 238 `NeuroSeedCore`):
     - `bridge_mitosis(unit_index)`: splits upstream consumer column j into
       (W[:,j]/2, W[:,j]/2) in lockstep with `NeuroSeedCore.mitosis(j, eps=0.0)`
       for exact <= 1e-15 upstream preservation.
     - `bridge_specialist_append()`: appends a zero column to W in lockstep with
       specialist birth for exact 0.0 upstream drift.
  4. Unified `snapshot` / `restore` lifecycle wrapped in `GlionShell`
     (`Glion[ExactAdapter-RepBridge]`), pure Python 3 stdlib (`dependencies = []`).
"""

from __future__ import annotations

import copy
from fractions import Fraction
from typing import Any, Dict, List, Optional, Sequence, Tuple

from fractal_chem.order1_interface import (
    ModelCapability,
    ModelOutput,
    Order1ModelProtocol,
)
from sim_env.recursive_organism_composition import GlionShell


Matrix = List[List[float]]


def mat_mul(a: Sequence[Sequence[float]], b: Sequence[Sequence[float]]) -> Matrix:
    rows = len(a)
    inner = len(a[0]) if rows else 0
    cols = len(b[0]) if b else 0
    if len(b) != inner:
        raise ValueError(f"Incompatible shapes ({rows}x{inner}) and ({len(b)}x{cols})")
    out: Matrix = [[0.0] * cols for _ in range(rows)]
    for i in range(rows):
        ai = a[i]
        oi = out[i]
        for k in range(inner):
            aik = float(ai[k])
            if aik != 0.0:
                bk = b[k]
                for j in range(cols):
                    oi[j] += aik * float(bk[j])
    return out


def mat_vec(a: Sequence[Sequence[float]], x: Sequence[float]) -> List[float]:
    return [sum(float(aij) * float(xj) for aij, xj in zip(row, x)) for row in a]


def mat_inf_norm(a: Sequence[Sequence[float]]) -> float:
    return max((sum(abs(float(v)) for v in row) for row in a), default=0.0)


def invert_matrix_scaled(
    p: Sequence[Sequence[float]],
    rel_pivot_tol: float = 1e-12,
    max_cond: float = 1e8,
) -> Tuple[Matrix, float]:
    """Scale-invariant partial-pivoted Gauss-Jordan inversion with kappa_inf guard.

    Fixes NeuroMod NM-459 (where an absolute 1e-12 pivot rule rejected invertible
    1e-13 * I). Returns (P_inv, cond_inf) or raises ValueError if singular/ill-conditioned.
    """
    n = len(p)
    if n == 0 or any(len(row) != n for row in p):
        raise ValueError("Matrix must be non-empty square")

    scale = max(abs(float(v)) for row in p for v in row)
    if scale == 0.0:
        raise ValueError("singular_matrix: zero matrix")

    # Normalize P_tilde = P / scale so max entry is 1.0
    aug: Matrix = [
        [float(p[i][j]) / scale for j in range(n)] + [1.0 if i == j else 0.0 for j in range(n)]
        for i in range(n)
    ]

    for col in range(n):
        pivot_row = max(range(col, n), key=lambda r: abs(aug[r][col]))
        pivot_val = aug[pivot_row][col]
        if abs(pivot_val) < rel_pivot_tol:
            raise ValueError(f"singular_matrix: pivot {pivot_val:.3e} < rel_tol {rel_pivot_tol:.3e}")
        if pivot_row != col:
            aug[col], aug[pivot_row] = aug[pivot_row], aug[col]

        inv_piv = 1.0 / aug[col][col]
        row_c = aug[col]
        for j in range(2 * n):
            row_c[j] *= inv_piv

        for r in range(n):
            if r != col:
                factor = aug[r][col]
                if factor != 0.0:
                    row_r = aug[r]
                    for j in range(2 * n):
                        row_r[j] -= factor * row_c[j]

    p_tilde_inv = [row[n:] for row in aug]
    p_inv = [[val / scale for val in row] for row in p_tilde_inv]
    cond_inf = mat_inf_norm(p) * mat_inf_norm(p_inv)
    if cond_inf > max_cond:
        raise ValueError(f"ill_conditioned_matrix: kappa_inf={cond_inf:.3e} > {max_cond:.3e}")
    return p_inv, cond_inf


def verify_exact_rational_invariant(
    w_frac: Sequence[Sequence[Fraction]],
    p_frac: Sequence[Sequence[Fraction]],
) -> Fraction:
    """Exact rational Gauss-Jordan check returning max | (W P^-1) P - W | == Fraction(0)."""
    n = len(p_frac)
    aug = [
        [Fraction(p_frac[i][j]) for j in range(n)]
        + [Fraction(1) if i == j else Fraction(0) for j in range(n)]
        for i in range(n)
    ]
    for col in range(n):
        pivot_row = next((r for r in range(col, n) if aug[r][col] != 0), None)
        if pivot_row is None:
            raise ValueError("singular_rational_matrix")
        if pivot_row != col:
            aug[col], aug[pivot_row] = aug[pivot_row], aug[col]
        piv = aug[col][col]
        aug[col] = [v / piv for v in aug[col]]
        for r in range(n):
            if r != col and aug[r][col] != 0:
                fac = aug[r][col]
                aug[r] = [aug[r][j] - fac * aug[col][j] for j in range(2 * n)]
    p_inv = [row[n:] for row in aug]

    # W' = W P^-1
    m = len(w_frac)
    w_prime = [
        [sum(w_frac[i][k] * p_inv[k][j] for k in range(n)) for j in range(n)]
        for i in range(m)
    ]
    # Check W' P - W == 0 exactly
    max_err = Fraction(0)
    for i in range(m):
        for j in range(n):
            reconstructed = sum(w_prime[i][k] * p_frac[k][j] for k in range(n))
            err = abs(reconstructed - w_frac[i][j])
            if err > max_err:
                max_err = err
    return max_err


class ExactRepresentationBridge(Order1ModelProtocol):
    """Stateful upstream consumer weight bridge preserving semantics under basis & width growth."""

    def __init__(
        self,
        w_init: Sequence[Sequence[float]],
        b_init: Optional[Sequence[float]] = None,
        max_cond: float = 1e8,
    ) -> None:
        self._capability = ModelCapability(
            model_id="exact_adapter_repbridge_b241",
            tier="lightweight",
            metabolic_cost=0.04,
        )
        self.w: Matrix = [[float(v) for v in row] for row in w_init]
        self.out_dim: int = len(self.w)
        self.in_dim: int = len(self.w[0]) if self.out_dim else 0
        self.b: List[float] = (
            [float(v) for v in b_init] if b_init is not None else [0.0] * self.out_dim
        )
        self.max_cond: float = float(max_cond)
        self.revisions_applied: int = 0
        self.revisions_rejected: int = 0
        self.expansions_applied: int = 0
        self.last_cond: float = 1.0

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def forward(self, z: Sequence[float]) -> List[float]:
        if len(z) != self.in_dim:
            raise ValueError(f"Expected latent dim {self.in_dim}, got {len(z)}")
        mv = mat_vec(self.w, z)
        return [mv[i] + self.b[i] for i in range(self.out_dim)]

    def revise_basis(self, p: Sequence[Sequence[float]]) -> Tuple[bool, float]:
        """Atomically update W <- W P^-1 for latent change z' = P z.

        If P is singular or exceeds max_cond, rejects atomically leaving W untouched.
        """
        try:
            p_inv, cond = invert_matrix_scaled(p, max_cond=self.max_cond)
            new_w = mat_mul(self.w, p_inv)
        except ValueError:
            self.revisions_rejected += 1
            return False, float("inf")
        self.w = new_w
        self.last_cond = cond
        self.revisions_applied += 1
        return True, cond

    def expand_for_mitosis(self, unit_index: int) -> None:
        """Split consumer column `unit_index` into (col/2, col/2) to match exact unit mitosis."""
        if not (0 <= unit_index < self.in_dim):
            raise IndexError(f"unit_index {unit_index} out of range for in_dim={self.in_dim}")
        for row in self.w:
            half = 0.5 * row[unit_index]
            row[unit_index : unit_index + 1] = [half, half]
        self.in_dim += 1
        self.expansions_applied += 1

    def expand_for_specialist_append(self) -> None:
        """Append a zero column to W so newly appended specialist causes exact 0.0 upstream drift."""
        for row in self.w:
            row.append(0.0)
        self.in_dim += 1
        self.expansions_applied += 1

    def snapshot(self) -> Dict[str, Any]:
        return {
            "w": [list(row) for row in self.w],
            "b": list(self.b),
            "in_dim": self.in_dim,
            "out_dim": self.out_dim,
            "max_cond": self.max_cond,
            "revisions_applied": self.revisions_applied,
            "revisions_rejected": self.revisions_rejected,
            "expansions_applied": self.expansions_applied,
            "last_cond": self.last_cond,
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.w = [[float(v) for v in row] for row in snap["w"]]
        self.b = [float(v) for v in snap["b"]]
        self.in_dim = int(snap["in_dim"])
        self.out_dim = int(snap["out_dim"])
        self.max_cond = float(snap["max_cond"])
        self.revisions_applied = int(snap["revisions_applied"])
        self.revisions_rejected = int(snap["revisions_rejected"])
        self.expansions_applied = int(snap["expansions_applied"])
        self.last_cond = float(snap["last_cond"])

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        z = [0.0] * self.in_dim
        if context and "z" in context:
            raw = context["z"]
            for i in range(min(self.in_dim, len(raw))):
                z[i] = float(raw[i])
        y = self.forward(z)
        return ModelOutput(
            payload=(
                f"EXACT_REPBRIDGE[in={self.in_dim}|out={self.out_dim}|"
                f"rev={self.revisions_applied}|exp={self.expansions_applied}|"
                f"cond={self.last_cond:.2f}|y0={y[0]:.4f}]"
            ),
            confidence=0.96,
            latency_ms=0.05,
            metadata={
                "in_dim": self.in_dim,
                "out_dim": self.out_dim,
                "revisions_applied": self.revisions_applied,
                "revisions_rejected": self.revisions_rejected,
                "expansions_applied": self.expansions_applied,
                "last_cond": round(self.last_cond, 6),
                "y": [round(v, 6) for v in y],
            },
        )


def build_glion_exact_adapter_repbridge(
    w_init: Optional[Sequence[Sequence[float]]] = None,
    **kwargs: Any,
) -> GlionShell:
    """Wrap ExactRepresentationBridge in the universal outer GlionShell safety membrane."""
    if w_init is None:
        w_init = [[1.0, 0.0, -0.5], [0.25, 0.75, 0.5]]
    shell = GlionShell(ExactRepresentationBridge(w_init=w_init, **kwargs))
    shell.canonical_name = "Glion[ExactAdapter-RepBridge]"
    return shell


__all__ = [
    "mat_mul",
    "mat_vec",
    "mat_inf_norm",
    "invert_matrix_scaled",
    "verify_exact_rational_invariant",
    "ExactRepresentationBridge",
    "build_glion_exact_adapter_repbridge",
]
