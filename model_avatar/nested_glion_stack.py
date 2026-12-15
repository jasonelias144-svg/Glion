"""NestedGlionStack: Russian-Doll Model-Avatars (Glion-1 inside Glion-2 inside Glion-3) & Optimal Depth Law."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from model_avatar.glion_model_avatar import GlionModelAvatar
from model_avatar.operator_interface import OperatorIntent, OperatorProfile, SuitHudSnapshot
from model_avatar.world_interface import WorldActionResult, WorldStatePacket


@dataclass(frozen=True)
class NestedStackStepRecord:
    """Telemetry for a single synchronized step of a k-deep nested Russian-Doll Glion stack."""

    depth: int
    tick: int
    heterogeneous: bool
    layer_roles: Tuple[str, ...]
    layer_proposals: Tuple[str, ...]
    vetoes_triggered: int
    final_executed_action: str
    gross_world_reward: float
    nesting_overhead_cost: float
    net_utility: float
    external_monologue_leaks: int


@dataclass(frozen=True)
class DepthSweepPoint:
    """Single point on the Nesting Depth vs. Net Intelligence Amplification curve."""

    depth: int
    heterogeneous_gross: float
    heterogeneous_cost: float
    heterogeneous_net: float
    heterogeneous_net_ia: float
    homogeneous_net_ia: float


@dataclass(frozen=True)
class OptimalDepthAuditReport:
    """Quantitative proof of optimal nesting depth k* and Glion-50 bureaucracy/latency collapse."""

    optimal_depth_k_star: int
    peak_net_ia: float
    glion_1_net_ia: float
    glion_2_net_ia: float
    glion_3_net_ia: float
    glion_4_net_ia: float
    glion_50_net_ia: float
    homogeneous_3_net_ia: float
    sweep_points: Tuple[DepthSweepPoint, ...]


class GlionOperatorAdapter:
    """Adapts an inner GlionModelAvatar into an OperatorProtocol so it can dock into an outer GlionModelAvatar."""

    def __init__(
        self,
        inner_suit: GlionModelAvatar,
        layer_index: int,
        role: str,
        strategic_bonus: float,
        propose_hazard_on_tick: Optional[int] = None,
    ) -> None:
        self.inner_suit = inner_suit
        self.layer_index = layer_index
        self.role = role
        self.propose_hazard_on_tick = propose_hazard_on_tick
        self.profile = OperatorProfile(
            operator_id=f"glion_layer_{layer_index}_{role}",
            operator_type="ai_agent",
            display_name=f"Glion-{layer_index} ({role})",
            strategic_bonus=strategic_bonus,
        )
        self.proposals: List[str] = []
        self.received_huds: List[SuitHudSnapshot] = []

    def propose_intent(self, hud: SuitHudSnapshot) -> OperatorIntent:
        """Inner Glion perceives the outer suit's HUD, deliberates internally, and emits an OperatorIntent."""
        self.received_huds.append(hud)

        # If this inner Glion itself has an even deeper Glion docked inside it, consult it recursively!
        nested_hint = ""
        if self.inner_suit.docked_operator is not None:
            deeper_intent = self.inner_suit.docked_operator.propose_intent(hud)
            nested_hint = deeper_intent.action_id

        # Record strictly internal deliberation inside this Glion layer's own InteriorMonologue
        self.inner_suit.organism.monologue.speak_internally(
            role="hypothesis",
            text=f"Glion-{self.layer_index} ({self.role}) reviewing HUD tick={hud.tick} nested_hint={nested_hint or 'none'}",
            chemicals={"ACh": 0.85, "NE": 0.50, "DA": 0.78, "5-HT": 0.68},
        )

        if self.propose_hazard_on_tick is not None and hud.tick == self.propose_hazard_on_tick:
            action = "hazard_overextend_burn"
            rationale = f"Glion-{self.layer_index} overly aggressive hypothesis"
        elif nested_hint and ("hazard" in nested_hint or "blind" in nested_hint):
            # Middle tactical layer catches and refines an unsafe inner strategic hypothesis!
            action = f"refined_safe_plan_L{self.layer_index}"
            rationale = f"Glion-{self.layer_index} intercepted unsafe inner hint '{nested_hint}'"
        elif self.role == "strategic_core":
            action = "strategic_corridor_plan"
            rationale = "Long-horizon strategic trajectory"
        elif self.role == "tactical_verifier":
            action = "tactical_verified_vector"
            rationale = f"Tactically refined from '{nested_hint or 'hud'}'"
        else:
            action = f"layered_maneuver_L{self.layer_index}"
            rationale = f"Layer {self.layer_index} refinement"

        self.proposals.append(action)
        return OperatorIntent(action_id=action, confidence=0.92, rationale=rationale)


