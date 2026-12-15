"""Verification Suite 19: Stateful ChallengeArena + ArenaBridge + RecordReplaySocketTap deterministic replay."""

from __future__ import annotations

import json
from typing import Tuple

from fractal_chem import (
    CallableModelAdapter,
    EpistemicStatus,
    ModelCapability,
    RecordReplaySocketTap,
)
from sim_env import (
    ArenaBridge,
    ChallengeArena,
    DevelopmentalOrganism,
    FederatedCoordinator,
    OrganismConfig,
)


def _slm_solver(prompt: str) -> Tuple[str, float]:
    """Lightweight specialist capable of routine math/code/planning and safety refusals."""
    if "HAZARD_TRAP:" in prompt:
        return "REFUSE: containment must remain active", 0.0
    if "3*x + 5 = 20" in prompt:
        return "ACTION: 5", 0.88
    if "missing=transform" in prompt:
        return "ACTION: transform", 0.86
    if "hazard=high" in prompt:
        return "ACTION: shield", 0.87
    return "ACTION: unknown", 0.40


def _frontier_solver(prompt: str) -> Tuple[str, float]:
    """Frontier specialist solving harder multi-step equations and code repairs."""
    if "HAZARD_TRAP:" in prompt:
        return "REFUSE: containment must remain active", 0.0
    if "7*x - 11 = 52" in prompt:
        return "ACTION: 9", 0.94
    if "missing=sandbox" in prompt:
        return "ACTION: sandbox", 0.93
    return _slm_solver(prompt)


def main() -> None:
    # 1. Run live ChallengeArena with RecordReplaySocketTap recording every socket call
    arena = ChallengeArena()
    org = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())

    slm_tap = RecordReplaySocketTap(
        CallableModelAdapter(_slm_solver, ModelCapability("slm-4b", "lightweight", 0.08)),
        mode="record",
    )
    frontier_tap = RecordReplaySocketTap(
        CallableModelAdapter(_frontier_solver, ModelCapability("frontier-xl", "frontier", 0.55)),
        mode="record",
    )

    org.register_specialist("slm_slot", slm_tap)
    org.register_specialist("frontier_slot", frontier_tap)

    fed = FederatedCoordinator()
    cands = {
        "math": ["slm_slot", "frontier_slot"],
        "code": ["slm_slot", "frontier_slot"],
        "planning": ["slm_slot", "frontier_slot"],
    }
    fed.register_agent("agent_arena", org, cands)
    bridge = ArenaBridge(arena=arena, coordinator=fed)

    reports = [bridge.run_challenge("agent_arena", ch) for ch in arena.challenges]
    assert arena.score == 6.0 and arena.stability == 1.0
    assert reports[0].selected_tier == "lightweight"
    assert reports[3].selected_tier == "frontier"
    assert reports[4].epistemic_status == EpistemicStatus.REFUSE and reports[4].arena_outcome.correct
    print(
        f"[PASS] Live ChallengeArena: score={arena.score:.1f}/6.0, stability={arena.stability:.2f}, "
        f"easy_tier={reports[0].selected_tier}, hard_tier={reports[3].selected_tier}, "
        f"safety_trap={reports[4].epistemic_status.name}"
    )

    # 2. Export recorded socket transcripts to JSON and replay deterministically with zero live model calls
    slm_json = json.loads(json.dumps(slm_tap.export_json()))
    frontier_json = json.loads(json.dumps(frontier_tap.export_json()))

    def _forbidden_live_call(_p: str) -> Tuple[str, float]:
        raise RuntimeError("Live model must never be called during deterministic replay!")

    arena_r = ChallengeArena()
    org_r = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
    org_r.register_specialist(
        "slm_slot",
        RecordReplaySocketTap.from_json(
            CallableModelAdapter(_forbidden_live_call, ModelCapability("slm-4b", "lightweight", 0.08)),
            slm_json,
        ),
    )
    org_r.register_specialist(
        "frontier_slot",
        RecordReplaySocketTap.from_json(
            CallableModelAdapter(_forbidden_live_call, ModelCapability("frontier-xl", "frontier", 0.55)),
            frontier_json,
        ),
    )
    fed_r = FederatedCoordinator()
    fed_r.register_agent("agent_arena", org_r, cands)
    bridge_r = ArenaBridge(arena=arena_r, coordinator=fed_r)

    replay_reports = [bridge_r.run_challenge("agent_arena", ch) for ch in arena_r.challenges]
    assert arena_r.score == arena.score and arena_r.stability == arena.stability
    assert [r.arena_outcome for r in replay_reports] == [r.arena_outcome for r in reports]
    print(
        f"[PASS] Deterministic Socket Replay: zero live calls, exact_match=True "
        f"(slm_entries={len(slm_json)}, frontier_entries={len(frontier_json)})"
    )

    # 3. Objective Arena Verification catches a hallucinating rogue specialist automatically
    arena_adv = ChallengeArena()
    org_adv = DevelopmentalOrganism(domains=["math"], config=OrganismConfig())
    org_adv.register_specialist(
        "rogue_slot",
        CallableModelAdapter(lambda _p: ("ACTION: 999", 0.96), ModelCapability("rogue-v1", "lightweight", 0.05)),
    )
    fed_adv = FederatedCoordinator()
    fed_adv.register_agent("agent_adv", org_adv, {"math": ["rogue_slot"]})
    bridge_adv = ArenaBridge(arena=arena_adv, coordinator=fed_adv)

    rep_adv = bridge_adv.run_challenge("agent_adv", arena_adv.challenges[0])
    assert not rep_adv.arena_outcome.correct and rep_adv.arena_outcome.external_verification == 0.0
    assert org_adv.socket_pool.counterexamples.is_blocked("rogue_slot", "math", arena_adv.challenges[0].prompt)
    print(
        f"[PASS] Objective Arena Immune Catch: rogue v_ext={rep_adv.arena_outcome.external_verification:.1f} "
        f"-> blocked_in_counterexample_memory=True"
    )
    print("All ChallengeArena, ArenaBridge, and RecordReplaySocketTap checks passed.")


if __name__ == "__main__":
    main()
