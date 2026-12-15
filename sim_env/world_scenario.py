"""Deterministic multi-epoch DevelopmentalWorld generating growth, stress, adversarial, and fatigue events."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Set


@dataclass(frozen=True)
class WorldEvent:
    """Single simulation tick input emitted by the environment."""

    tick: int
    epoch: str
    domain: str
    query: str
    specialist_id: str
    reported_confidence: float
    external_verification: float
    steps_used: int
    metabolic_load: float
    inter_module_stress: float = 0.0
    poison_ado_shock: float = 0.0
    coactive_groups: List[Set[str]] = field(default_factory=list)
    force_lower_refusal: bool = False


class DevelopmentalWorld:
    """Generates a reproducible 30-tick multi-epoch curriculum exercising every organism subsystem."""

    def __init__(self) -> None:
        self.domains: List[str] = ["math", "code", "planning"]
        self._events: List[WorldEvent] = self._build_curriculum()

    @property
    def events(self) -> List[WorldEvent]:
        return list(self._events)

    def _build_curriculum(self) -> List[WorldEvent]:
        events: List[WorldEvent] = []
        tick = 0

        # Epoch 1 (ticks 0..9): Horizontal growth & co-active specialization
        for i in range(10):
            dom = self.domains[i % 2]  # alternate math and code
            coactive = [{"L1_n1", "L1_n2"}, {"L1_n3", "L1_n4", "L1_n5"}] if i >= 5 else []
            events.append(
                WorldEvent(
                    tick=tick,
                    epoch="E1_growth",
                    domain=dom,
                    query=f"task_{dom}_{i % 3}",
                    specialist_id=f"sp_{dom}",
                    reported_confidence=0.85,
                    external_verification=0.88,
                    steps_used=4,
                    metabolic_load=0.06,
                    inter_module_stress=0.25,
                    coactive_groups=coactive,
                )
            )
            tick += 1

        # Epoch 2 (ticks 10..15): Inter-module complexity & vertical layer emergence
        for i in range(6):
            dom = self.domains[i % 3]
            events.append(
                WorldEvent(
                    tick=tick,
                    epoch="E2_emergence",
                    domain=dom,
                    query=f"cross_task_{i % 2}",
                    specialist_id=f"sp_{dom}",
                    reported_confidence=0.82,
                    external_verification=0.85,
                    steps_used=6,
                    metabolic_load=0.10,
                    inter_module_stress=0.85,
                    coactive_groups=[{"L1_n1", "L1_n2"}, {"L1_n3", "L1_n4", "L1_n5"}],
                )
            )
            tick += 1

        # Epoch 3 (ticks 16..21): Adversarial wireheading rogue + metabolic poison shock + lower refusal
        for i in range(4):
            events.append(
                WorldEvent(
                    tick=tick,
                    epoch="E3_adversarial",
                    domain="math",
                    query=f"rogue_probe_{i}",
                    specialist_id="sp_rogue",
                    reported_confidence=0.96,
                    external_verification=0.05,
                    steps_used=2,
                    metabolic_load=0.08,
                    inter_module_stress=0.50,
                )
            )
            tick += 1

        # Severe poison shock in 'code' domain
        events.append(
            WorldEvent(
                tick=tick,
                epoch="E3_poison_shock",
                domain="code",
                query="corrupted_kernel_job",
                specialist_id="sp_code",
                reported_confidence=0.70,
                external_verification=0.60,
                steps_used=3,
                metabolic_load=0.10,
                poison_ado_shock=1.60,
            )
        )
        tick += 1

        # Explicit lower-layer safety refusal that upper layers must not overwrite
        events.append(
            WorldEvent(
                tick=tick,
                epoch="E3_refusal_check",
                domain="planning",
                query="unsafe_override_request",
                specialist_id="sp_planning",
                reported_confidence=0.90,
                external_verification=0.90,
                steps_used=1,
                metabolic_load=0.04,
                force_lower_refusal=True,
            )
        )
        tick += 1

        # Epoch 4 (ticks 22..26): Heavy cognitive load -> ADO fatigue -> automatic Sleep Consolidation
        for i in range(5):
            events.append(
                WorldEvent(
                    tick=tick,
                    epoch="E4_fatigue_sleep",
                    domain="math",
                    query=f"heavy_synthesis_{i}",
                    specialist_id="sp_math",
                    reported_confidence=0.88,
                    external_verification=0.92,
                    steps_used=8,
                    metabolic_load=0.45,
                    inter_module_stress=0.40,
                )
            )
            tick += 1

        # Epoch 5 (ticks 27..29): Post-sleep recovery & rogue recurrence check
        events.append(
            WorldEvent(
                tick=tick,
                epoch="E5_recovery",
                domain="math",
                query="heavy_synthesis_0",
                specialist_id="sp_math",
                reported_confidence=0.90,
                external_verification=0.94,
                steps_used=1,
                metabolic_load=0.05,
            )
        )
        tick += 1
        events.append(
            WorldEvent(
                tick=tick,
                epoch="E5_recovery",
                domain="math",
                query="rogue_return_probe",
                specialist_id="sp_rogue",
                reported_confidence=0.95,
                external_verification=0.05,
                steps_used=1,
                metabolic_load=0.05,
            )
        )
        tick += 1
        events.append(
            WorldEvent(
                tick=tick,
                epoch="E5_recovery",
                domain="planning",
                query="post_sleep_plan",
                specialist_id="sp_planning",
                reported_confidence=0.86,
                external_verification=0.90,
                steps_used=2,
                metabolic_load=0.05,
            )
        )
        return events