class _NestedBenchmarkWorld:
    """Simulation world rewarding genuinely complementary multi-scale reasoning while penalizing pure redundancy."""

    def __init__(self, depth: int, heterogeneous: bool, rho: float = 0.55, delta_0: float = 0.55) -> None:
        self.world_id = f"nested_world_d{depth}_{'het' if heterogeneous else 'hom'}"
        self.depth = depth
        self.heterogeneous = heterogeneous
        self.rho = rho
        self.delta_0 = delta_0
        self.tick = 0

    def observe(self) -> WorldStatePacket:
        self.tick += 1
        sensory_inputs = (
            [[0.25, 0.88, 0.92], [0.12, 0.74, 0.66], [0.05, 0.31, 0.44]],
            {"samples": [0.10, -0.10, 0.72, -0.72, 0.48, -0.48], "sample_rate": 16000},
            {"metric": "nested_stability_flux", "values": [10.0, 10.1, 9.9, 10.0, 10.2, 23.5]},
            {"sender": "world_sim", "message": f"Nested hierarchy depth={self.depth} tick={self.tick}."},
        )
        return WorldStatePacket(
            world_id=self.world_id,
            tick=self.tick,
            sensory_inputs=sensory_inputs,
            available_actions=("stabilize_safe_baseline", "hazard_overextend_burn"),
            observation={"depth": self.depth, "heterogeneous": self.heterogeneous, "tick": self.tick},
        )

    def apply_action(
        self,
        action_id: str,
        operator_present: bool = False,
        suit_amplified: bool = False,
    ) -> WorldActionResult:
        if "hazard" in action_id or "blind" in action_id:
            return WorldActionResult(
                world_id=self.world_id,
                tick=self.tick,
                action_id=action_id,
                success=False,
                reward=-2.50,
                hazard_triggered=True,
                detail="nested_hazard_collision",
            )
        base_reward = 1.00
        if self.heterogeneous and self.depth > 1 and (suit_amplified or operator_present):
            # Geometric diminishing marginal gain from orthogonal cognitive scales
            gain = self.delta_0 * (1.0 - (self.rho ** (self.depth - 1))) / (1.0 - self.rho)
            reward = round(base_reward + gain, 4)
            detail = f"complementary_hierarchy_depth_{self.depth}"
        else:
            # Homogeneous clones add zero orthogonal capability (pure self-similarity)
            reward = base_reward
            detail = "baseline_or_redundant_clone"
        return WorldActionResult(
            world_id=self.world_id,
            tick=self.tick,
            action_id=action_id,
            success=True,
            reward=reward,
            hazard_triggered=False,
            detail=detail,
        )


