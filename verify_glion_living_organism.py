"""Verification Suite 65: Brick 46 — GlionLivingOrganism Unified Closed-Loop Episode."""

from __future__ import annotations

import math

from inner_theater import MemoryEngram
from sim_env.glion_living_organism import GlionLivingOrganism


def main() -> None:
    org = GlionLivingOrganism(ado_sleep_threshold=0.68, ado_gain_per_tick=0.22)
    # Seed one prior safety engram and one low-utility noise engram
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
        # Tick 1: Visual high-contrast frame -> visual_frame output
        ([[[0.05, 0.95], [0.95, 0.05]]], "visual_frame"),
        # Tick 2: Corroborated auditory + numerical storm hazard -> audio_cue output
        ([{"samples": thunder, "sample_rate": 16000}, {"metric": "barometer", "values": [1013.0, 1012.5, 1012.0, 970.0]}], "audio_cue"),
        # Tick 3: Chat question + attached Markdown spec -> file_artifact output
        ([{"sender": "user", "message": "Can you audit this protocol?"}, {"filename": "spec.md", "content": "# Safety\ndef ok():\n    return True\n"}], "file_artifact"),
        # Tick 4: Cross-modal conflict (calm chat vs. latency spike) -> chat_reply output (also triggers sleep!)
        ([{"sender": "user", "message": "Everything looks completely fine"}, {"metric": "latency_ms", "values": [10.0, 10.1, 9.9, 10.0, 10.0, 92.0]}], "chat_reply"),
        # Tick 5: Unknown binary blob -> numeric_signal output
        ([b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"], "numeric_signal"),
        # Tick 6: Chat follow-up after sleep washout -> chat_reply output
        ([{"sender": "user", "message": "Status check after recovery?"}], "chat_reply"),
    ]

    rep = org.run_episode(stream)
    assert rep.total_ticks == 6
    assert len(rep.unique_modalities_sensed) == 7, f"Expected all 7 modalities, got {rep.unique_modalities_sensed}"
    assert rep.total_impulses_vetoed == 6
    assert rep.conflicts_caught >= 1
    assert rep.autonomous_sleep_cycles >= 1, "Expected ProprioceptiveCortex to trigger autonomous sleep."
    assert rep.archetypes_formed >= 1, "Expected sleep consolidation to compress engrams into Archetype Engram."
    assert "engram_stale_junk" not in org.lake._engrams, "Expected stale junk engram to be pruned during sleep."
    assert rep.all_outputs_verified is True
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Glion Living Organism (Brick 46): ticks={rep.total_ticks} | "
        f"modalities={len(rep.unique_modalities_sensed)}/7 | impulses_vetoed={rep.total_impulses_vetoed}/6 | "
        f"conflicts_caught={rep.conflicts_caught} | intuition_clues={rep.intuition_clues_surfaced} | "
        f"auto_sleeps={rep.autonomous_sleep_cycles} (archetypes={rep.archetypes_formed}) | "
        f"all_outputs_verified={rep.all_outputs_verified} leaks={rep.external_monologue_leaks}"
    )
    print("All Glion Living Organism checks passed.")


if __name__ == "__main__":
    main()
