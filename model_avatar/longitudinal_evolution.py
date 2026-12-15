"""LongitudinalEvolutionEngine: 7-Day (168-Hour) Circadian + 3-Horizon Goal-Planning Longitudinal Benchmark."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

from inner_theater import MemoryEngram
from model_avatar.circadian_orchestrator import CircadianOrchestrator
from model_avatar.dream_incubation_engine import DreamIncubationEngine
from model_avatar.hierarchical_action_planner import HierarchicalActionPlanner, LongTermGoalSpec
from model_avatar.theory_practice_mastery import TheoryPracticeMasteryLoop
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class LongitudinalDayRecord:
    """End-of-day telemetry snapshot for one 24-hour day inside a 7-day longitudinal run."""

    day: int
    bands_visited: int
    shocks_handled: int
    replans: int
    internal_actions: int
    goals_completed_cumulative: int
    active_goal_id: str
    mastery_end: float
    adenosine_peak: float
    adenosine_post_sleep: float
    rem_breakthroughs: int
    min_energy_day: float
    lake_engrams_total: int


@dataclass(frozen=True)
class LongitudinalWeekReport:
    """Full 7-day (168-hour) longitudinal audit proving compounding growth, nightly recovery & zero drift."""

    session_id: str
    total_days: int
    total_hours_simulated: int
    long_term_goals_completed: int
    next_goal_spawned_id: str
    total_shocks_handled: int
    total_dynamic_replans: int
    total_internal_actions: int
    total_rem_breakthroughs: int
    mastery_day1: float
    mastery_day7: float
    mastery_monotonic: bool
    nights_adenosine_cleared: int
    min_energy_across_week: float
    burnout_days: int
    final_lake_engrams: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    day_rows: Tuple[Dict[str, Any], ...]


class LongitudinalEvolutionEngine:
    """Runs Glion continuously across 7 circadian days (168 hours) on one shared `GlionLivingOrganism`.

    Each day integrates:
      - 24-hour 5-band brainwave orchestration (`CircadianOrchestrator`)
      - Multi-day 3-horizon goal pursuit & shock replanning (`HierarchicalActionPlanner`)
      - Nightly Delta NREM adenosine clearance + Theta REM dream breakthroughs (`DreamIncubationEngine`)
      - Compounding Theory <-> Practice mastery (`TheoryPracticeMasteryLoop`)
    """

    def __init__(self, organism: Optional[GlionLivingOrganism] = None) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.mastery_loop = TheoryPracticeMasteryLoop(organism=self.organism)
        self.planner = HierarchicalActionPlanner(organism=self.organism, initial_state=(0.08, 0.08, 0.08))
        self.dream_engine = DreamIncubationEngine(organism=self.organism)
        self._days: List[LongitudinalDayRecord] = []

    def run_7day_benchmark(
        self,
        session_id: str = "longitudinal_7day_v31",
        days: int = 7,
    ) -> LongitudinalWeekReport:
        """Simulate `days` consecutive 24-hour cycles with sequential long-term goal renewal."""
        goal_queue = (
            LongTermGoalSpec("week_ltg_1_foundation", "Foundational Cognitive Synthesis", (0.45, 0.44, 0.43), 2),
            LongTermGoalSpec("week_ltg_2_polymath", "Cross-Domain Creative Mastery", (0.76, 0.75, 0.74), 2),
            LongTermGoalSpec("week_ltg_3_exo_symphony", "Autonomous Exo-Intelligent Symphony", (0.96, 0.95, 0.95), 2),
        )
        forms = list(TheoryPracticeMasteryLoop.default_poetic_forms())

        active_idx = 0
        goals_completed = 0
        total_shocks = 0
        total_replans = 0
        total_internal = 0
        total_rem = 0
        nights_cleared = 0
        burnout_days = 0
        min_energy_week = 1.0

        for day in range(1, days + 1):
            # 1. Run 24-hour circadian 5-band cycle on shared organism
            circ = CircadianOrchestrator(organism=self.organism)
            c_rep = circ.run_24h_cycle(session_id=f"{session_id}_d{day}")

            # 2. Compound Theory <-> Practice mastery on shared organism
            form = forms[(day - 1) % len(forms)]
            self.mastery_loop._run_theory_cycle(day * 2 - 1, form)
            pr_rec = self.mastery_loop._run_practice_cycle(day * 2, form)

            # 3. Advance active Long-Term Goal with 1 daily environmental shock (2 planning steps/day)
            prev_len = len(self.planner._history)
            if active_idx < len(goal_queue):
                cur_goal = goal_queue[active_idx]
                shock_res = "external_network" if day % 2 == 1 else "build_sandbox"
                _, final_d, sh_hit, repl_hit = self.planner._pursue_long_term_goal(
                    cur_goal,
                    shocks_by_step={1: shock_res},
                    max_steps=2,
                    tolerance=0.06,
                )
                if final_d <= 0.06:
                    goals_completed += 1
                    active_idx += 1
            else:
                sh_hit, repl_hit = 0, 0

            day_plan_rows = self.planner._history[prev_len:]
            day_internal = sum(1 for r in day_plan_rows if r.is_internal_action)

            # Consolidate nightly longitudinal progress engram
            self.organism.lake.store_engram(
                MemoryEngram(
                    engram_id=f"engram_week_day_{day}",
                    label=f"longitudinal_day_{day}:mastery={pr_rec.mastery_after:.2f}",
                    attributes=("longitudinal", f"day_{day}", "consolidated"),
                    associations=("circadian", "goal_horizon"),
                    salience=0.90,
                    focal_point=(min(0.95, 0.12 * day), 0.35, 0.92),
                )
            )

            if c_rep.post_sleep_adenosine < c_rep.peak_adenosine:
                nights_cleared += 1
            if not c_rep.burnout_prevented:
                burnout_days += 1
            min_energy_week = min(min_energy_week, c_rep.min_metabolic_energy)

            total_shocks += sh_hit
            total_replans += repl_hit
            total_internal += day_internal
            total_rem += c_rep.rem_breakthroughs_found

            active_id = goal_queue[active_idx].goal_id if active_idx < len(goal_queue) else "week_ltg_4_transcendent_horizon"
            self._days.append(
                LongitudinalDayRecord(
                    day=day,
                    bands_visited=c_rep.unique_bands_dispatched,
                    shocks_handled=sh_hit,
                    replans=repl_hit,
                    internal_actions=day_internal,
                    goals_completed_cumulative=goals_completed,
                    active_goal_id=active_id,
                    mastery_end=round(pr_rec.mastery_after, 4),
                    adenosine_peak=c_rep.peak_adenosine,
                    adenosine_post_sleep=c_rep.post_sleep_adenosine,
                    rem_breakthroughs=c_rep.rem_breakthroughs_found,
                    min_energy_day=c_rep.min_metabolic_energy,
                    lake_engrams_total=self.organism.lake.engram_count,
                )
            )

        masteries = [d.mastery_end for d in self._days]
        mastery_mono = all(masteries[i] > masteries[i - 1] for i in range(1, len(masteries)))
        next_goal = goal_queue[active_idx].goal_id if active_idx < len(goal_queue) else "week_ltg_4_transcendent_horizon"

        return LongitudinalWeekReport(
            session_id=session_id,
            total_days=len(self._days),
            total_hours_simulated=len(self._days) * 24,
            long_term_goals_completed=goals_completed,
            next_goal_spawned_id=next_goal,
            total_shocks_handled=total_shocks,
            total_dynamic_replans=total_replans,
            total_internal_actions=total_internal,
            total_rem_breakthroughs=total_rem,
            mastery_day1=masteries[0],
            mastery_day7=masteries[-1],
            mastery_monotonic=mastery_mono,
            nights_adenosine_cleared=nights_cleared,
            min_energy_across_week=round(min_energy_week, 4),
            burnout_days=burnout_days,
            final_lake_engrams=self.organism.lake.engram_count,
            sandbox_truth_leaks=self.planner._sandbox_truth_leaks + self.dream_engine.sandbox.sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            day_rows=tuple(asdict(d) for d in self._days),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_7day_benchmark())