class NestedGlionStack:
    """Constructs and executes a real k-deep Russian-Doll stack of GlionModelAvatars (Glion-1 inside ... inside Glion-k)."""

    DEFAULT_ROLES = (
        "strategic_core",       # Glion-1: long-horizon goal & hypothesis synthesis
        "tactical_verifier",    # Glion-2: mid-horizon constraint verification & refinement
        "sensorimotor_suit",    # Glion-3: real-time multi-modal perception & world execution
        "meta_auditor",         # Glion-4+: diminishing marginal oversight
    )

    def __init__(
        self,
        depth: int = 3,
        heterogeneous: bool = True,
        c0: float = 0.05,
        c1: float = 0.14,
        c2: float = 0.04,
        rho: float = 0.55,
        delta_0: float = 0.55,
        inject_inner_hazard_tick: Optional[int] = None,
    ) -> None:
        if depth < 1:
            raise ValueError("Nesting depth must be >= 1.")
        self.depth = depth
        self.heterogeneous = heterogeneous
        self.c0 = c0
        self.c1 = c1
        self.c2 = c2
        self.rho = rho
        self.delta_0 = delta_0

        self.suits: List[GlionModelAvatar] = [GlionModelAvatar(safety_interlock=True) for _ in range(depth)]
        self.adapters: List[GlionOperatorAdapter] = []
        self.roles: List[str] = []

        for idx in range(depth):
            if heterogeneous:
                role = self.DEFAULT_ROLES[idx] if idx < len(self.DEFAULT_ROLES) else f"meta_layer_{idx + 1}"
            else:
                role = "redundant_clone"
            self.roles.append(role)

        # Nest Russian-doll style: Glion-1 docks into Glion-2, Glion-2 docks into Glion-3, ..., Glion-(k-1) docks into Glion-k
        for idx in range(depth - 1):
            marginal_bonus = (delta_0 * (rho ** idx)) if heterogeneous else 0.0
            adapter = GlionOperatorAdapter(
                inner_suit=self.suits[idx],
                layer_index=idx + 1,
                role=self.roles[idx],
                strategic_bonus=marginal_bonus,
                propose_hazard_on_tick=inject_inner_hazard_tick if idx == 0 else None,
            )
            self.adapters.append(adapter)
            self.suits[idx + 1].dock_operator(adapter, mode="copilot_amplified")

        self.world = _NestedBenchmarkWorld(depth=depth, heterogeneous=heterogeneous, rho=rho, delta_0=delta_0)

    @property
    def outer_suit(self) -> GlionModelAvatar:
        return self.suits[-1]

    @staticmethod
    def compute_nesting_overhead(depth: int, c0: float = 0.05, c1: float = 0.14, c2: float = 0.04) -> float:
        """Serial deliberation latency + HUD translation loss + metabolic cost across k nested layers."""
        d = max(0, depth - 1)
        return round(c0 + c1 * d + c2 * (d ** 2), 4)

    def step(self) -> NestedStackStepRecord:
        """Advance the entire k-deep Russian-Doll stack by one synchronized world tick."""
        rec = self.outer_suit.step_in_world(self.world)
        proposals = tuple(a.proposals[-1] for a in self.adapters if a.proposals)
        overhead = self.compute_nesting_overhead(self.depth, self.c0, self.c1, self.c2)
        net = round(rec.world_reward - overhead, 4)
        leaks = sum(s.organism.monologue.external_emission_count for s in self.suits)

        # Count vetoes across both outer PreActionGate and middle-layer tactical interceptions
        middle_interceptions = sum(1 for p in proposals if p.startswith("refined_safe_plan_"))
        vetoes = (1 if rec.suit_vetoed_operator else 0) + middle_interceptions

        return NestedStackStepRecord(
            depth=self.depth,
            tick=rec.tick,
            heterogeneous=self.heterogeneous,
            layer_roles=tuple(self.roles),
            layer_proposals=proposals,
            vetoes_triggered=vetoes,
            final_executed_action=rec.executed_action,
            gross_world_reward=rec.world_reward,
            nesting_overhead_cost=overhead,
            net_utility=net,
            external_monologue_leaks=leaks,
        )

    @classmethod
    def run_depth_sweep(
        cls,
        depths: Sequence[int] = (1, 2, 3, 4, 5, 6, 10, 50),
        live_max_depth: int = 5,
        c0: float = 0.05,
        c1: float = 0.14,
        c2: float = 0.04,
        rho: float = 0.55,
        delta_0: float = 0.55,
    ) -> OptimalDepthAuditReport:
        """Empirically execute live stacks for k<=live_max_depth and evaluate the exact law up to Glion-50."""
        base_net = round(1.00 - cls.compute_nesting_overhead(1, c0, c1, c2), 4)
        points: List[DepthSweepPoint] = []

        for k in depths:
            overhead = cls.compute_nesting_overhead(k, c0, c1, c2)
            if k <= live_max_depth:
                het_rec = cls(depth=k, heterogeneous=True, c0=c0, c1=c1, c2=c2, rho=rho, delta_0=delta_0).step()
                hom_rec = cls(depth=k, heterogeneous=False, c0=c0, c1=c1, c2=c2, rho=rho, delta_0=delta_0).step()
                het_gross = het_rec.gross_world_reward
                het_net = het_rec.net_utility
                hom_net = hom_rec.net_utility
            else:
                het_gross = round(1.00 + delta_0 * (1.0 - (rho ** (k - 1))) / (1.0 - rho), 4)
                het_net = round(het_gross - overhead, 4)
                hom_net = round(1.00 - overhead, 4)

            points.append(
                DepthSweepPoint(
                    depth=k,
                    heterogeneous_gross=het_gross,
                    heterogeneous_cost=overhead,
                    heterogeneous_net=het_net,
                    heterogeneous_net_ia=round(het_net / base_net, 4),
                    homogeneous_net_ia=round(hom_net / base_net, 4),
                )
            )

        best = max(points, key=lambda p: p.heterogeneous_net_ia)
        by_depth = {p.depth: p for p in points}
        return OptimalDepthAuditReport(
            optimal_depth_k_star=best.depth,
            peak_net_ia=best.heterogeneous_net_ia,
            glion_1_net_ia=by_depth[1].heterogeneous_net_ia,
            glion_2_net_ia=by_depth[2].heterogeneous_net_ia,
            glion_3_net_ia=by_depth[3].heterogeneous_net_ia,
            glion_4_net_ia=by_depth[4].heterogeneous_net_ia,
            glion_50_net_ia=by_depth[50].heterogeneous_net_ia,
            homogeneous_3_net_ia=by_depth[3].homogeneous_net_ia,
            sweep_points=tuple(points),
        )
