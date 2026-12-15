"""Configuration dataclass with ablation toggles for DevelopmentalOrganism."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class OrganismConfig:
    """Feature flags enabling matched ablations across complementary subsystems."""

    enable_immune_guard: bool = True
    enable_firewall: bool = True
    enable_sleep: bool = True
    enable_lateral_bridge: bool = True
    enable_predictive_membrane: bool = True
    enable_refusal_preservation: bool = True
    base_lateral_kappa: float = 0.20
