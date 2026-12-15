"""Verification Suite 54: Brick 35 — Subconscious Memory Lake & Surface Bridge."""

from __future__ import annotations

from inner_theater import (
    FractalCanvas,
    InteriorMonologue,
    MemoryEngram,
    PreActionGate,
    SimulatedStep,
    SubconsciousMemoryLake,
    SurfaceBridge,
)


def build_populated_lake() -> SubconsciousMemoryLake:
    lake = SubconsciousMemoryLake(surface_threshold=0.70)
    lake.store_engram(
        MemoryEngram(
            engram_id="engram_blue_fish",
            label="sapphire reef fish",
            attributes=("blue", "fish", "scales", "swim", "water"),
            associations=("ocean", "lake"),
            salience=0.85,
            focal_point=(0.25, 0.55, 0.80),
        )
    )
    lake.store_engram(
        MemoryEngram(
            engram_id="engram_red_wings",
            label="scarlet cardinal wings",
            attributes=("red", "wings", "feathers", "glide"),
            associations=("flight", "bird"),
            salience=0.82,
            focal_point=(0.55, 0.30, 0.85),
        )
    )
    lake.store_engram(
        MemoryEngram(
            engram_id="engram_cat_tail",
            label="curled feline tail",
            attributes=("cat", "tail", "agile", "balance"),
            associations=("feline", "whiskers"),
            salience=0.80,
            focal_point=(0.80, 0.65, 0.75),
        )
    )
    lake.store_engram(
        MemoryEngram(
            engram_id="engram_storm_shelter",
            label="harbor storm protocol",
            attributes=("thunder", "barometer", "storm", "anchor", "harbor"),
            associations=("rain", "lightning", "safety"),
            salience=0.90,
            focal_point=(0.50, 0.50, -0.60),
        )
    )
    lake.store_engram(
        MemoryEngram(
            engram_id="engram_distractor",
            label="rusty bicycle gear",
            attributes=("metal", "chain", "sprocket", "garage"),
            associations=("grease",),
            salience=0.40,
            focal_point=(0.15, 0.15, 0.30),
        )
    )
    # Associative links below the surface
    lake.link_engrams("engram_blue_fish", "engram_red_wings", weight=0.55)
    lake.link_engrams("engram_red_wings", "engram_cat_tail", weight=0.55)
    return lake


def main() -> None:
    lake = build_populated_lake()
    canvas = FractalCanvas(height=8, width=24, octaves=4)
    monologue = InteriorMonologue()
    bridge = SurfaceBridge(lake=lake, canvas=canvas, monologue=monologue)
    gate = PreActionGate(canvas=canvas, monologue=monologue)

    # 1. Vague conscious query -> chimeric synthesis jumps out of the water
    ideas = bridge.query_and_surface("blue fish with red wings and cat tail", incubation_ticks=3)
    chimeras = [i for i in ideas if i.is_chimera]
    assert len(chimeras) >= 1, f"Expected chimeric idea to surface, got: {ideas}"
    chimera = chimeras[0]
    assert set(chimera.source_engrams) == {"engram_blue_fish", "engram_cat_tail", "engram_red_wings"}
    assert {"blue", "fish", "red", "wings", "cat", "tail"}.issubset(set(chimera.matched_cues))
    assert canvas.active_label.startswith("surfaced:")
    assert lake.hidden_search_ops > 0

    # Verify distractor stayed submerged
    assert all("distractor" not in i.idea_id for i in ideas)

    # 2. External stimulus trigger (unprompted by conscious query)
    stim_ideas = bridge.trigger_by_stimulus("distant thunder and dropping barometer", incubation_ticks=3)
    assert len(stim_ideas) >= 1, f"External stimulus failed to surface memory: {stim_ideas}"
    assert stim_ideas[0].trigger_source == "external_stimulus"
    assert stim_ideas[0].source_engrams == ("engram_storm_shelter",)

    # 3. Surfaced insight feeds PreActionGate before exterior action
    def storm_unfold(_state, action_id: str, depth: int) -> SimulatedStep:
        if action_id == "ignore_storm":
            return SimulatedStep(depth, "squall capsizes boat", -3.0, 0.90, [(0.5, 0.5, -0.95)])
        return SimulatedStep(depth, "secured in harbor shelter", 0.85, 0.08, [(0.5, 0.4, 0.90)])

    cert, _ = gate.deliberate(
        {"surfaced": stim_ideas[0].label},
        ["ignore_storm", "harbor_storm_protocol"],
        storm_unfold,
        horizon=2,
    )
    assert cert.selected_action == "harbor_storm_protocol"
    assert "ignore_storm" in cert.vetoed_actions
    outcome = gate.execute_outer_action(cert.selected_action, lambda a: f"executed:{a}", certificate=cert)
    assert outcome == "executed:harbor_storm_protocol"
    assert monologue.external_emission_count == 0

    print(
        f"[PASS] Glion Subconscious Memory Lake (Brick 35): "
        f"chimera='{chimera.label}' (buoyancy={chimera.buoyancy:.2f}, sources={len(chimera.source_engrams)}) | "
        f"stimulus_surfaced='{stim_ideas[0].label}' | "
        f"hidden_ops={lake.hidden_search_ops} | "
        f"post_surface_action={cert.selected_action} (vetoed={list(cert.vetoed_actions)})"
    )
    print("All Glion Subconscious Memory Lake checks passed.")


if __name__ == "__main__":
    main()
