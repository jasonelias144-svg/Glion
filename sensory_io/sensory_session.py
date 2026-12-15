"""Unified SensorySession orchestrating all 7 Sensory Cortices, MultisensoryBinder & OutputRouter for live /senses telemetry."""

from __future__ import annotations

import math
from typing import Any, Dict, List

from inner_theater import (
    FractalCanvas,
    InteriorMonologue,
    MemoryEngram,
    PreActionGate,
    SimulatedStep,
    SubconsciousMemoryLake,
    SurfaceBridge,
)
from sensory_io.multisensory_binder import MultisensoryBinder
from sensory_io.output_router import OutputRouter
from sensory_io.sensory_thalamus import SensoryThalamus


class SensorySession:
    """Runs a full 7-cortex + multisensory binding + certificate-gated output cycle and exports telemetry."""

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        canvas = FractalCanvas(height=8, width=24, octaves=4)
        monologue = InteriorMonologue()
        lake = SubconsciousMemoryLake(surface_threshold=0.62)
        lake.store_engram(
            MemoryEngram(
                "engram_squall_protocol",
                "multi-sensor squall evacuation protocol",
                ("high_contrast", "sudden_onset", "thunder", "barometer", "outlier_spike", "alert"),
                ("storm", "safety"),
                salience=0.92,
                focal_point=(0.50, 0.50, -0.85),
            )
        )
        bridge = SurfaceBridge(lake=lake, canvas=canvas, monologue=monologue)
        thalamus = SensoryThalamus(canvas=canvas, surface_bridge=bridge)
        binder = MultisensoryBinder(thalamus=thalamus, canvas=canvas, monologue=monologue, surface_bridge=bridge)
        gate = PreActionGate(canvas=canvas, monologue=monologue)
        router = OutputRouter(require_certificate=True)

        # Route all 7 distinct modalities through SensoryThalamus
        thunder = [0.03 * math.sin(i * 0.2) for i in range(50)] + [0.95, -0.94, 0.90] + [0.03 for _ in range(30)]
        samples_by_sense = [
            [[0.05, 0.95], [0.95, 0.05]],
            {"samples": thunder, "sample_rate": 16000},
            {"sender": "operator", "message": "Urgent: check quorum status?"},
            {"filename": "spec.md", "content": "# Glion Spec\ndef run():\n    return True\n"},
            {"metric": "barometer", "values": [1013.0, 1012.8, 1012.5, 1012.4, 1012.2, 972.0]},
            {"ado": 0.84, "metabolic_load": 0.72, "lake_engrams": 14},
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR",
        ]
        cortex_rows: List[Dict[str, Any]] = []
        for raw in samples_by_sense:
            p, _ = thalamus.perceive(raw, project_to_canvas=False, stimulate_subconscious=False)
            cortex_rows.append(
                {
                    "modality": p.modality,
                    "salience": p.salience,
                    "cues": list(p.cues[:5]),
                    "summary": p.summary,
                }
            )

        # Multisensory binding: corroborated hazard + cross-modal conflict
        scene_hazard, surfaced_h = binder.bind_inputs(
            [
                {"samples": thunder, "sample_rate": 16000},
                {"metric": "barometer", "values": [1013.0, 1012.8, 1012.5, 1012.4, 1012.2, 972.0]},
            ]
        )
        scene_conflict, _ = binder.bind_inputs(
            [
                {"sender": "operator", "message": "Everything looks calm and normal"},
                {"metric": "latency_ms", "values": [12.0, 12.1, 11.9, 12.0, 12.2, 95.0]},
                {"ado": 0.88, "metabolic_load": 0.92, "lake_engrams": 15},
            ]
        )

        # Certificate-gated exterior output
        cert, _ = gate.deliberate(
            {"binding_status": scene_conflict.binding_status},
            ["trust_chat_blindly", "verify_telemetry_first"],
            lambda _s, a, d: (
                SimulatedStep(d, "outage", -3.5, 0.90, [(0.5, 0.5, -0.95)])
                if a == "trust_chat_blindly"
                else SimulatedStep(d, "telemetry verified", 0.92, 0.08, [(0.65, 0.40, 0.90)])
            ),
            horizon=2,
        )
        router.emit("chat_reply", "Cross-modal conflict detected; verifying telemetry first.", certificate=cert)
        router.emit("file_artifact", {"filename": "sensory_audit.md", "content": "# Audit\nOK"}, certificate=cert)
        router.emit("numeric_signal", [scene_hazard.fused_salience, scene_conflict.coherence_score], certificate=cert)
        router.emit("visual_frame", canvas.render_ascii(), certificate=cert)
        router.emit("audio_cue", {"freq_hz": 528.0, "duration_ms": 150}, certificate=cert)
        router.emit("generic_payload", {"status": "verified"}, certificate=cert)

        return {
            "cortices_active": len(cortex_rows),
            "cortex_rows": cortex_rows,
            "hazard_fused_salience": scene_hazard.fused_salience,
            "hazard_surfaced_memory": surfaced_h[0].label if surfaced_h else "",
            "conflict_status": scene_conflict.binding_status,
            "conflict_coherence": scene_conflict.coherence_score,
            "conflict_selected_action": cert.selected_action,
            "conflict_vetoed_actions": list(cert.vetoed_actions),
            "output_channels_verified": len(router.emitted_packets),
            "all_outputs_deliberated": all(p.verified_deliberated for p in router.emitted_packets),
        }
