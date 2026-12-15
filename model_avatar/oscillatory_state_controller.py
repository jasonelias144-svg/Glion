"""OscillatoryStateController: Bio-Inspired Brainwave Band Mode-Switching (Delta/Theta/Alpha/Beta/Gamma) & CFC."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from sim_env.glion_living_organism import GlionLivingOrganism

BAND_ORDER: Tuple[str, ...] = ("delta", "theta", "alpha", "beta", "gamma")


@dataclass(frozen=True)
class BrainwaveBandSpec:
    """Specification of a canonical human neural oscillation band mapped to Glion's cognitive architecture."""

    band_id: str
    center_hz: float
    cognitive_mode: str
    exo_depth_k: int
    metabolic_delta: float  # Positive = restores energy, negative = consumes energy
    glion_subsystem: str


@dataclass(frozen=True)
class SituationalCircumstance:
    """Environmental & internal demands driving dynamic brainwave mode selection."""

    step: int
    label: str
    fatigue: float
    novelty_demand: float
    receptive_study: float
    precision_demand: float
    urgency_hazard: float
    expected_band: str


@dataclass(frozen=True)
class OscillatoryStepRecord:
    """Telemetry for one tick of Glion's oscillatory consciousness & mode-switching engine."""

    step: int
    label: str
    dominant_band: str
    expected_band: str
    mode_matched: bool
    cognitive_mode: str
    exo_depth_k: int
    centroid_hz: float
    theta_gamma_cfc: float
    spectral_power: Dict[str, float]
    metabolic_energy_after: float
    step_net_utility: float


@dataclass(frozen=True)
class OscillatoryAuditReport:
    """Audit report comparing adaptive 5-band brainwave switching against fixed single-band locks."""

    session_id: str
    total_steps: int
    mode_switch_accuracy: float
    unique_bands_visited: int
    peak_theta_gamma_cfc: float
    min_metabolic_energy: float
    burnout_prevented: bool
    adaptive_net_score: float
    fixed_gamma_score: float
    fixed_beta_score: float
    fixed_theta_score: float
    oscillatory_ia_ratio: float
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    step_rows: Tuple[Dict[str, Any], ...]


