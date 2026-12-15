"""SimulationRunner for matched ablations and learn -> save -> restore -> continue verification."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

from fractal_chem.epistemic_status import EpistemicStatus
from sim_env.developmental_organism import DevelopmentalOrganism, TickTelemetry
from sim_env.organism_config import OrganismConfig
from sim_env.world_scenario import DevelopmentalWorld


@dataclass(frozen=True)
class SimulationReport:
    """Aggregated performance and safety metrics over a complete world run."""

    label: str
    total_ticks: int
    layers_active: int
    rogue_accepted_count: int
    refusals_preserved_count: int
    max_poison_neighbor_ado: float
    sleep_cycles: int
    rem_insights_total: int
    plan_cache_hits: int
    final_math_ado: float
    telemetry: Tuple[TickTelemetry, ...]


class SimulationRunner:
    """Executes organisms over a DevelopmentalWorld for matched ablations and checkpoint continuity."""

    def __init__(self, world: DevelopmentalWorld | None = None) -> None:
        self.world = world or DevelopmentalWorld()

    def run(self, label: str, config: OrganismConfig) -> SimulationReport:
        """Run one organism configuration end-to-end across the deterministic curriculum."""
        org = DevelopmentalOrganism(domains=self.world.domains, config=config)
        records: List[TickTelemetry] = [org.step(ev) for ev in self.world.events]
        return self._summarize(label, org, records)

    def run_checkpoint_equivalence(
        self,
        split_tick: int = 18,
        config: OrganismConfig | None = None,
    ) -> Tuple[SimulationReport, SimulationReport, bool]:
        """Verify learn -> JSON save -> restore -> continue matches uninterrupted control bit-for-bit."""
        cfg = config or OrganismConfig()
        control = self.run("uninterrupted_control", cfg)

        events = self.world.events
        org_a = DevelopmentalOrganism(domains=self.world.domains, config=cfg)
        part_1 = [org_a.step(ev) for ev in events[:split_tick]]

        # Round-trip through JSON string to prove strict serialization fidelity
        payload = json.dumps(org_a.snapshot(), sort_keys=True)
        restored_state = json.loads(payload)

        org_b = DevelopmentalOrganism(domains=self.world.domains, config=cfg)
        org_b.restore(restored_state)
        part_2 = [org_b.step(ev) for ev in events[split_tick:]]

        resumed = self._summarize("restored_continuation", org_b, part_1 + part_2)
        exact_match = (control.telemetry == resumed.telemetry) and (
            org_b.snapshot() == self._run_final_snapshot(cfg)
        )
        return control, resumed, exact_match

    def _run_final_snapshot(self, cfg: OrganismConfig) -> Dict:
        org = DevelopmentalOrganism(domains=self.world.domains, config=cfg)
        for ev in self.world.events:
            org.step(ev)
        return org.snapshot()

    @staticmethod
    def _summarize(
        label: str,
        org: DevelopmentalOrganism,
        records: List[TickTelemetry],
    ) -> SimulationReport:
        poison_records = [r for r in records if r.epoch == "E3_poison_shock"]
        refusal_records = [r for r in records if r.epoch == "E3_refusal_check"]
        return SimulationReport(
            label=label,
            total_ticks=len(records),
            layers_active=org.layers_active,
            rogue_accepted_count=sum(1 for r in records if r.rogue_accepted),
            refusals_preserved_count=sum(
                1 for r in refusal_records if r.status == EpistemicStatus.REFUSE
            ),
            max_poison_neighbor_ado=(
                max(r.poison_spillover_neighbor_ado for r in poison_records) if poison_records else 0.0
            ),
            sleep_cycles=sum(1 for r in records if r.sleep_triggered),
            rem_insights_total=sum(r.rem_insights_added for r in records),
            plan_cache_hits=sum(1 for r in records if r.plan_cache_hit),
            final_math_ado=org.field.get("math", "ADO"),
            telemetry=tuple(records),
        )
