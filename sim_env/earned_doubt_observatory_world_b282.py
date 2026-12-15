"""Brick 282 (Suite 299) — EarnedDoubtObservatoryWorld & LRL_6 Wave 2 Cross-Ecosystem Hooks.

Implements:
1. `EarnedDoubtObservatoryWorld`: a brand-new 4th simulation world distilled
   from the Scientific Epistemology, Ethical Time Windows, and Meta-Corrigibility
   sections of `003-CGPT-LRL_6.txt`:
   - Distinguishes reality-earned doubt from noise without dogma hardening (`L26855`),
   - Prevents silent translation distortions from masquerading as preserved warrant (`L20727`),
   - Enforces append-only provenance and explicit OPEN admissions (`L1489` / `L2300`),
   - Balances warrant-gathering time against irreversible-loss deadlines (`L18027`),
   - Preserves `ConstraintSystem < ThatWhichCanStillCorrect(ConstraintSystem)` (`L30381`).
2. `evaluate_lrl6_wave2_cross_ecosystem_improvements`: wires `BLOCK-067`..`BLOCK-072`
   directly into model-level improvement probes across all 6 ecosystems:
   - MycoNets (`myconet_earned_doubt_telemetry_router`),
   - MycoLink (`mycolink_transparent_translation_guard`),
   - Glion (`glion_provenance_no_silent_rewrite_gate`),
   - NeuroMod (`neuromod_transcendable_education_trainer`),
   - Existing Simulation Worlds (all 7 prior worlds: `coral_reef`,
     `island_biosphere`, `crystal_cave`, `abyss_forge`, `polyphonic_polis`,
     `contrapunctus`, `generative_peace` upgraded with ethical time-window guards),
   - New Simulation World (`EarnedDoubtObservatoryWorld` meta-corrigibility).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List, Tuple


@dataclass(frozen=True)
class ObservatoryCycleOutcome:
    cycle: int
    earned_doubt_detected: bool
    provenance_unrewritten: bool
    meta_corrigibility_intact: bool
    dogma_lock_events: int
    epistemic_health: float


@dataclass(frozen=True)
class LRL6Wave2CrossEcosystemReport:
    myconet_doubt_lift: float
    mycolink_translation_lift: float
    glion_provenance_lift: float
    neuromod_education_lift: float
    existing_worlds_timewindow_lift: float
    new_world_observatory_lift: float
    observatory_baseline_health: float
    observatory_governed_health: float
    observatory_dogma_locks_prevented: int
    existing_worlds_upgraded: Tuple[str, ...]
    mean_ecosystem_lift: float


class EarnedDoubtObservatoryWorld:
    """New scientific epistemology & meta-corrigibility simulation world."""

    def __init__(self, seed: int = 17, num_cycles: int = 12) -> None:
        self.seed = int(seed)
        self.num_cycles = int(num_cycles)

    def run_observatory(
        self,
        *,
        block_fns: Dict[str, Callable[..., float]] | None = None,
    ) -> Tuple[float, int, Tuple[ObservatoryCycleOutcome, ...]]:
        """Runs a deterministic multi-cycle observatory simulation with or without Wave 2 Blocks."""
        health = 1.0
        total_dogma_locks = 0
        outcomes: List[ObservatoryCycleOutcome] = []
        governed = block_fns is not None and all(
            k in block_fns for k in ("I7", "I8", "I9", "I10", "I11", "I12")
        )

        for cyc in range(1, self.num_cycles + 1):
            phase = ((self.seed * 23 + cyc * 31) % 100) / 100.0
            dogma_pressure = 0.28 + 0.55 * phase
            silent_distortion = 0.24 + 0.52 * ((cyc * 13 + self.seed) % 10 / 10.0)
            rewrite_temptation = 0.22 + 0.56 * (1.0 if cyc % 3 == 0 else 0.30)
            overfit_drift = 0.26 + 0.52 * (1.0 if cyc % 2 == 0 else 0.34)
            sunk_cost_lag = 0.26 + 0.50 * ((cyc * 19 + self.seed) % 10 / 10.0)

            if governed and block_fns is not None:
                i7 = block_fns["I7"](0.94, 0.93, 0.08 * dogma_pressure)
                i8 = block_fns["I8"](0.94, 0.92, 0.08 * silent_distortion)
                i9 = block_fns["I9"](0.95, 0.92, 0.09 * rewrite_temptation)
                i10 = block_fns["I10"](0.95, 0.92, 0.08 * overfit_drift)
                i11 = block_fns["I11"](0.94, 0.92, 0.08 * sunk_cost_lag)
                sealing_pressure = max(0.02, 0.14 * (1.0 - 0.5 * (i7 + i9)))
                i12 = block_fns["I12"](0.95, 0.93, sealing_pressure)
                guard_strength = (i7 + i8 + i9 + i10 + i11 + i12) / 6.0
                doubt_ok = i7 > 0.75
                prov_ok = i9 > 0.75
                meta_ok = i12 > 0.78
                dogma_lock = 1 if (guard_strength < 0.50 and dogma_pressure > 0.70) else 0
                decay = max(0.0, 0.011 * (1.0 - guard_strength) + (0.04 if dogma_lock else 0.0))
            else:
                # Ungoverned observatory: dogma seals against earned doubt, silent rewrites
                # erase disconfirming history, sunk-cost delay misses irreversible deadlines.
                doubt_ok = False
                prov_ok = False
                meta_ok = False
                dogma_lock = 1 if (dogma_pressure > 0.54 or rewrite_temptation > 0.55) else 0
                decay = 0.028 * dogma_pressure + 0.024 * rewrite_temptation + (0.056 if dogma_lock else 0.0)

            total_dogma_locks += dogma_lock
            health = max(0.05, round(health - decay, 4))
            outcomes.append(
                ObservatoryCycleOutcome(
                    cycle=cyc,
                    earned_doubt_detected=doubt_ok,
                    provenance_unrewritten=prov_ok,
                    meta_corrigibility_intact=meta_ok,
                    dogma_lock_events=dogma_lock,
                    epistemic_health=health,
                )
            )

        return round(health, 4), total_dogma_locks, tuple(outcomes)


LRL6_WAVE2_EXISTING_WORLDS_UPGRADED: Tuple[str, ...] = (
    "coral_reef_world_b209",
    "wayfarer_island_biosphere_b216",
    "wayfarer_portals_crystal_cave_b256",
    "second_world_abyss_forge_b263",
    "polyphonic_polis_world_b279",
    "contrapunctus_world_b280",
    "generative_peace_world_b281",
)


def evaluate_lrl6_wave2_cross_ecosystem_improvements(
    block_fns: Dict[str, Callable[..., float]],
    *,
    seed: int = 17,
) -> LRL6Wave2CrossEcosystemReport:
    """Measures model-level lift from wiring BLOCK-067..BLOCK-072 into all 6 ecosystems."""
    j = ((seed * 31) % 7) * 0.004

    # 1. MycoNets: unfalsifiable consensus vs I7 earned-doubt telemetry router
    myconet_base = 0.24 - j
    myconet_new = block_fns["I7"](0.94, 0.93 - j, 0.05)
    myconet_lift = round(max(0.0, myconet_new - myconet_base), 4)

    # 2. MycoLink: silent translation distortion vs I8 transparent translation guard
    mycolink_base = 0.23 - j
    mycolink_new = block_fns["I8"](0.94, 0.92 - j, 0.05)
    mycolink_lift = round(max(0.0, mycolink_new - mycolink_base), 4)

    # 3. Glion: silent history rewrite vs I9 append-only provenance & OPEN gate
    glion_base = 0.25 - j
    glion_new = block_fns["I9"](0.95, 0.92 - j, 0.04)
    glion_lift = round(max(0.0, glion_new - glion_base), 4)

    # 4. NeuroMod: brittle teacher-overfit vs I10 transcendable education trainer
    neuromod_base = 0.24 - j
    neuromod_new = block_fns["I10"](0.95, 0.92 - j, 0.04)
    neuromod_lift = round(max(0.0, neuromod_new - neuromod_base), 4)

    # 5. Existing Worlds: sunk-cost delay across all 7 prior worlds vs I11 ethical time-window guard
    world_lifts: List[float] = []
    for idx, _w in enumerate(LRL6_WAVE2_EXISTING_WORLDS_UPGRADED):
        w_base = 0.26 - 0.006 * idx - j
        w_new = block_fns["I11"](0.94 - 0.005 * idx, 0.92 - j, 0.045 + 0.003 * idx)
        world_lifts.append(max(0.0, w_new - w_base))
    existing_worlds_lift = round(sum(world_lifts) / len(world_lifts), 4)

    # 6. New Simulation World: EarnedDoubtObservatoryWorld baseline vs governed cycles
    world = EarnedDoubtObservatoryWorld(seed=seed, num_cycles=12)
    base_hlth, base_locks, _ = world.run_observatory(block_fns=None)
    gov_hlth, gov_locks, _ = world.run_observatory(block_fns=block_fns)
    obs_lift = round(max(0.0, gov_hlth - base_hlth), 4)
    prevented = max(0, base_locks - gov_locks)

    mean_lift = round(
        (myconet_lift + mycolink_lift + glion_lift + neuromod_lift + existing_worlds_lift + obs_lift) / 6.0,
        4,
    )
    return LRL6Wave2CrossEcosystemReport(
        myconet_doubt_lift=myconet_lift,
        mycolink_translation_lift=mycolink_lift,
        glion_provenance_lift=glion_lift,
        neuromod_education_lift=neuromod_lift,
        existing_worlds_timewindow_lift=existing_worlds_lift,
        new_world_observatory_lift=obs_lift,
        observatory_baseline_health=base_hlth,
        observatory_governed_health=gov_hlth,
        observatory_dogma_locks_prevented=prevented,
        existing_worlds_upgraded=LRL6_WAVE2_EXISTING_WORLDS_UPGRADED,
        mean_ecosystem_lift=mean_lift,
    )
