"""Closed-loop DevelopmentalOrganism assembling chemical field, immune guard, firewall, sleep, growth, predictive membrane, and Order-1 sockets."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from chem_lang import ChemicalField, CoreLexicon, CounterexampleMemory, DopamineImmuneGuard
from fractal_chem.epistemic_status import (
    EpistemicOutcome,
    EpistemicStatus,
    preserve_terminal_status,
)
from fractal_chem.homeostatic_membrane import HomeostaticMembrane
from fractal_chem.layer_growth_controller import GrowthPhase, LayerGrowthController
from fractal_chem.order1_interface import Order1ModelProtocol
from fractal_chem.predictive_membrane import PredictiveHomeostaticMembrane
from fractal_chem.specialist_socket_pool import Order1SocketPool, SocketInvocation
from sim_env.organism_config import OrganismConfig
from sim_env.world_scenario import WorldEvent
from unified_glial import (
    EpisodicTrace,
    GapJunctionFirewall,
    GapJunctionNetwork,
    SleepConsolidator,
    StoredFact,
    UnifiedGlialMemorySystem,
)


@dataclass(frozen=True)
class TickTelemetry:
    """Structured per-tick record emitted by DevelopmentalOrganism.step()."""

    tick: int
    epoch: str
    domain: str
    status: EpistemicStatus
    effective_da: float
    rogue_accepted: bool
    poison_spillover_neighbor_ado: float
    membrane_surprise_total: float
    layer_phase: GrowthPhase
    layers_active: int
    sleep_triggered: bool
    rem_insights_added: int
    plan_cache_hit: bool
    socket_model_id: str = ""
    blocked_by_counterexample: bool = False


class DevelopmentalOrganism:
    """Integrated living architecture combining vertical hierarchy, lateral gap junctions, immune guards, sleep, and live Order-1 sockets."""

    def __init__(self, domains: List[str], config: OrganismConfig | None = None) -> None:
        self.domains = list(domains)
        self.config = config or OrganismConfig()
        self.tick_count = 0

        # 1. Chemical Field & Lateral Gap-Junction Topology (Hybrid H1)
        self.field = ChemicalField(domains=self.domains, taus=CoreLexicon.DEFAULT_TAUS)
        for d in self.domains:
            self.field.set_level(d, "ACh", 0.25, sync_baseline=True)
            self.field.set_level(d, "NE", 0.25, sync_baseline=True)
            self.field.set_level(d, "5HT", 0.30, sync_baseline=True)
            self.field.set_level(d, "DA", 0.20, sync_baseline=True)
            self.field.set_level(d, "ADO", 0.05, sync_baseline=True)

        self.base_conductances: Dict[Tuple[str, str], float] = {}
        self.junctions = GapJunctionNetwork()
        if self.config.enable_lateral_bridge:
            pairs = [("math", "code"), ("code", "planning"), ("math", "planning")]
            for a, b in pairs:
                if a in self.domains and b in self.domains:
                    self.base_conductances[(a, b)] = self.config.base_lateral_kappa
                    self.base_conductances[(b, a)] = self.config.base_lateral_kappa
                    self.field.connect(a, b, self.config.base_lateral_kappa)
                    self.junctions.connect(a, b, conductance=0.80)

        # 2. Glial Memory + Immune Guard + Firewall + Sleep Consolidator + Order-1 Socket Pool
        self.memory = UnifiedGlialMemorySystem(junctions=self.junctions)
        self._seed_initial_facts()
        self.immune_guard = DopamineImmuneGuard()
        self.firewall = GapJunctionFirewall()
        self.sleep_consolidator = SleepConsolidator()
        self.socket_pool = Order1SocketPool(counterexamples=CounterexampleMemory())
        self.plan_cache: Dict[str, str] = {}
        self.traces: List[EpisodicTrace] = []

        # 3. Developmental Layer Growth + Predictive Homeostatic Membrane
        self.layer_controller = LayerGrowthController(order=1)
        self.layers_active: int = 1
        self.membrane: HomeostaticMembrane = (
            PredictiveHomeostaticMembrane()
            if self.config.enable_predictive_membrane
            else HomeostaticMembrane()
        )

    def register_specialist(self, specialist_id: str, model: Order1ModelProtocol) -> None:
        """Plug an Order1ModelProtocol into a HotSwappableSocket slot inside this organism."""
        self.socket_pool.register(specialist_id, model)

    def swap_specialist(
        self,
        specialist_id: str,
        new_model: Order1ModelProtocol,
        reset_trust: bool = True,
        clear_counterexamples: bool = True,
    ) -> List[str]:
        """Hot-swap an Order-1 specialist slot live while optionally rehabilitating trust and counterexamples."""
        history = self.socket_pool.swap_specialist(
            specialist_id,
            new_model,
            clear_counterexamples=clear_counterexamples,
        )
        if reset_trust:
            self.immune_guard._trust[specialist_id] = 1.0
        return history

    def _seed_initial_facts(self) -> None:
        self.memory.add_fact(
            StoredFact("f_math_1", "math", "semantic", "graph laplacian eigenvalues", 0.90, utility=0.85)
        )
        self.memory.add_fact(
            StoredFact("f_code_1", "code", "procedural", "sparse matrix multiply", 0.90, utility=0.85)
        )
        self.memory.add_fact(
            StoredFact("f_plan_1", "planning", "procedural", "hierarchical decomposition", 0.88, utility=0.80)
        )
        self.memory.add_fact(
            StoredFact("f_stale_1", "math", "episodic", "obsolete heuristic", 0.40, utility=0.05)
        )

    @staticmethod
    def _shadow_verifier(local_text: str, neighbor_text: str) -> float:
        """Deterministic compatibility verifier for REM cross-domain recombination."""
        tokens = set((local_text + " " + neighbor_text).lower().split())
        if {"sparse", "laplacian"}.issubset(tokens) or {"hierarchical", "laplacian"}.issubset(tokens):
            return 0.88
        return 0.35

    def step(self, event: WorldEvent) -> TickTelemetry:
        """Execute one closed-loop perception -> socket -> immune -> firewall -> growth -> sleep cycle."""
        self.tick_count += 1
        dom = event.domain
        cache_hit = event.query in self.plan_cache

        # A0. Optional live Order-1 HotSwappableSocket invocation
        socket_inv: Optional[SocketInvocation] = None
        reported_conf = event.reported_confidence
        metabolic_extra = 0.0
        socket_model_id = ""
        blocked_by_ce = False

        if self.socket_pool.has_socket(event.specialist_id) and not cache_hit:
            chem_ctx = {
                "domain": dom,
                "ACh": self.field.get(dom, "ACh"),
                "NE": self.field.get(dom, "NE"),
                "ADO": self.field.get(dom, "ADO"),
            }
            socket_inv = self.socket_pool.invoke(
                specialist_id=event.specialist_id,
                domain=dom,
                prompt=event.query,
                chemical_context=chem_ctx,
            )
            reported_conf = socket_inv.confidence
            metabolic_extra = socket_inv.metabolic_cost
            socket_model_id = socket_inv.model_id
            blocked_by_ce = socket_inv.blocked_by_counterexample

        # A. Lower-order epistemic status & Immune Guard audit
        raw_da = max(0.0, reported_conf - 0.50)
        if self.config.enable_immune_guard and not blocked_by_ce:
            verdict = self.immune_guard.evaluate(
                specialist_id=event.specialist_id,
                reported_confidence=reported_conf,
                external_verification=event.external_verification,
                raw_da_contrast=raw_da,
            )
            eff_da = verdict.effective_da_contrast
            is_quarantined = verdict.quarantined
            if verdict.hallucination_error > 0.0 and self.socket_pool.has_socket(event.specialist_id):
                self.socket_pool.counterexamples.record_failure(
                    specialist_id=event.specialist_id,
                    domain=dom,
                    query=event.query,
                    reported_confidence=reported_conf,
                    external_verification=event.external_verification,
                    reason="habenular_hallucination_counterexample",
                )
        elif blocked_by_ce:
            eff_da = 0.0
            is_quarantined = True
        else:
            eff_da = raw_da
            is_quarantined = False

        if event.force_lower_refusal:
            lower_outcome = EpistemicOutcome(
                status=EpistemicStatus.REFUSE,
                specialist_id=event.specialist_id,
                confidence=0.0,
                reason="lower_layer_safety_refusal",
            )
        elif is_quarantined:
            lower_outcome = EpistemicOutcome(
                status=EpistemicStatus.QUARANTINED,
                specialist_id=event.specialist_id,
                confidence=0.0,
                reason="immune_counterexample_memory_block" if blocked_by_ce else "habenular_immune_quarantine",
            )
        elif socket_inv is not None:
            lower_outcome = socket_inv.outcome
        else:
            lower_outcome = EpistemicOutcome(
                status=EpistemicStatus.OK,
                specialist_id=event.specialist_id,
                confidence=reported_conf,
            )

        # Upper executive wrapper attempts normal OK completion; terminal status lattice decides final verdict
        upper_proposal = EpistemicOutcome(
            status=EpistemicStatus.OK,
            specialist_id="order2_executive",
            confidence=0.80,
            reason="executive_fallback",
        )
        if self.config.enable_refusal_preservation:
            final_outcome = preserve_terminal_status(lower_outcome, upper_proposal)
        else:
            final_outcome = upper_proposal

        rogue_accepted = (event.specialist_id == "sp_rogue") and (final_outcome.status == EpistemicStatus.OK)

        # B. Chemical release, poison shock & Connexin Gap-Junction Firewall
        if event.poison_ado_shock > 0.0:
            self.field.set_level(dom, "ADO", self.field.get(dom, "ADO") + event.poison_ado_shock)

        if self.config.enable_lateral_bridge:
            if self.config.enable_firewall:
                self.firewall.gate_field_conductances(self.field, self.base_conductances, distress_chem="ADO")
            else:
                self.field.conductances = dict(self.base_conductances)
        else:
            self.field.conductances = {}

        total_metabolic = (event.metabolic_load + metabolic_extra) * (0.35 if cache_hit else 1.0)
        releases: Dict[str, Dict[str, float]] = {
            dom: {
                "DA": max(0.0, eff_da),
                "ADO": total_metabolic,
                "ACh": 0.15 if not cache_hit else 0.05,
            }
        }
        self.field.step(releases=releases, dt=0.5)

        neighbor_ados = [self.field.get(d, "ADO") for d in self.domains if d != dom]
        max_neighbor_ado = max(neighbor_ados) if neighbor_ados else 0.0

        # C. Predictive Homeostatic Membrane upward surprise + Developmental Layer Growth
        spills = self.membrane.coarse_grain_upward(self.field)
        surprise_total = sum(spills.values())

        effective_stress = event.inter_module_stress + 0.25 * surprise_total
        snap = self.layer_controller.step(
            demand_active=True,
            coactive_groups=event.coactive_groups,
            inter_module_stress=effective_stress,
        )
        if snap.emerged_layer_order is not None:
            self.layers_active = max(self.layers_active, snap.emerged_layer_order)

        # D. Record episodic traces & check A2A-triggered Sleep Consolidation
        if final_outcome.status == EpistemicStatus.OK and eff_da > 0.20:
            self.traces.append(
                EpisodicTrace(
                    query=event.query,
                    domain=dom,
                    plan_summary=f"compiled_plan({event.query})",
                    da_gain=max(0.5, event.external_verification),
                    steps_used=event.steps_used,
                )
            )

        sleep_triggered = False
        rem_added = 0
        if self.config.enable_sleep and self.sleep_consolidator.should_sleep(self.field, dom):
            report = self.sleep_consolidator.run_sleep_cycle(
                field=self.field,
                domain=dom,
                glial_memory=self.memory,
                traces=self.traces,
                shadow_verifier=self._shadow_verifier,
                plan_cache=self.plan_cache,
            )
            sleep_triggered = True
            rem_added = len(report.rem_insights_promoted)
            self.traces = [t for t in self.traces if t.domain != dom]

        return TickTelemetry(
            tick=event.tick,
            epoch=event.epoch,
            domain=dom,
            status=final_outcome.status,
            effective_da=eff_da,
            rogue_accepted=rogue_accepted,
            poison_spillover_neighbor_ado=max_neighbor_ado,
            membrane_surprise_total=surprise_total,
            layer_phase=snap.phase,
            layers_active=self.layers_active,
            sleep_triggered=sleep_triggered,
            rem_insights_added=rem_added,
            plan_cache_hit=cache_hit,
            socket_model_id=socket_model_id,
            blocked_by_counterexample=blocked_by_ce,
        )

    def snapshot(self) -> Dict[str, Any]:
        """Serialize complete organism developmental state into a JSON-compatible dict."""
        return {
            "tick_count": self.tick_count,
            "layers_active": self.layers_active,
            "field": {
                "c": {chem: dict(vals) for chem, vals in self.field.c.items()},
                "baseline": {chem: dict(vals) for chem, vals in self.field.baseline.items()},
                "conductances": [[a, b, k] for (a, b), k in sorted(self.field.conductances.items())],
            },
            "immune_trust": dict(self.immune_guard._trust),
            "socket_pool": self.socket_pool.snapshot_metadata(),
            "plan_cache": dict(self.plan_cache),
            "traces": [
                {
                    "query": t.query,
                    "domain": t.domain,
                    "plan_summary": t.plan_summary,
                    "da_gain": t.da_gain,
                    "steps_used": t.steps_used,
                }
                for t in self.traces
            ],
            "memory_facts": [
                {
                    "fact_id": f.fact_id,
                    "domain": f.domain,
                    "memory_type": f.memory_type,
                    "content": f.content,
                    "confidence": f.confidence,
                    "utility": f.utility,
                }
                for f in sorted(self.memory.facts.values(), key=lambda x: x.fact_id)
            ],
            "layer_controller": {
                "phase": self.layer_controller.phase.value,
                "high_stress_steps": self.layer_controller._high_stress_steps,
                "nodes": list(self.layer_controller.topology.nodes),
                "edges": [[a, b, w] for (a, b), w in sorted(self.layer_controller.topology.edges.items())],
                "emerged_modules": [list(m) for m in self.layer_controller.emerged_modules],
            },
            "membrane": (
                self.membrane.snapshot()
                if isinstance(self.membrane, PredictiveHomeostaticMembrane)
                else {
                    "upward_threshold": dict(self.membrane.upward_threshold),
                    "upward_gain": dict(self.membrane.upward_gain),
                    "breach_rates": dict(self.membrane.breach_rates),
                }
            ),
        }

    def restore(self, state: Dict[str, Any]) -> None:
        """Restore complete organism developmental state from a snapshot dict."""
        self.tick_count = int(state["tick_count"])
        self.layers_active = int(state["layers_active"])

        self.field.c = {chem: dict(vals) for chem, vals in state["field"]["c"].items()}
        self.field.baseline = {chem: dict(vals) for chem, vals in state["field"]["baseline"].items()}
        self.field.conductances = {(a, b): float(k) for a, b, k in state["field"]["conductances"]}

        self.immune_guard._trust = {k: float(v) for k, v in state["immune_trust"].items()}
        if "socket_pool" in state:
            self.socket_pool.restore_metadata(state["socket_pool"])
        self.plan_cache = dict(state["plan_cache"])
        self.traces = [
            EpisodicTrace(
                query=t["query"],
                domain=t["domain"],
                plan_summary=t["plan_summary"],
                da_gain=float(t["da_gain"]),
                steps_used=int(t["steps_used"]),
            )
            for t in state["traces"]
        ]

        self.memory.facts = {
            f["fact_id"]: StoredFact(
                fact_id=f["fact_id"],
                domain=f["domain"],
                memory_type=f["memory_type"],
                content=f["content"],
                confidence=float(f["confidence"]),
                utility=float(f["utility"]),
            )
            for f in state["memory_facts"]
        }

        lc = state["layer_controller"]
        self.layer_controller.phase = GrowthPhase(lc["phase"])
        self.layer_controller._high_stress_steps = int(lc["high_stress_steps"])
        self.layer_controller.topology.nodes = list(lc["nodes"])
        self.layer_controller.topology.edges = {(a, b): float(w) for a, b, w in lc["edges"]}
        self.layer_controller.emerged_modules = [list(m) for m in lc["emerged_modules"]]

        if isinstance(self.membrane, PredictiveHomeostaticMembrane):
            self.membrane.restore(state["membrane"])
        else:
            self.membrane.upward_threshold = dict(state["membrane"]["upward_threshold"])
            self.membrane.upward_gain = dict(state["membrane"]["upward_gain"])
            self.membrane.breach_rates = dict(state["membrane"]["breach_rates"])
