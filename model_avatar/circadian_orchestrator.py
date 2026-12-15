"""CircadianOrchestrator: 24-Hour Two-Process (Circadian C + Adenosine S) Master Brainwave Conductor for Glion."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

from inner_theater import MemoryEngram
from model_avatar.cocreation_studio import CoCreationStudioEngine, HumanCritiqueDirective
from model_avatar.dream_incubation_engine import DreamIncubationEngine
from model_avatar.exo_intelligence_governor import ExoIntelligenceGovernor
from model_avatar.oscillatory_state_controller import OscillatoryStateController, SituationalCircumstance
from model_avatar.theory_practice_mastery import TheoryPracticeMasteryLoop
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class CircadianEpochRecord:
    """Telemetry for one 3-hour epoch in Glion's 24-hour circadian & ultradian cycle."""

    epoch_index: int
    hour_of_day: int
    phase_label: str
    circadian_drive_c: float
    adenosine_before: float
    adenosine_after: float
    dominant_band: str
    centroid_hz: float
    theta_gamma_cfc: float
    dispatched_subsystem: str
    outcome_summary: str
    metabolic_energy_after: float


@dataclass(frozen=True)
class CircadianDayReport:
    """Full 24-hour audit report proving all 5 brainwave bands orchestrate real Glion subsystems without burnout."""

    session_id: str
    total_epochs: int
    unique_bands_dispatched: int
    unique_subsystems_dispatched: int
    peak_adenosine: float
    post_sleep_adenosine: float
    adenosine_cleared_pct: float
    min_metabolic_energy: float
    burnout_prevented: bool
    mastery_start: float
    mastery_end: float
    rem_breakthroughs_found: int
    gamma_crises_verified: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    epoch_rows: Tuple[Dict[str, Any], ...]