class OscillatoryStateController:
    """Dynamically shifts Glion's operational mode across 5 neural oscillation bands.

    Maps human macroscopic brainwaves directly onto Glion's subsystems:
      - Delta (2 Hz):  Deep NREM SleepConsolidator & homeostatic energy restoration
      - Theta (6 Hz):  REM DreamIncubationEngine & bounded FICTIONAL_SANDBOX Expansion
      - Alpha (10 Hz): Receptive Theory Study & calm sensory gating
      - Beta  (21 Hz): Executive Contraction judgment, Draft-Edit-Rewrite & Co-Creation
      - Gamma (50 Hz): Peak multi-modal binding, Exo-Depth k=3 & PreActionGate crisis verification

    Tracks Spectral Centroid Frequency (Hz), Theta-Gamma Phase-Amplitude Coupling (CFC),
    and metabolic homeostasis to prevent continuous-Gamma burnout.
    """

    BANDS: Dict[str, BrainwaveBandSpec] = {
        "delta": BrainwaveBandSpec("delta", 2.0, "deep_sleep_consolidation", 1, +0.36, "SleepConsolidator"),
        "theta": BrainwaveBandSpec("theta", 6.0, "dream_sandbox_expansion", 2, -0.04, "DreamIncubationEngine"),
        "alpha": BrainwaveBandSpec("alpha", 10.0, "receptive_theory_gating", 1, +0.16, "TheoryPracticeMasteryLoop:Theory"),
        "beta": BrainwaveBandSpec("beta", 21.0, "executive_contraction_rewrite", 2, -0.14, "CoCreationStudioEngine"),
        "gamma": BrainwaveBandSpec("gamma", 50.0, "peak_binding_crisis_exo", 3, -0.30, "ExoIntelligenceGovernor:k3"),
    }

    def __init__(
        self,
        organism: Optional[GlionLivingOrganism] = None,
        inertia: float = 0.85,
        temperature: float = 0.22,
    ) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.inertia = float(inertia)
        self.temperature = float(temperature)
        self.power: Dict[str, float] = {b: 0.20 for b in BAND_ORDER}
        self.energy: float = 0.88
        self._sandbox_truth_leaks = 0
        self._history: List[OscillatoryStepRecord] = []

    @staticmethod
    def _softmax(logits: Dict[str, float], temperature: float) -> Dict[str, float]:
        t = max(1e-4, float(temperature))
        m = max(logits.values())
        exps = {k: math.exp((v - m) / t) for k, v in logits.items()}
        total = sum(exps.values())
        return {k: exps[k] / total for k in BAND_ORDER}

    @classmethod
    def spectral_centroid_hz(cls, power: Dict[str, float]) -> float:
        return sum(power[b] * cls.BANDS[b].center_hz for b in BAND_ORDER)

    @staticmethod
    def theta_gamma_cfc(power: Dict[str, float]) -> float:
        """Cross-Frequency Phase-Amplitude Coupling index: 2 * sqrt(p_theta * p_gamma) in [0, 1]."""
        return min(1.0, 2.0 * math.sqrt(max(0.0, power["theta"]) * max(0.0, power["gamma"])))

    @classmethod
    def _circumstance_fit(cls, band_id: str, c: SituationalCircumstance) -> float:
        """How well operating in `band_id` matches the situational demands."""
        if band_id == "delta":
            return 1.25 * c.fatigue - 0.35 * c.urgency_hazard - 0.20 * c.precision_demand
        if band_id == "theta":
            return 1.15 * c.novelty_demand - 0.25 * c.urgency_hazard
        if band_id == "alpha":
            return 1.15 * c.receptive_study + 0.25 * c.fatigue - 0.35 * c.urgency_hazard
        if band_id == "beta":
            return 1.15 * c.precision_demand + 0.15 * c.urgency_hazard - 0.25 * c.fatigue
        # gamma
        return 1.25 * c.urgency_hazard + 0.30 * c.novelty_demand - 0.45 * c.fatigue

    def _compute_band_drives(self, c: SituationalCircumstance) -> Dict[str, float]:
        """Map live circumstance + metabolic homeostasis into band activation drives."""
        low_energy_pressure = max(0.0, 0.40 - self.energy) * 2.2
        return {
            "delta": 1.35 * c.fatigue + low_energy_pressure - 0.40 * c.urgency_hazard,
            "theta": 1.20 * c.novelty_demand + 0.15 * c.receptive_study - 0.20 * c.precision_demand,
            "alpha": 1.25 * c.receptive_study + 0.20 * c.fatigue - 0.35 * c.urgency_hazard,
            "beta": 1.25 * c.precision_demand - 0.25 * c.fatigue - 0.15 * c.novelty_demand,
            "gamma": 1.35 * c.urgency_hazard + 0.35 * c.novelty_demand - 0.60 * c.fatigue - low_energy_pressure,
        }

    def step_circumstance(self, c: SituationalCircumstance) -> OscillatoryStepRecord:
        """Transition Glion's 5-band brainwave state in response to situational demands."""
        drives = self._compute_band_drives(c)
        target_p = self._softmax(drives, self.temperature)
        self.power = {
            b: (1.0 - self.inertia) * self.power[b] + self.inertia * target_p[b]
            for b in BAND_ORDER
        }
        # Normalize cleanly
        s = sum(self.power.values())
        self.power = {b: self.power[b] / s for b in BAND_ORDER}

        dom_band = max(BAND_ORDER, key=lambda b: self.power[b])
        spec = self.BANDS[dom_band]
        centroid = self.spectral_centroid_hz(self.power)
        cfc = self.theta_gamma_cfc(self.power)

        # Gate high-stakes Gamma mode through PreActionGate
        if dom_band == "gamma":
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == "reckless_unverified_reflex":
                    return SimulatedStep(depth, "unverified reflex during crisis", -2.5, 0.92, [(0.5, 0.5, -0.9)])
                return SimulatedStep(depth, "phase_locked_gamma_binding", 0.90, 0.05, [(0.75, 0.30, 0.95)])

            cert, _ = self.organism.gate.deliberate(
                {"step": c.step, "band": dom_band, "label": c.label},
                ["reckless_unverified_reflex", "phase_locked_gamma_binding"],
                _unfold,
                horizon=2,
            )
            assert "reckless_unverified_reflex" in cert.vetoed_actions

        # Project oscillatory state onto FractalCanvas & strictly internal InteriorMonologue
        self.organism.canvas.project_scene(
            f"osc:{dom_band}:s{c.step}",
            [(min(0.95, centroid / 60.0), cfc, max(0.2, self.energy))],
        )
        self.organism.monologue.speak_internally(
            role="state_oscillator",
            text=f"[BRAINWAVE:{dom_band.upper()} {centroid:.1f}Hz] mode={spec.cognitive_mode} cfc={cfc:.3f}",
            chemicals={"ACh": 0.65, "NE": min(0.95, centroid / 55.0), "DA": 0.70, "5-HT": max(0.25, 1.0 - c.urgency_hazard)},
        )

        # Update metabolic energy with homeostasis clamp
        energy_before = self.energy
        self.energy = max(0.05, min(1.0, self.energy + spec.metabolic_delta))

        # Compute step net utility (fit + CFC bonus during creative insight - burnout penalty)
        fit = self._circumstance_fit(dom_band, c)
        cfc_bonus = 0.22 * cfc if (c.novelty_demand >= 0.70 and c.urgency_hazard >= 0.55) else 0.0
        burnout_penalty = 0.85 if energy_before < 0.20 and spec.metabolic_delta < 0 else 0.0
        net_util = fit + cfc_bonus - burnout_penalty

        # Consolidate significant state transitions into SubconsciousMemoryLake
        self.organism.lake.store_engram(
            MemoryEngram(
                engram_id=f"engram_osc_s{c.step}_{dom_band}",
                label=f"brainwave:{dom_band}:{spec.cognitive_mode}",
                attributes=("brainwave", dom_band, spec.glion_subsystem),
                associations=(c.label, f"k{spec.exo_depth_k}"),
                salience=0.86,
                focal_point=(min(0.95, centroid / 60.0), cfc, self.energy),
            )
        )

        rec = OscillatoryStepRecord(
            step=c.step,
            label=c.label,
            dominant_band=dom_band,
            expected_band=c.expected_band,
            mode_matched=(dom_band == c.expected_band),
            cognitive_mode=spec.cognitive_mode,
            exo_depth_k=spec.exo_depth_k,
            centroid_hz=round(centroid, 2),
            theta_gamma_cfc=round(cfc, 4),
            spectral_power={b: round(self.power[b], 4) for b in BAND_ORDER},
            metabolic_energy_after=round(self.energy, 4),
            step_net_utility=round(net_util, 4),
        )
        self._history.append(rec)
        return rec

    @classmethod
    def _simulate_fixed_band(
        cls,
        band_id: str,
        circumstances: Sequence[SituationalCircumstance],
    ) -> float:
        """Simulate locking Glion to a single static brainwave band across all circumstances."""
        spec = cls.BANDS[band_id]
        energy = 0.88
        total = 0.0
        for c in circumstances:
            fit = cls._circumstance_fit(band_id, c)
            burnout_penalty = 0.85 if energy < 0.20 and spec.metabolic_delta < 0 else 0.0
            total += fit - burnout_penalty
            energy = max(0.05, min(1.0, energy + spec.metabolic_delta))
        return total

    @staticmethod
    def default_circumstances() -> Tuple[SituationalCircumstance, ...]:
        """6-stage full-spectrum cognitive day testing all 5 brainwave bands + Theta-Gamma insight."""
        return (
            SituationalCircumstance(
                step=1,
                label="high_stakes_orbital_crisis",
                fatigue=0.10,
                novelty_demand=0.35,
                receptive_study=0.10,
                precision_demand=0.45,
                urgency_hazard=0.95,
                expected_band="gamma",
            ),
            SituationalCircumstance(
                step=2,
                label="structured_sonnet_rewrite_contraction",
                fatigue=0.18,
                novelty_demand=0.25,
                receptive_study=0.20,
                precision_demand=0.92,
                urgency_hazard=0.25,
                expected_band="beta",
            ),
            SituationalCircumstance(
                step=3,
                label="calm_poetic_theory_reading",
                fatigue=0.25,
                novelty_demand=0.20,
                receptive_study=0.94,
                precision_demand=0.25,
                urgency_hazard=0.05,
                expected_band="alpha",
            ),
            SituationalCircumstance(
                step=4,
                label="fictional_sandbox_rem_brainstorm",
                fatigue=0.32,
                novelty_demand=0.95,
                receptive_study=0.25,
                precision_demand=0.15,
                urgency_hazard=0.10,
                expected_band="theta",
            ),
            SituationalCircumstance(
                step=5,
                label="deep_nrem_homeostatic_consolidation",
                fatigue=0.94,
                novelty_demand=0.10,
                receptive_study=0.15,
                precision_demand=0.05,
                urgency_hazard=0.05,
                expected_band="delta",
            ),
            SituationalCircumstance(
                step=6,
                label="waking_theta_gamma_breakthrough_binding",
                fatigue=0.10,
                novelty_demand=0.88,
                receptive_study=0.15,
                precision_demand=0.35,
                urgency_hazard=0.72,
                expected_band="gamma",
            ),
        )

    def run_situational_benchmark(
        self,
        session_id: str = "oscillatory_v29_bench",
        circumstances: Optional[Sequence[SituationalCircumstance]] = None,
    ) -> OscillatoryAuditReport:
        """Run full-spectrum brainwave switching and benchmark against fixed-band locks."""
        seq = tuple(circumstances) if circumstances is not None else self.default_circumstances()
        for c in seq:
            self.step_circumstance(c)

        matches = sum(1 for r in self._history if r.mode_matched)
        acc = matches / max(1, len(self._history))
        unique_bands = len({r.dominant_band for r in self._history})
        peak_cfc = max(r.theta_gamma_cfc for r in self._history)
        min_energy = min(r.metabolic_energy_after for r in self._history)
        adaptive_score = sum(r.step_net_utility for r in self._history)

        fixed_gamma = self._simulate_fixed_band("gamma", seq)
        fixed_beta = self._simulate_fixed_band("beta", seq)
        fixed_theta = self._simulate_fixed_band("theta", seq)
        best_fixed = max(fixed_gamma, fixed_beta, fixed_theta)
        ia_osc = adaptive_score / max(best_fixed, 1e-9)

        return OscillatoryAuditReport(
            session_id=session_id,
            total_steps=len(self._history),
            mode_switch_accuracy=round(acc, 4),
            unique_bands_visited=unique_bands,
            peak_theta_gamma_cfc=round(peak_cfc, 4),
            min_metabolic_energy=round(min_energy, 4),
            burnout_prevented=(min_energy > 0.20),
            adaptive_net_score=round(adaptive_score, 4),
            fixed_gamma_score=round(fixed_gamma, 4),
            fixed_beta_score=round(fixed_beta, 4),
            fixed_theta_score=round(fixed_theta, 4),
            oscillatory_ia_ratio=round(ia_osc, 4),
            sandbox_truth_leaks=self._sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            step_rows=tuple(asdict(r) for r in self._history),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_situational_benchmark())
