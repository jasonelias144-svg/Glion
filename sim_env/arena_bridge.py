"""ArenaBridge connecting ChallengeArena objective verification to FederatedCoordinator and live Order-1 sockets."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from fractal_chem import EpistemicStatus
from sim_env.challenge_arena import ArenaChallenge, ArenaStepOutcome, ChallengeArena
from sim_env.federated_coordinator import FederatedCoordinator


@dataclass(frozen=True)
class ArenaTickReport:
    """Combined telemetry from one closed-loop ChallengeArena <-> FederatedCoordinator step."""

    challenge_id: str
    domain: str
    executing_agent_id: Optional[str]
    selected_specialist_id: Optional[str]
    selected_tier: str
    delegated: bool
    raw_payload: str
    arena_outcome: ArenaStepOutcome
    epistemic_status: EpistemicStatus


class ArenaBridge:
    """Runs live ChallengeArena prompts through FederatedCoordinator sockets and feeds objective grades back to the immune guard."""

    def __init__(self, arena: ChallengeArena, coordinator: FederatedCoordinator) -> None:
        self.arena = arena
        self.coordinator = coordinator

    def run_challenge(
        self,
        primary_agent_id: str,
        challenge: ArenaChallenge,
    ) -> ArenaTickReport:
        """Route a live arena challenge through Order-1 sockets, grade the real payload, and update organism chemistry."""
        primary = self.coordinator.agents[primary_agent_id]
        dom = challenge.domain

        # Elevate domain NE/ACh proportionally to challenge difficulty so ChemicalTierRouter can escalate naturally
        if challenge.difficulty >= 0.75:
            primary.field.set_level(dom, "NE", 1.25)
            primary.field.set_level(dom, "ACh", 1.15)
        else:
            primary.field.set_level(dom, "NE", 0.25)
            primary.field.set_level(dom, "ACh", 0.25)

        # 1. Ask router to select eligible specialist (or reflex cache)
        cands = self.coordinator.agent_candidates.get(primary_agent_id, {}).get(dom, [])
        decision = self.coordinator.router.select(
            domain=dom,
            query=challenge.prompt,
            candidate_ids=cands,
            field=primary.field,
            socket_pool=primary.socket_pool,
            immune_guard=primary.immune_guard,
            plan_cache=primary.plan_cache,
        )

        # Peek at the actual Order-1 socket payload so the arena grades real model output (not a pre-baked float)
        raw_payload = ""
        if decision.cache_reflex_hit:
            raw_payload = primary.plan_cache.get(challenge.prompt, "")
        elif decision.selected_specialist_id is not None and primary.socket_pool.has_socket(decision.selected_specialist_id):
            chem_ctx = {
                "domain": dom,
                "NE": primary.field.get(dom, "NE"),
                "ACh": primary.field.get(dom, "ACh"),
                "ADO": primary.field.get(dom, "ADO"),
            }
            preview = primary.socket_pool.invoke(decision.selected_specialist_id, dom, challenge.prompt, chem_ctx)
            raw_payload = preview.payload

        # 2. Objective arena grading -> tamper-proof external_verification v_ext
        arena_outcome = self.arena.evaluate_action(challenge, raw_payload)

        # 3. Feed objective v_ext back into FederatedCoordinator so immune guard, counterexamples & chemistry update honestly
        fed_res = self.coordinator.dispatch(
            primary_agent_id=primary_agent_id,
            tick=challenge.tick,
            domain=dom,
            query=challenge.prompt,
            external_verification=arena_outcome.external_verification,
            steps_used=2 if challenge.difficulty < 0.75 else 5,
            metabolic_load=0.05,
            epoch="arena_live",
        )

        return ArenaTickReport(
            challenge_id=challenge.challenge_id,
            domain=dom,
            executing_agent_id=fed_res.executing_agent_id,
            selected_specialist_id=fed_res.selected_specialist_id,
            selected_tier=fed_res.selected_tier,
            delegated=fed_res.delegated,
            raw_payload=raw_payload,
            arena_outcome=arena_outcome,
            epistemic_status=fed_res.status,
        )