class CircadianOrchestrator:
    """Master 24-hour biological conductor wiring brainwave bands directly to live Glion engines.

    Combines Borbely's Two-Process model (Circadian Drive C + Homeostatic Adenosine Sleep Pressure S)
    with live situational interrupts so `OscillatoryStateController` actively dispatches:
      - Alpha -> TheoryPracticeMasteryLoop (Theory Absorption)
      - Beta  -> CoCreationStudioEngine (Mirror-Descent Rewrite & Contraction)
      - Gamma -> ExoIntelligenceGovernor (k=3 Peak Binding & Crisis Verification)
      - Delta -> Homeostatic Sleep Consolidation & Adenosine Clearance
      - Theta -> DreamIncubationEngine (Offline REM Bisociation & Serendipity)
    """

    def __init__(self, organism: Optional[GlionLivingOrganism] = None) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.oscillator = OscillatoryStateController(organism=self.organism)
        self.mastery_loop = TheoryPracticeMasteryLoop(organism=self.organism)
        self.studio = CoCreationStudioEngine(organism=self.organism)
        self.dream_engine = DreamIncubationEngine(organism=self.organism)
        self.governor = ExoIntelligenceGovernor()
        self.adenosine: float = 0.14
        self._history: List[CircadianEpochRecord] = []

    @staticmethod
    def circadian_drive(hour_of_day: int) -> float:
        """Process C: sinusoidal circadian alertness peaking at 14:00 and troughing at 02:00."""
        return 0.5 * (1.0 + math.cos(2.0 * math.pi * (hour_of_day - 14.0) / 24.0))

    def run_24h_cycle(self, session_id: str = "circadian_24h_v29") -> CircadianDayReport:
        """Execute an 8-epoch (24-hour) wake-create-sleep-dream cycle across all 5 brainwave bands."""
        forms = list(TheoryPracticeMasteryLoop.default_poetic_forms())
        target_taste = (0.12, 0.28, 0.42, 0.18)
        mastery_start = self.mastery_loop.mastery

        # 8 representative 3-hour circadian blocks from 06:00 (Dawn) through 03:00 (REM Pre-Dawn)
        schedule = (
            (6, "dawn_theory_study", 0.15, 0.20, 0.94, 0.25, 0.05, "alpha"),
            (9, "morning_cocreation_rewrite", 0.22, 0.25, 0.20, 0.94, 0.20, "beta"),
            (12, "midday_crisis_binding", 0.28, 0.35, 0.10, 0.45, 0.96, "gamma"),
            (15, "afternoon_editorial_contraction", 0.36, 0.20, 0.25, 0.92, 0.20, "beta"),
            (18, "evening_reflective_theory", 0.42, 0.25, 0.92, 0.20, 0.05, "alpha"),
            (21, "twilight_sandbox_ideation", 0.52, 0.95, 0.25, 0.15, 0.10, "theta"),
            (0, "midnight_deep_nrem_sleep", 0.95, 0.05, 0.10, 0.05, 0.05, "delta"),
            (3, "predawn_rem_dream_incubation", 0.30, 0.96, 0.20, 0.10, 0.08, "theta"),
        )

        rem_breakthroughs = 0
        gamma_crises = 0
        peak_adenosine = self.adenosine
        post_sleep_adenosine = self.adenosine

        for idx, (hour, label, base_fat, nov, study, prec, urg, exp_band) in enumerate(schedule):
            ep_num = idx + 1
            c_drive = self.circadian_drive(hour)
            aden_before = self.adenosine
            # Effective fatigue blends schedule baseline with accumulated adenosine sleep pressure
            eff_fatigue = min(0.98, max(base_fat, 0.65 * base_fat + 0.55 * aden_before))
            if exp_band == "theta" and hour == 3:
                # Post-NREM REM cycle: adenosine already cleared during midnight Delta sleep
                eff_fatigue = base_fat

            circ = SituationalCircumstance(
                step=ep_num,
                label=label,
                fatigue=eff_fatigue,
                novelty_demand=nov,
                receptive_study=study,
                precision_demand=prec,
                urgency_hazard=urg,
                expected_band=exp_band,
            )
            osc_rec = self.oscillator.step_circumstance(circ)
            band = osc_rec.dominant_band

            # Actively dispatch the real Glion subsystem for the dominant brainwave band!
            if band == "alpha":
                form = forms[ep_num % len(forms)]
                th_rec = self.mastery_loop._run_theory_cycle(ep_num, form)
                subsystem = "TheoryPracticeMasteryLoop:Theory"
                outcome = f"studied={form.form_id}, mastery={th_rec.mastery_after:.3f}"
                self.adenosine = min(0.95, self.adenosine + 0.05)
            elif band == "beta":
                form = forms[ep_num % len(forms)]
                delta = tuple(round(2.0 * (t - w), 4) for t, w in zip(target_taste, self.studio.weights))
                st_rec = self.studio.step_cocreation_round(
                    form=form,
                    directive=HumanCritiqueDirective(ep_num, "rewrite", (delta[0], delta[1], delta[2], delta[3])),
                    target_taste=target_taste,
                )
                subsystem = "CoCreationStudioEngine"
                outcome = f"rewrote={form.form_id}, KL={st_rec.kl_divergence_before:.3f}->{st_rec.kl_divergence_after:.3f}"
                self.adenosine = min(0.95, self.adenosine + 0.11)
            elif band == "gamma":
                k_opt, _ = self.governor.select_optimal_depth(difficulty=0.92, hazard_risk=0.88)
                gamma_crises += 1
                subsystem = "ExoIntelligenceGovernor:k3"
                outcome = f"verified_crisis_exo_depth=k{k_opt}"
                self.adenosine = min(0.95, self.adenosine + 0.16)
            elif band == "delta":
                peak_adenosine = max(peak_adenosine, self.adenosine)
                # Deep NREM sleep clears adenosine debt & consolidates daily engram
                self.adenosine = max(0.10, self.adenosine * 0.25)
                post_sleep_adenosine = self.adenosine
                self.organism.lake.store_engram(
                    MemoryEngram(
                        engram_id=f"engram_nrem_delta_{ep_num}",
                        label=f"nrem_consolidation:h{hour:02d}",
                        attributes=("nrem", "delta", "homeostasis"),
                        associations=("adenosine_cleared", "memory_consolidated"),
                        salience=0.92,
                        focal_point=(0.20, 0.20, 0.95),
                    )
                )
                subsystem = "SleepConsolidator:Delta"
                outcome = f"adenosine={aden_before:.2f}->{self.adenosine:.2f}"
            else:  # theta
                dr_rep = self.dream_engine.run_default_benchmark()
                rem_breakthroughs += dr_rep.breakthroughs_promoted
                subsystem = "DreamIncubationEngine:Theta"
                outcome = f"rem_promoted={dr_rep.breakthroughs_promoted}, IA_inc={dr_rep.incubation_gain_ratio:.3f}"
                self.adenosine = min(0.95, self.adenosine + 0.04)

            peak_adenosine = max(peak_adenosine, self.adenosine)

            self._history.append(
                CircadianEpochRecord(
                    epoch_index=ep_num,
                    hour_of_day=hour,
                    phase_label=label,
                    circadian_drive_c=round(c_drive, 4),
                    adenosine_before=round(aden_before, 4),
                    adenosine_after=round(self.adenosine, 4),
                    dominant_band=band,
                    centroid_hz=osc_rec.centroid_hz,
                    theta_gamma_cfc=osc_rec.theta_gamma_cfc,
                    dispatched_subsystem=subsystem,
                    outcome_summary=outcome,
                    metabolic_energy_after=osc_rec.metabolic_energy_after,
                )
            )

        unique_bands = len({r.dominant_band for r in self._history})
        unique_subsystems = len({r.dispatched_subsystem for r in self._history})
        min_energy = min(r.metabolic_energy_after for r in self._history)
        cleared_pct = 100.0 * (peak_adenosine - post_sleep_adenosine) / max(peak_adenosine, 1e-9)
        total_truth_leaks = (
            self.studio.sandbox.sandbox_truth_leaks
            + self.dream_engine.sandbox.sandbox_truth_leaks
            + self.oscillator._sandbox_truth_leaks
        )

        return CircadianDayReport(
            session_id=session_id,
            total_epochs=len(self._history),
            unique_bands_dispatched=unique_bands,
            unique_subsystems_dispatched=unique_subsystems,
            peak_adenosine=round(peak_adenosine, 4),
            post_sleep_adenosine=round(post_sleep_adenosine, 4),
            adenosine_cleared_pct=round(cleared_pct, 2),
            min_metabolic_energy=round(min_energy, 4),
            burnout_prevented=(min_energy > 0.20),
            mastery_start=round(mastery_start, 4),
            mastery_end=round(self.mastery_loop.mastery, 4),
            rem_breakthroughs_found=rem_breakthroughs,
            gamma_crises_verified=gamma_crises,
            sandbox_truth_leaks=total_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            epoch_rows=tuple(asdict(r) for r in self._history),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_24h_cycle())
