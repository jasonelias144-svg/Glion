"""Atomic chemical operators and non-commutative syntactic compositions."""

from __future__ import annotations

from typing import Iterable


class ModulationAlgebra:
    """Implements Gamma (gain), Theta (threshold), Sigma (shunting), and Pi (plasticity)."""

    @staticmethod
    def gain(score: float, g: float) -> float:
        return g * score

    @staticmethod
    def threshold(score: float, theta: float) -> float:
        return max(0.0, score - theta)

    @staticmethod
    def lateral_suppress(score: float, peer_activations: Iterable[float], lam: float) -> float:
        total_peer = sum(max(0.0, a) for a in peer_activations)
        return score / (1.0 + lam * total_peer)

    @staticmethod
    def plasticity_gate(weight: float, delta: float, eta: float) -> float:
        return weight + eta * delta

    @classmethod
    def precision_sharpen(cls, score: float, g: float, theta: float) -> float:
        """Gamma_g o Theta_theta: gate first, then amplify survivors."""
        return cls.gain(cls.threshold(score, theta), g)

    @classmethod
    def sensitivity_rescue(cls, score: float, g: float, theta: float) -> float:
        """Theta_theta o Gamma_g: amplify first, effectively lowering cutoff to theta/g."""
        return cls.threshold(cls.gain(score, g), theta)

    @classmethod
    def commutator(cls, score: float, g: float, theta: float) -> float:
        """[Gamma_g, Theta_theta](s) = (Gamma o Theta)(s) - (Theta o Gamma)(s)."""
        return cls.precision_sharpen(score, g, theta) - cls.sensitivity_rescue(score, g, theta)
