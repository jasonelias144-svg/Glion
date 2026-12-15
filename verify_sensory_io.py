"""Verification Suite 62: Brick 43 — Glion Sensory Cortices, SensoryThalamus & Symmetric OutputRouter."""

from __future__ import annotations

import math

from inner_theater import (
    FractalCanvas,
    InteriorMonologue,
    MemoryEngram,
    PreActionGate,
    SimulatedStep,
    SubconsciousMemoryLake,
    SurfaceBridge,
)
from sensory_io import OutputRouter, SensoryThalamus


def main() -> None:
    canvas = FractalCanvas(height=8, width=24, octaves=4)
    monologue = InteriorMonologue()
    lake = SubconsciousMemoryLake(surface_threshold=0.65)
    lake.store_engram(
        MemoryEngram(
            "engram_storm_alert",
            "harbor storm protocol",
            ("auditory", "thunder", "sudden_onset", "alert"),
            ("safety",),
            salience=0.92,
            focal_point=(0.50, 0.50, -0.80),
        )
    )
    bridge = SurfaceBridge(lake=lake, canvas=canvas, monologue=monologue)
    thalamus = SensoryThalamus(canvas=canvas, surface_bridge=bridge)

    # 1. Visual Cortex (2D high-contrast checkerboard / edge image)
    img = [[0.05, 0.05, 0.95, 0.95], [0.05, 0.05, 0.95, 0.95], [0.95, 0.95, 0.05, 0.05], [0.95, 0.95, 0.05, 0.05]]
    p_vis, _ = thalamus.perceive(img)
    assert p_vis.modality == "visual"
    assert "high_contrast" in p_vis.cues and "sharp_edges" in p_vis.cues

    # 2. Auditory Cortex (1D waveform with a sudden loud thunderclap transient -> stirs SubconsciousMemoryLake!)
    samples = [0.04 * math.sin(i * 0.2) for i in range(60)] + [0.95, -0.92, 0.88] + [0.03 * math.sin(i * 0.2) for i in range(40)]
    p_aud, aud_surfaced = thalamus.perceive({"samples": samples, "sample_rate": 16000})
    assert p_aud.modality == "auditory"
    assert "sudden_onset" in p_aud.cues
    assert len(aud_surfaced) >= 1 and aud_surfaced[0].source_engrams == ("engram_storm_alert",)

    # 3. Chat Text Cortex (separate from File Text!)
    p_chat, _ = thalamus.perceive({"sender": "operator", "message": "Urgent: can we verify the quorum status now?"})
    assert p_chat.modality == "chat_text"
    assert p_chat.metadata["intent"] == "question"
    assert p_chat.features["is_urgent"] == 1.0

    # 4. File Text Cortex (structured document / source file)
    doc = {"filename": "protocol.md", "content": "# Glion Protocol\ndef verify():\n    return True\n# Metrics\nAccuracy 100%\n"}
    p_file, _ = thalamus.perceive(doc)
    assert p_file.modality == "file_text"
    assert "structured_headings" in p_file.cues and "source_code" in p_file.cues

    # 5. Numerical Cortex (time series with clear outlier spike)
    p_num, _ = thalamus.perceive({"metric": "latency_ms", "values": [10.0, 10.2, 9.8, 10.1, 10.0, 10.3, 9.9, 45.0]})
    assert p_num.modality == "numerical"
    assert p_num.metadata["has_anomaly"] is True and "outlier_spike" in p_num.cues

    # 6. Proprioceptive Cortex (internal body sense: high fatigue + full lake)
    p_prop, _ = thalamus.perceive({"ado": 0.84, "metabolic_load": 0.65, "lake_engrams": 14})
    assert p_prop.modality == "proprioceptive"
    assert p_prop.metadata["needs_sleep"] is True and "sleep_recommended" in p_prop.cues

    # 7. Fallback General Cortex (unknown binary blob)
    p_fb, _ = thalamus.perceive(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x12\x9f\x7a\xbc")
    assert p_fb.modality == "fallback_general"
    assert p_fb.features["byte_length"] == 20.0

    # 8. Symmetric OutputRouter enforces PreActionGate certificate before exterior output
    router = OutputRouter(require_certificate=True)
    blocked = False
    try:
        router.emit("chat_reply", "impulsive unsimulated reply", certificate=None)
    except PermissionError:
        blocked = True
    assert blocked, "OutputRouter failed to block un-deliberated exterior output!"

    gate = PreActionGate(canvas=canvas, monologue=monologue)
    cert, _ = gate.deliberate(
        {"stimulus": "auditory_storm"},
        ["respond_calmly"],
        lambda _s, a, d: SimulatedStep(d, "clear response", 0.9, 0.05, [(0.5, 0.5, 0.9)]),
        horizon=1,
    )
    pkt_chat = router.emit("chat_reply", "Storm onset detected; harbor protocol active.", certificate=cert)
    pkt_file = router.emit("file_artifact", {"filename": "report.md", "content": "# Status\nOK"}, certificate=cert)
    pkt_num = router.emit("numeric_signal", [0.72, 0.95], certificate=cert)
    pkt_vis = router.emit("visual_frame", canvas.render_ascii(), certificate=cert)
    pkt_aud = router.emit("audio_cue", {"freq_hz": 528.0, "duration_ms": 150}, certificate=cert)
    pkt_gen = router.emit("custom_unknown", {"raw": 123}, certificate=cert)

    assert len(router.emitted_packets) == 6
    assert all(p.verified_deliberated for p in router.emitted_packets)
    assert pkt_gen.channel == "generic_payload"

    modalities = [p.modality for p in thalamus.percept_history]
    assert modalities == [
        "visual",
        "auditory",
        "chat_text",
        "file_text",
        "numerical",
        "proprioceptive",
        "fallback_general",
    ]

    print(
        f"[PASS] Glion Sensory Cortices & Output Router (Brick 43): "
        f"cortices_routed={len(modalities)}/7 ({', '.join(modalities)}) | "
        f"auditory_triggered_memory='{aud_surfaced[0].label}' | "
        f"unsimulated_output_blocked={blocked} | output_channels={len(router.emitted_packets)}"
    )
    print("All Glion Sensory I/O checks passed.")


if __name__ == "__main__":
    main()
