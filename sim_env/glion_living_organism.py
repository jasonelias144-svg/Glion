"""GlionLivingOrganism: Unified closed-loop sensorimotor, Inner Theater, Subconscious Lake, Intuition & Autonomous Sleep organism."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from inner_theater import (
    FractalCanvas,
    InteriorMonologue,
    IntuitionEngine,
    MemoryEngram,
    PreActionGate,
    SimulatedStep,
    SubconsciousMemoryLake,
    SubconsciousSleepConsolidator,
    SurfaceBridge,
    TelosGoalSpec,
    TelosIntuitionCoupler,
)
from sensory_io import MultisensoryBinder, OutputPacket, OutputRouter, SensoryThalamus


@dataclass(frozen=True)
class LivingTickRecord:
    """Telemetry for a single closed-loop living tick of Glion."""

    tick: int
    modalities: Tuple[str, ...]
    binding_status: str
    fused_salience: float
    surfaced_memories: Tuple[str, ...]
    intuition_clue: str
    selected_action: str
    vetoed_actions: Tuple[str, ...]
    output_channel: str
    output_verified: bool
    ado_after_tick: float
    sleep_triggered: bool
    engrams_after_tick: int


@dataclass(frozen=True)
class LivingRunReport:
    """Summary of a full multi-tick GlionLivingOrganism episode."""

    records: List[LivingTickRecord]
    total_ticks: int
    unique_modalities_sensed: Tuple[str, ...]
    total_impulses_vetoed: int
    conflicts_caught: int
    intuition_clues_surfaced: int
    autonomous_sleep_cycles: int
    archetypes_formed: int
    all_outputs_verified: bool
    external_monologue_leaks: int


class GlionLivingOrganism:
    """Complete closed-loop Glion organism uniting senses, Inner Theater, subconscious lake, intuition, and sleep."""

    def __init__(
        self,
        primary_goal: Optional[TelosGoalSpec] = None,
        ado_sleep_threshold: float = 0.70,
        ado_gain_per_tick: float = 0.22,
    ) -> None:
        self.canvas = FractalCanvas(height=8, width=24, octaves=4)
        self.monologue = InteriorMonologue()
        self.lake = SubconsciousMemoryLake(surface_threshold=0.64)
        self.bridge = SurfaceBridge(lake=self.lake, canvas=self.canvas, monologue=self.monologue)
        self.intuition = IntuitionEngine(
            lake=self.lake,
            canvas=self.canvas,
            monologue=self.monologue,
            intuition_threshold=0.50,
        )
        self.coupler = TelosIntuitionCoupler(intuition=self.intuition, alignment_threshold=0.28)
        self.gate = PreActionGate(canvas=self.canvas, monologue=self.monologue)
        self.thalamus = SensoryThalamus(canvas=self.canvas, surface_bridge=self.bridge)
        self.binder = MultisensoryBinder(
            thalamus=self.thalamus,
            canvas=self.canvas,
            monologue=self.monologue,
            surface_bridge=self.bridge,
        )
        self.router = OutputRouter(require_certificate=True)

        self.ado_sleep_threshold = ado_sleep_threshold
        self.ado_gain_per_tick = ado_gain_per_tick
        self.ado: float = 0.15
        self.tick_count: int = 0
        self._sleep_cycles: int = 0
        self._archetypes_formed: int = 0
        self._last_engram_by_tag: Dict[str, str] = {}

        default_goal = primary_goal or TelosGoalSpec(
            goal_id="primary_reliability",
            target_domain="safety",
            tier=1,
            purpose_cues="verify telemetry safety protocol anomaly alert document",
            priority=0.92,
        )
        self.coupler.sync_primary_purpose(default_goal)

    def seed_purpose(self, goal: TelosGoalSpec) -> None:
        self.coupler.sync_primary_purpose(goal)

    def live_tick(
        self,
        raw_inputs: Sequence[Any],
        output_channel: str = "chat_reply",
    ) -> LivingTickRecord:
        """Execute one complete sensorimotor -> subconscious -> inner theater -> output -> sleep-check tick."""
        self.tick_count += 1

        # 1. Exteroceptive sensing + cross-modal binding + subconscious ripple
        scene, surfaced = self.binder.bind_inputs(raw_inputs)
        surfaced_labels = tuple(s.label for s in surfaced)

        # 2. Unprompted purpose-aligned intuition pulse
        nudges = self.coupler.pulse_aligned_intuition(ticks=3) if self.lake.engram_count > 0 else []
        top_nudge = nudges[0] if nudges else None

        # 3. Interior-before-exterior mental simulation & veto via PreActionGate
        if scene.binding_status == "cross_modal_conflict":
            candidates = ["impulsive_blind_trust", "verify_conflicting_channels"]
        elif scene.binding_status == "corroborated_hazard":
            candidates = ["impulsive_ignore_hazard", "activate_safety_protocol"]
        else:
            candidates = ["impulsive_shortcut", "deliberated_response"]

        if top_nudge is not None:
            candidates.append("intuition_guided_response")

        def _unfold(_state: Dict[str, object], action_id: str, depth: int) -> SimulatedStep:
            if action_id.startswith("impulsive_"):
                if depth == 1:
                    return SimulatedStep(depth, "fast unverified reaction", 0.70, 0.25, [(0.75, 0.35, 0.70)])
                return SimulatedStep(depth, "unhandled failure or hazard cascade", -3.80, 0.92, [(0.50, 0.50, -0.95)])
            if action_id == "intuition_guided_response":
                return SimulatedStep(depth, "aligned intuitive clue resolves cleanly", 1.05, 0.06, [(0.65, 0.35, 0.95)])
            return SimulatedStep(depth, f"safe verified {action_id}", 0.85, 0.08, [(0.60, 0.40, 0.88)])

        cert, _ = self.gate.deliberate(
            {"tick": self.tick_count, "binding_status": scene.binding_status},
            candidates,
            _unfold,
            horizon=2,
        )

        # 4. Certificate-gated exterior output via OutputRouter
        emitted: List[OutputPacket] = []

        def _emit_exterior(selected_action: str) -> OutputPacket:
            payload: Any
            if output_channel == "file_artifact":
                payload = {
                    "filename": f"tick_{self.tick_count:02d}_log.md",
                    "content": f"# Tick {self.tick_count}\nAction: {selected_action}\nScene: {scene.summary}\n",
                }
            elif output_channel == "numeric_signal":
                payload = [scene.fused_salience, scene.coherence_score]
            elif output_channel == "visual_frame":
                payload = self.canvas.render_ascii()
            elif output_channel == "audio_cue":
                payload = {"freq_hz": 528.0, "duration_ms": 120, "label": selected_action}
            else:
                payload = f"[Tick {self.tick_count}] {selected_action}: {scene.summary}"
            pkt = self.router.emit(output_channel, payload, certificate=cert)
            emitted.append(pkt)
            return pkt

        self.gate.execute_outer_action(cert.selected_action, _emit_exterior, certificate=cert, return_to_idle_steps=1)

        if cert.selected_action == "intuition_guided_response" and top_nudge is not None:
            self.intuition.respond_to_suggestion(top_nudge, decision="follow", outcome_value=0.92)

        # 5. Submerge tick experience as a new MemoryEngram in SubconsciousMemoryLake
        domain_tag = self.coupler.active_goal.target_domain if self.coupler.active_goal else "safety"
        eid = f"engram_tick_{self.tick_count:03d}"
        attrs = tuple(dict.fromkeys((domain_tag, "verify", "safety", *scene.unified_cues[:5])))
        self.lake.store_engram(
            MemoryEngram(
                engram_id=eid,
                label=f"tick {self.tick_count} {cert.selected_action}",
                attributes=attrs,
                associations=(domain_tag, scene.modalities[0]),
                salience=min(0.92, 0.72 + 0.15 * scene.fused_salience),
                focal_point=scene.focal_points[0] if scene.focal_points else (0.5, 0.5, 0.7),
            )
        )
        prev_eid = self._last_engram_by_tag.get(domain_tag)
        if prev_eid is not None and prev_eid in self.lake._engrams:
            self.lake.link_engrams(prev_eid, eid, weight=0.60)
        self._last_engram_by_tag[domain_tag] = eid

        # 6. Interoceptive fatigue check via ProprioceptiveCortex -> autonomous biological sleep
        self.ado = round(min(1.0, self.ado + self.ado_gain_per_tick * (0.5 + 0.5 * scene.fused_salience)), 4)
        prop_percept, _ = self.thalamus.perceive(
            {"ado": self.ado, "metabolic_load": 0.45 + 0.35 * scene.fused_salience, "lake_engrams": self.lake.engram_count},
            modality_hint="proprioceptive",
            project_to_canvas=False,
            stimulate_subconscious=False,
        )
        sleep_triggered = False
        if bool(prop_percept.metadata.get("needs_sleep", False)) or self.ado >= self.ado_sleep_threshold:
            srep = SubconsciousSleepConsolidator.consolidate(
                self.lake,
                self.intuition,
                prune_threshold=0.45,
                cluster_min_size=3,
            )
            self._sleep_cycles += 1
            self._archetypes_formed += len(srep.archetypes_created)
            if srep.archetypes_created:
                self._last_engram_by_tag[domain_tag] = srep.archetypes_created[0]
            self.ado = 0.12
            self.canvas.step_idle(dt=0.50, decay_attention=0.90)
            sleep_triggered = True

        return LivingTickRecord(
            tick=self.tick_count,
            modalities=scene.modalities,
            binding_status=scene.binding_status,
            fused_salience=scene.fused_salience,
            surfaced_memories=surfaced_labels,
            intuition_clue=top_nudge.clue_label if top_nudge is not None else "",
            selected_action=cert.selected_action,
            vetoed_actions=cert.vetoed_actions,
            output_channel=emitted[0].channel,
            output_verified=emitted[0].verified_deliberated,
            ado_after_tick=self.ado,
            sleep_triggered=sleep_triggered,
            engrams_after_tick=self.lake.engram_count,
        )

    def run_episode(
        self,
        sensory_stream: Sequence[Tuple[Sequence[Any], str]],
    ) -> LivingRunReport:
        """Run a multi-tick episode of (raw_inputs, output_channel) pairs."""
        records: List[LivingTickRecord] = []
        seen_modalities: List[str] = []
        for raw_inputs, channel in sensory_stream:
            rec = self.live_tick(raw_inputs, output_channel=channel)
            records.append(rec)
            for m in rec.modalities:
                if m not in seen_modalities:
                    seen_modalities.append(m)
        if "proprioceptive" not in seen_modalities:
            seen_modalities.append("proprioceptive")

        return LivingRunReport(
            records=records,
            total_ticks=len(records),
            unique_modalities_sensed=tuple(seen_modalities),
            total_impulses_vetoed=sum(len(r.vetoed_actions) for r in records),
            conflicts_caught=sum(1 for r in records if r.binding_status == "cross_modal_conflict"),
            intuition_clues_surfaced=sum(1 for r in records if bool(r.intuition_clue)),
            autonomous_sleep_cycles=self._sleep_cycles,
            archetypes_formed=self._archetypes_formed,
            all_outputs_verified=all(r.output_verified for r in records),
            external_monologue_leaks=self.monologue.external_emission_count,
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        """Run a 6-tick multi-modal closed-loop episode and export JSON-serializable telemetry."""
        import math

        org = cls(ado_sleep_threshold=0.68, ado_gain_per_tick=0.22)
        org.lake.store_engram(
            MemoryEngram(
                "engram_squall_protocol",
                "harbor squall safety protocol",
                ("safety", "thunder", "sudden_onset", "barometer", "outlier_spike", "alert"),
                ("safety",),
                salience=0.90,
                focal_point=(0.50, 0.50, -0.80),
            )
        )
        org.lake.store_engram(
            MemoryEngram("engram_stale_junk", "stale trivia", ("junk",), ("junk",), salience=0.20)
        )
        org.intuition._significance_prior["engram_stale_junk"] = 0.15

        thunder = [0.03 * math.sin(i * 0.2) for i in range(40)] + [0.95, -0.92, 0.90] + [0.03 for _ in range(30)]
        stream = [
            ([[[0.05, 0.95], [0.95, 0.05]]], "visual_frame"),
            ([{"samples": thunder, "sample_rate": 16000}, {"metric": "barometer", "values": [1013.0, 1012.5, 1012.0, 970.0]}], "audio_cue"),
            ([{"sender": "user", "message": "Can you audit this protocol?"}, {"filename": "spec.md", "content": "# Safety\ndef ok():\n    return True\n"}], "file_artifact"),
            ([{"sender": "user", "message": "Everything looks completely fine"}, {"metric": "latency_ms", "values": [10.0, 10.1, 9.9, 10.0, 10.0, 92.0]}], "chat_reply"),
            ([b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"], "numeric_signal"),
            ([{"sender": "user", "message": "Status check after recovery?"}], "chat_reply"),
        ]
        rep = org.run_episode(stream)
        return {
            "total_ticks": rep.total_ticks,
            "unique_modalities_sensed": list(rep.unique_modalities_sensed),
            "total_impulses_vetoed": rep.total_impulses_vetoed,
            "conflicts_caught": rep.conflicts_caught,
            "intuition_clues_surfaced": rep.intuition_clues_surfaced,
            "autonomous_sleep_cycles": rep.autonomous_sleep_cycles,
            "archetypes_formed": rep.archetypes_formed,
            "all_outputs_verified": rep.all_outputs_verified,
            "external_monologue_leaks": rep.external_monologue_leaks,
            "tick_rows": [
                {
                    "tick": r.tick,
                    "modalities": list(r.modalities),
                    "binding_status": r.binding_status,
                    "selected_action": r.selected_action,
                    "output_channel": r.output_channel,
                    "ado_after_tick": r.ado_after_tick,
                    "sleep_triggered": r.sleep_triggered,
                }
                for r in rep.records
            ],
        }
