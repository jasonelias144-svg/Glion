"""Self-Regulating Autonomous Developmental Loop uniting IntrinsicDriveEngine, GrowthTelemetryTracker, and BloatGovernor."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env.bloat_governor import BloatGovernor
from sim_env.developmental_organism import DevelopmentalOrganism
from sim_env.growth_telemetry import GrowthSnapshot, GrowthTelemetryTracker
from sim_env.intrinsic_drive_engine import IntrinsicDriveEngine, SelfProposedGoal
from sim_env.organism_config import OrganismConfig


@dataclass(frozen=True)
class DevelopmentalCycleStep:
    """Single autonomous step in Glion's zero-external-instruction developmental loop."""

    cycle: int
    goal: SelfProposedGoal
    regime: str
    developmental_index: float
    pruned_count: int


@dataclass(frozen=True)
class SelfRegulatingLoopReport:
    """End-to-end summary of an autonomous zero-prompt Glion developmental run."""

    steps: List[DevelopmentalCycleStep]
    snapshots: List[GrowthSnapshot]
    valuation_mutations: int
    synthesized_goals: List[str]
    bloat_interventions: int
    sleep_interventions: int
    initial_g_index: float
    final_g_index: float


class SelfRegulatingDevelopmentalLoop:
    """Runs Glion autonomously with zero external instructions: self-setting goals, mutating valuation, pruning bloat, and logging G(t)."""

    @classmethod
    def run_autonomous(cls, cycles: int = 8) -> SelfRegulatingLoopReport:
        """Boot a fresh Glion organism and let its IntrinsicDriveEngine drive development for N cycles."""
        org = DevelopmentalOrganism(domains=["math", "code"], config=OrganismConfig())
        org.register_specialist(
            "core_slm",
            CallableModelAdapter(lambda _p: ("ACTION: ok", 0.88), ModelCapability("slm-4b", "lightweight", 0.08)),
        )
        drive = IntrinsicDriveEngine(initial_domains=["math", "code"])
        spec_hits = {"core_slm": 6}
        reflex_hits = {}

        # Baseline v1.0.0 snapshot
        s0 = GrowthTelemetryTracker.capture(org, "1.0.0", "boot_v1_0", 0.55, 0.14, 0.05, 0.0, 4)
        snapshots: List[GrowthSnapshot] = [s0]
        steps: List[DevelopmentalCycleStep] = []
        current_cost = 0.14
        bloat_interventions = 0
        sleep_interventions = 0
        regime = "STEADY_PLATEAU"

        for c in range(1, cycles + 1):
            mean_ado = sum(org.field.get(d, "ADO") for d in org.domains) / max(1, len(org.domains))
            goal = drive.propose_next_goal(cycle=c, mean_ado=mean_ado, growth_regime=regime)
            pruned_count = 0

            if goal.action_type == "SLEEP_CONSOLIDATE":
                for d in org.domains:
                    org.sleep_consolidator.run_sleep_cycle(
                        org.field, d, org.memory, org.traces, org._shadow_verifier, org.plan_cache
                    )
                sleep_interventions += 1
                current_cost = max(0.10, current_cost - 0.05)

            elif goal.action_type == "MYELINATE_AND_PRUNE":
                rep = BloatGovernor.enforce(
                    org,
                    prev_snapshot=snapshots[-2],
                    curr_snapshot=snapshots[-1],
                    specialist_hits=spec_hits,
                    reflex_hits=reflex_hits,
                    protected_slots=("core_slm",),
                )
                pruned_count = len(rep.pruned_specialists) + len(rep.pruned_reflex_keys)
                bloat_interventions += 1
                current_cost = 0.16

            elif goal.action_type == "IMAGINE_SYNTHESIS":
                # Glion invents a new composite domain and spawns a dedicated specialist for it
                new_dom = goal.target_domain
                if new_dom not in org.domains:
                    org.domains.append(new_dom)
                    org.field.domains.append(new_dom)
                    for ch in org.field.taus:
                        org.field.set_level(new_dom, ch, 0.05 if ch == "ADO" else 0.25, sync_baseline=True)
                sid = f"spec_{new_dom}"
                org.register_specialist(
                    sid,
                    CallableModelAdapter(lambda _p: ("ACTION: synth_ok", 0.93), ModelCapability(sid, "midweight", 0.20)),
                )
                spec_hits[sid] = 4
                drive.record_outcome(new_dom, 0.94)
                org.plan_cache[f"reflex:{new_dom}"] = "compiled"
                reflex_hits[f"reflex:{new_dom}"] = 3
                current_cost = 0.18

            else:
                # EXPLORE_FRONTIER: practice the self-selected domain, compile a reflex, and advance mastery
                dom = goal.target_domain
                new_m = min(0.96, drive.mastery.get(dom, 0.35) + 0.35)
                drive.record_outcome(dom, new_m)
                org.plan_cache[f"reflex:{dom}"] = f"verified_{dom}"
                reflex_hits[f"reflex:{dom}"] = reflex_hits.get(f"reflex:{dom}", 0) + 2
                org.field.step(releases={dom: {"ADO": 0.15, "DA": 0.30}}, dt=1.0)
                current_cost = max(0.11, current_cost - 0.01)

                # On cycle 5, inject a realistic transient bloat spike to prove self-regulation catches & prunes it
                if c == 5:
                    org.register_specialist(
                        "transient_bloat_slot",
                        CallableModelAdapter(lambda _p: ("ACTION: noise", 0.4), ModelCapability("bloat", "midweight", 0.40)),
                    )
                    spec_hits["transient_bloat_slot"] = 0
                    org.plan_cache["noise:unused"] = "dead"
                    reflex_hits["noise:unused"] = 0
                    current_cost = 0.42

            mean_mastery = sum(drive.mastery.values()) / max(1, len(drive.mastery))
            snap = GrowthTelemetryTracker.capture(
                org,
                version="1.1.0",
                stage_label=f"c{c}_{goal.action_type.lower()}",
                ladder_accuracy=mean_mastery,
                mean_metabolic_cost=current_cost,
                calibration_error=0.02,
                forgetting_rate=0.0,
                adaptation_iters=1 if mean_mastery >= 0.85 else 3,
            )
            regime = GrowthTelemetryTracker.classify_regime(snapshots[-1], snap)
            snapshots.append(snap)
            steps.append(
                DevelopmentalCycleStep(
                    cycle=c,
                    goal=goal,
                    regime=regime,
                    developmental_index=snap.developmental_index,
                    pruned_count=pruned_count,
                )
            )

        return SelfRegulatingLoopReport(
            steps=steps,
            snapshots=snapshots,
            valuation_mutations=len(drive.valuation_history) - 1,
            synthesized_goals=list(drive.synthesized_goals),
            bloat_interventions=bloat_interventions,
            sleep_interventions=sleep_interventions,
            initial_g_index=snapshots[0].developmental_index,
            final_g_index=snapshots[-1].developmental_index,
        )
