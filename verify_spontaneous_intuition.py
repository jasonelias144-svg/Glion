"""Verification Suite 55: Brick 36 — Spontaneous Intuition Engine (Unprompted Non-Compelling Clues)."""

from __future__ import annotations

from inner_theater import (
    FractalCanvas,
    InteriorMonologue,
    IntuitionEngine,
    MemoryEngram,
    PreActionGate,
    SimulatedStep,
    SubconsciousMemoryLake,
)


def main() -> None:
    lake = SubconsciousMemoryLake()
    lake.store_engram(
        MemoryEngram(
            engram_id="engram_clock_skew",
            label="check distributed clock skew",
            attributes=("drift", "timeout", "skew", "timestamp", "sync"),
            associations=("quorum", "latency"),
            salience=0.88,
            focal_point=(0.68, 0.38, 0.85),
        )
    )
    lake.store_engram(
        MemoryEngram(
            engram_id="engram_coffee_break",
            label="rearrange desk plants",
            attributes=("plant", "sunlight", "window", "leaf"),
            associations=("botany",),
            salience=0.45,
            focal_point=(0.25, 0.75, 0.40),
        )
    )
    lake.store_engram(
        MemoryEngram(
            engram_id="engram_heartbeat_jitter",
            label="inspect peer heartbeat jitter",
            attributes=("jitter", "timeout", "peer", "sync", "drift"),
            associations=("network", "quorum"),
            salience=0.82,
            focal_point=(0.42, 0.45, 0.78),
        )
    )
    lake.link_engrams("engram_clock_skew", "engram_heartbeat_jitter", weight=0.65)

    canvas = FractalCanvas(height=8, width=24, octaves=4)
    monologue = InteriorMonologue()
    intuition = IntuitionEngine(lake=lake, canvas=canvas, monologue=monologue, intuition_threshold=0.58)
    gate = PreActionGate(canvas=canvas, monologue=monologue)

    # Register a silent unresolved open loop below the surface (NO conscious query issued!)
    intuition.register_background_tension(
        "open_loop_quorum_flakiness",
        "intermittent sync timeout drift across quorum peers",
        weight=0.90,
    )

    prior_before = intuition.significance_prior("engram_clock_skew")

    # 1. Idle pulses with ZERO conscious query -> spontaneous intuition arrives 'from nowhere'
    suggestions = intuition.pulse_idle(ticks=6)
    assert len(suggestions) >= 1, "Expected at least one spontaneous intuitive suggestion during idle drift."
    assert monologue.count_by_role("query") == 0, "Intuition should arise without any conscious query."
    assert monologue.count_by_role("intuition") >= 1

    first = suggestions[0]
    assert first.compelling is False, "Intuition must NEVER compel action."
    assert first.rationale_opaque is True, "Hidden subconscious rationale must stay opaque."
    assert first.source_engrams[0] in {"engram_clock_skew", "engram_heartbeat_jitter"}

    # 2. Prove non-compulsion: conscious agent can freely IGNORE a suggestion with zero outer action
    ignored_rec = intuition.respond_to_suggestion(first, decision="ignore")
    assert ignored_rec["decision"] == "ignore"
    assert len(gate.executed_log) == 0, "Ignoring an intuition must cause zero exterior actions."

    # 3. Follow a subsequent intuitive clue into PreActionGate (competing freely against 'do_nothing')
    more = intuition.pulse_idle(ticks=6)
    clue = more[0] if more else first

    def clue_unfold(_state, action_id: str, depth: int) -> SimulatedStep:
        if action_id == clue.suggested_action:
            return SimulatedStep(depth, "uncovered root cause of quorum drift", 0.95, 0.08, [(0.7, 0.35, 0.92)])
        return SimulatedStep(depth, "status quo persists with unresolved drift", 0.10, 0.15, [(0.5, 0.5, 0.20)])

    cert, _ = gate.deliberate(
        {"optional_clue": clue.clue_label},
        ["do_nothing", clue.suggested_action],
        clue_unfold,
        horizon=2,
    )
    assert cert.selected_action == clue.suggested_action
    outer = gate.execute_outer_action(cert.selected_action, lambda a: f"investigated:{a}", certificate=cert)
    assert outer == f"investigated:{clue.suggested_action}"

    # 4. Following the clue paid off -> subconscious significance prior increases
    follow_rec = intuition.respond_to_suggestion(clue, decision="follow", outcome_value=0.95)
    target_eid = clue.source_engrams[0]
    prior_after = intuition.significance_prior(target_eid)
    assert prior_after > 0.55, f"Expected significance prior to rise after payoff: {prior_after}"
    assert monologue.external_emission_count == 0

    print(
        f"[PASS] Glion Spontaneous Intuition (Brick 36): "
        f"unprompted_clues={len(intuition.emitted_suggestions)} (queries=0) | "
        f"first='{first.clue_label}' (compelling={first.compelling}, opaque={first.rationale_opaque}) | "
        f"ignore_verified=True | followed='{clue.suggested_action}' | "
        f"prior({target_eid}): {prior_before:.2f} -> {prior_after:.4f}"
    )
    print("All Glion Spontaneous Intuition checks passed.")


if __name__ == "__main__":
    main()
