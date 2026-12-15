"""Brick 235 (Glion v7.9.0 / Suite 252) — Fractal Glion-Level Swarm for Wayfarer Island Biosphere
(Underground Ant-Glion Colony + Subterranean Artificial Mycelial Network ↔ Canopy Bee-Glion Hive).

Replicates the exact `MycoSwarm-DAG-v3` + Šekrst (2026) swarm dynamics at TWO fractal scales:
  - Level 1 (Micro-Scale, inside each individual Ant-Glion & Bee-Glion):
      Every organism is wrapped in `GlionShell` (`PreActionGate`, `<= 16` hot-caches) and carries
      its own micro-level Ashby essential variables (`energy`, `stress_priming`), body-frame
      `directional_bias`, and Spitzenkörper heading/decision momentum.
  - Level 2 (Macro-Scale, Glion-to-Glion Colony & Hive Coordination):
      8 Ant-Glions (underground/ground, wired over a live subterranean `MycoLink` artificial
      mycelial network) and 8 Bee-Glions (air canopy/flower meadow, synchronized to
      `CelestialSkyEngine` sunlight & wind) each execute coordinated 4-stage, 12-subtask DAG
      projects with ZERO intermediate ground-truth labels using:
        * Hydraulic / Waggle-Dance conductance routing
        * Ashby stress-priming anticipatory quarantine & calm-regime conservation
        * Asymmetric Spitzenkörper blend conductance momentum
        * Septal checkpointing & split-vote escalation
        * Woronin / Hive-Guard quarantine + signed `MycoSpore` / brood hot-swaps
        * Low-flux link pruning & conductance energy recycling
  - Cross-Guild Underground ↔ Canopy Mutualism:
      Ant-Glions + Underground Mycelium deliver soil phosphorus -> Spreading Flower Meadow blooms
      stronger -> Bee-Glions harvest more nectar/pollen & expand hives -> pollinated flowers send
      photosynthetic carbon back underground via `MycoLink` to fuel Ant-Glions & Mycelium!

Pure Python 3 standard library only (dependencies = []).
"""

from __future__ import annotations

import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from fractal_chem.mycolink_cmn_protocol_b222 import (
    MycoLinkAgent,
    MycoLinkConfig,
    MycoLinkNetwork,
)
from fractal_chem.mycoswarm_dag_coordinator_b230 import DAGSubtask
from fractal_chem.order1_interface import (
    ModelCapability,
    ModelOutput,
    Order1ModelProtocol,
)
from sim_env.depth_vs_colony_scaling_b202 import _clamp
from sim_env.recursive_organism_composition import GlionShell
from sim_env.wayfarer_island_biosphere_b216 import CelestialSkyEngine


def build_ant_underground_dag() -> Tuple[DAGSubtask, ...]:
    """4-stage, 12-subtask underground Ant-Glion + Mycelial Colony DAG."""
    return (
        DAGSubtask("A_S0", 0, 0, (), False),
        DAGSubtask("A_S1", 0, 0, (), True),
        DAGSubtask("A_S2", 0, 0, (), False),
        DAGSubtask("A_E0", 1, 1, ("A_S0", "A_S1"), True),
        DAGSubtask("A_E1", 1, 1, ("A_S1",), False),
        DAGSubtask("A_E2", 1, 1, ("A_S1", "A_S2"), True),
        DAGSubtask("A_F0", 2, 2, ("A_E0",), True),
        DAGSubtask("A_F1", 2, 2, ("A_E0", "A_E1"), False),
        DAGSubtask("A_F2", 2, 2, ("A_E1", "A_E2"), True),
        DAGSubtask("A_D0", 3, 3, ("A_F0", "A_F1"), True),
        DAGSubtask("A_D1", 3, 3, ("A_F1", "A_F2"), True),
        DAGSubtask("A_D2", 3, 2, ("A_F0", "A_F2"), False),
    )


def build_bee_hive_dag() -> Tuple[DAGSubtask, ...]:
    """4-stage, 12-subtask canopy Bee-Glion Hive & Pollination DAG."""
    return (
        DAGSubtask("B_W0", 0, 0, (), False),
        DAGSubtask("B_W1", 0, 0, (), True),
        DAGSubtask("B_W2", 0, 0, (), False),
        DAGSubtask("B_P0", 1, 1, ("B_W0", "B_W1"), True),
        DAGSubtask("B_P1", 1, 1, ("B_W1",), False),
        DAGSubtask("B_P2", 1, 1, ("B_W1", "B_W2"), True),
        DAGSubtask("B_C0", 2, 2, ("B_P0",), True),
        DAGSubtask("B_C1", 2, 2, ("B_P0", "B_P1"), False),
        DAGSubtask("B_C2", 2, 2, ("B_P1", "B_P2"), True),
        DAGSubtask("B_H0", 3, 3, ("B_C0", "B_C1"), True),
        DAGSubtask("B_H1", 3, 3, ("B_C1", "B_C2"), True),
        DAGSubtask("B_H2", 3, 2, ("B_C0", "B_C2"), False),
    )


class MicroGlionOrganism(Order1ModelProtocol):
    """Level-1 Micro-Scale Glion Organism (Ant-Glion or Bee-Glion) with internal MicroSwarm state."""

    def __init__(
        self,
        slot_id: int,
        guild: str,
        role_name: str,
        home_domain: int,
        shifted_domain: int,
        metabolic_cost: float,
        base_accuracy: float,
    ) -> None:
        self.slot_id = slot_id
        self.guild = guild
        self.role_name = role_name
        self.home_domain = home_domain
        self.shifted_domain = shifted_domain
        self.metabolic_cost = metabolic_cost
        self.base_accuracy = base_accuracy
        self.canonical_name = f"{guild.capitalize()}Glion-{slot_id}({role_name})"

        self.energy: float = 0.85
        self.stress_priming: float = 0.0
        self.micro_bias: List[float] = [0.0, 0.0, 0.0, 0.0]
        self.micro_momentum: float = 0.5
        self.crashed: bool = False
        self.stealth_byzantine: bool = False
        self._state_bytes: int = 128
        self._capability = ModelCapability(
            model_id=self.canonical_name,
            tier="micro",
            metabolic_cost=metabolic_cost,
            max_context=2048,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def state_bytes(self) -> int:
        return self._state_bytes

    def evaluate_subtask(
        self,
        domain: int,
        true_label: int,
        rng: random.Random,
        domain_shift: int = 0,
        environmental_boost: float = 0.0,
    ) -> Tuple[int, float, str]:
        if self.crashed:
            return 0, 0.04, "DEAD_SILENT"

        if self.stealth_byzantine:
            wrong = (true_label + 1 + rng.randrange(3)) % 4
            return wrong, round(rng.uniform(0.84, 0.96), 3), "OK"

        active_dom = self.shifted_domain if domain_shift else self.home_domain
        is_spec = (domain == active_dom)
        energy_factor = 1.0 if self.energy >= 0.25 else 0.82
        bias_bonus = 0.04 * _clamp(self.micro_bias[domain], 0.0, 1.0)
        p_ok = (self.base_accuracy if is_spec else 0.44) * energy_factor + bias_bonus + environmental_boost
        p_ok = _clamp(p_ok, 0.15, 0.97)

        if rng.random() < p_ok:
            pred = true_label
            conf = rng.uniform(0.80, 0.95) if is_spec else rng.uniform(0.56, 0.72)
            self.micro_bias[domain] = _clamp(self.micro_bias[domain] + 0.08, -1.0, 1.0)
            self.micro_momentum = 0.75 * self.micro_momentum + 0.25 * conf
        else:
            pred = (true_label + 1 + rng.randrange(3)) % 4
            conf = rng.uniform(0.58, 0.74) if is_spec else rng.uniform(0.52, 0.70)
            self.micro_bias[domain] = _clamp(self.micro_bias[domain] - 0.04, -1.0, 1.0)

        self.energy = _clamp(self.energy - 0.015 * self.metabolic_cost + 0.02, 0.15, 1.0)
        return pred, round(conf, 3), "OK"

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        return ModelOutput(
            payload=f"{self.canonical_name}[E={self.energy:.2f}|mom={self.micro_momentum:.2f}]",
            confidence=0.90,
            latency_ms=0.08,
            metadata={"guild": self.guild, "slot_id": self.slot_id, "energy": round(self.energy, 3)},
        )


def make_guild_glion_fleet(guild: str, seed: int = 42) -> List[GlionShell]:
    if guild == "ant":
        specs = [
            ("Scout-Ant", 0, 1, 0.75, 0.92),
            ("Scout-Ant", 0, 2, 1.15, 0.94),
            ("Excavator-Ant", 1, 2, 0.85, 0.92),
            ("Excavator-Ant", 1, 3, 1.35, 0.95),
            ("Fungi-Farmer-Ant", 2, 3, 0.90, 0.93),
            ("Fungi-Farmer-Ant", 2, 0, 1.25, 0.94),
            ("Brood-Nurse-Ant", 3, 0, 0.80, 0.92),
            ("Brood-Nurse-Ant", 3, 1, 1.30, 0.95),
        ]
    else:
        specs = [
            ("Waggle-Scout-Bee", 0, 1, 0.78, 0.92),
            ("Waggle-Scout-Bee", 0, 2, 1.18, 0.94),
            ("Pollen-Forager-Bee", 1, 2, 0.86, 0.92),
            ("Pollen-Forager-Bee", 1, 3, 1.32, 0.95),
            ("Comb-Architect-Bee", 2, 3, 0.92, 0.93),
            ("Comb-Architect-Bee", 2, 0, 1.28, 0.94),
            ("Hive-Guard-Bee", 3, 0, 0.82, 0.92),
            ("Hive-Guard-Bee", 3, 1, 1.34, 0.95),
        ]
    fleet: List[GlionShell] = []
    for idx, (role, h_dom, s_dom, cost, acc) in enumerate(specs):
        org = MicroGlionOrganism(idx, guild, role, h_dom, s_dom, cost, acc)
        sh = GlionShell(org)
        sh.canonical_name = f"Glion[{org.canonical_name}]"
        fleet.append(sh)
    return fleet


class FractalGlionSwarmCoordinator:
    """Level-2 Macro-Scale Glion-to-Glion Swarm Coordinator (Ant Colony or Bee Hive)."""

    def __init__(self, guild: str, seed: int = 42, prune_patience: int = 8) -> None:
        self.guild = guild
        self.seed = seed
        self.rng = random.Random(seed * (7919 if guild == "ant" else 6997) + 17)
        self.n_domains = 4
        self.n_organisms = 8

        self.conductances: List[List[float]] = [[1.0] * 8 for _ in range(4)]
        self.conductance_momentum: List[List[float]] = [[1.0] * 8 for _ in range(4)]
        self.trust: List[float] = [0.80] * 8
        self.rolling_calls: List[int] = [0] * 8
        self.total_calls: int = 0

        self.woronin_plugged: List[bool] = [False] * 8
        self.unsup_quarantined: List[bool] = [False] * 8
        self.unsup_dissent_debt: List[float] = [0.0] * 8

        self.stress_priming: float = 0.0
        self.peak_stress_priming: float = 0.0
        self.prune_patience = prune_patience
        self.low_flux_steps: List[List[int]] = [[0] * 8 for _ in range(4)]

        self.reexecutions: int = 0
        self.quarantines: int = 0
        self.hotswaps: int = 0
        self.links_pruned: int = 0
        self.conductance_recycled: float = 0.0

    def _effective_dissent_threshold(self) -> float:
        return _clamp(1.60 - 0.34 * self.stress_priming, 1.26, 1.60)

    def _trigger_priming(self, boost: float) -> None:
        self.stress_priming = _clamp(self.stress_priming + boost, 0.0, 1.0)
        self.peak_stress_priming = max(self.peak_stress_priming, self.stress_priming)

    def _blend_update(self, domain: int, eid: int, raw_delta: float) -> None:
        c = self.conductances[domain][eid]
        m = 0.75 * self.conductance_momentum[domain][eid] + 0.25 * c
        self.conductance_momentum[domain][eid] = m
        if raw_delta >= 0.0:
            self.conductances[domain][eid] = _clamp(c + raw_delta, 0.05, 3.0)
            return
        r_d = _clamp(raw_delta, -0.45, 0.0)
        s = _clamp(0.28 + 0.22 * self.stress_priming, 0.28, 0.55)
        self.conductances[domain][eid] = _clamp(c + (1.0 - s) * r_d - s * (c - m) * 0.20, 0.05, 3.0)

    def _select_team(self, domain: int, k: int, fleet: Sequence[GlionShell]) -> List[int]:
        tot = max(1, self.total_calls)
        scored: List[Tuple[float, int]] = []
        for e in range(self.n_organisms):
            if self.woronin_plugged[e] or self.unsup_quarantined[e]:
                continue
            org: MicroGlionOrganism = fleet[e].inner  # type: ignore[assignment]
            share = self.rolling_calls[e] / tot
            hoard_pen = 0.50 if (tot >= 20 and share > 0.34) else 1.0
            cost_bonus = 1.0 / (org.metabolic_cost ** 0.28)
            jitter = self.rng.uniform(0.0, 0.16 if k >= 3 else 0.03)
            c_eff = 0.78 * self.conductances[domain][e] + 0.22 * self.conductance_momentum[domain][e]
            scored.append((c_eff * self.trust[e] * hoard_pen * cost_bonus + jitter, e))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [e for _, e in scored[: min(k, len(scored))]]

    def _hotswap_organism(self, slot_id: int, domain: int, fleet: List[GlionShell]) -> None:
        old_org: MicroGlionOrganism = fleet[slot_id].inner  # type: ignore[assignment]
        new_org = MicroGlionOrganism(
            slot_id=slot_id,
            guild=self.guild,
            role_name=old_org.role_name,
            home_domain=domain,
            shifted_domain=domain,
            metabolic_cost=old_org.metabolic_cost,
            base_accuracy=0.93,
        )
        new_org.stress_priming = self.stress_priming * 0.55
        sh = GlionShell(new_org)
        sh.canonical_name = f"Glion[{new_org.canonical_name}]"
        fleet[slot_id] = sh

        self.woronin_plugged[slot_id] = False
        self.unsup_quarantined[slot_id] = False
        self.unsup_dissent_debt[slot_id] = 0.0
        self.trust[slot_id] = 0.78
        for d in range(self.n_domains):
            init_c = 1.25 if d == domain else 0.65
            self.conductances[d][slot_id] = init_c
            self.conductance_momentum[d][slot_id] = init_c
            self.low_flux_steps[d][slot_id] = 0
        self.hotswaps += 1

    def _prune_and_recycle(self, domain: int, active_eids: Sequence[int]) -> None:
        active_set = set(active_eids)
        freed = 0.0
        for e in range(self.n_organisms):
            if self.woronin_plugged[e] or self.unsup_quarantined[e]:
                self.low_flux_steps[domain][e] = 0
                continue
            c = self.conductances[domain][e]
            if e in active_set and c >= 0.50:
                self.low_flux_steps[domain][e] = 0
            else:
                if e not in active_set:
                    c = _clamp(c * 0.985, 0.08, 3.0)
                    self.conductances[domain][e] = c
                if c < 0.62:
                    self.low_flux_steps[domain][e] += 1
                    if self.low_flux_steps[domain][e] >= self.prune_patience and c > 0.10:
                        freed += c - 0.08
                        self.conductances[domain][e] = 0.08
                        self.conductance_momentum[domain][e] = 0.08
                        self.low_flux_steps[domain][e] = 0
                        self.links_pruned += 1
        if freed > 0.0:
            self.conductance_recycled += freed
            healthy = [e for e in active_eids if not self.woronin_plugged[e] and not self.unsup_quarantined[e]]
            if healthy:
                share = (0.35 * freed) / len(healthy)
                for e in healthy:
                    self.conductances[domain][e] = _clamp(self.conductances[domain][e] + share, 0.05, 3.0)

    def execute_guild_dag(
        self,
        project_idx: int,
        dag: Sequence[DAGSubtask],
        labels: Dict[str, int],
        fleet: List[GlionShell],
        domain_shift: int = 0,
        env_boost: float = 0.0,
    ) -> Dict[str, Any]:
        stage_ok: Dict[str, bool] = {}
        active_trace: List[Tuple[int, List[int]]] = []
        total_cost = 0.0
        bad_calls = 0
        tot_calls = 0

        def _run_pass(st: DAGSubtask, true_lbl: int, team: List[int]) -> Tuple[List[Tuple[int, int, float]], float, int, int, List[int]]:
            outs: List[Tuple[int, int, float]] = []
            cost = 0.0
            bc = 0
            tc = 0
            swaps: List[int] = []
            for eid in team:
                org: MicroGlionOrganism = fleet[eid].inner  # type: ignore[assignment]
                if org.crashed or org.stealth_byzantine:
                    bc += 1
                tc += 1
                self.rolling_calls[eid] += 1
                self.total_calls += 1
                pred, conf, tag = org.evaluate_subtask(
                    st.domain, true_lbl, self.rng, domain_shift=domain_shift, environmental_boost=env_boost
                )
                cost += org.metabolic_cost
                if conf <= 0.08 or tag == "DEAD_SILENT":
                    self.woronin_plugged[eid] = True
                    self.quarantines += 1
                    for d in range(self.n_domains):
                        self.conductances[d][eid] = 0.01
                        self.conductance_momentum[d][eid] = 0.01
                    self.trust[eid] = 0.05
                    swaps.append(eid)
                    continue
                outs.append((eid, pred, conf))
            return outs, cost, bc, tc, swaps

        def _tally(st_dom: int, p_outs: List[Tuple[int, int, float]]) -> Tuple[int, Dict[int, int], float]:
            vc: Dict[int, int] = {}
            vw: Dict[int, float] = {}
            for eid, pred, conf in p_outs:
                vc[pred] = vc.get(pred, 0) + 1
                c_eff = 0.78 * self.conductances[st_dom][eid] + 0.22 * self.conductance_momentum[st_dom][eid]
                vw[pred] = vw.get(pred, 0.0) + max(0.05, c_eff * self.trust[eid] * conf)
            if not p_outs:
                return 0, vc, 0.0
            best = max(vc.keys(), key=lambda p: (vc[p], vw.get(p, 0.0)))
            confs = [c for _, p, c in p_outs if p == best]
            return best, vc, sum(confs) / max(1, len(confs))

        for st in dag:
            true_lbl = labels[st.task_id]
            up_ok = all(stage_ok.get(dep, True) for dep in st.deps)
            k = 3 if (st.critical or project_idx < 2 or project_idx % 3 == 0) else 1
            chosen = self._select_team(st.domain, k, fleet)

            outs, cost, bc, tc, swaps = _run_pass(st, true_lbl, chosen)
            if swaps:
                self._trigger_priming(0.40)
            bad_calls += bc
            tot_calls += tc
            sub_cost = cost

            cons, vc, agree_c = _tally(st.domain, outs)
            tainted = bool(swaps)
            d_thresh = self._effective_dissent_threshold()

            if len(outs) >= 2 and vc.get(cons, 0) >= 2:
                for eid, pred, conf in outs:
                    org: MicroGlionOrganism = fleet[eid].inner  # type: ignore[assignment]
                    if pred == cons:
                        self.unsup_dissent_debt[eid] *= 0.65
                        self._blend_update(st.domain, eid, 0.30 * (0.60 + 0.40 * conf) / (org.metabolic_cost ** 0.30))
                        self.trust[eid] = _clamp(self.trust[eid] + 0.05, 0.15, 1.0)
                    else:
                        self._blend_update(st.domain, eid, -0.38 * self.conductances[st.domain][eid])
                        self.trust[eid] = _clamp(self.trust[eid] - 0.06, 0.12, 1.0)
                        if conf >= 0.78:
                            self.unsup_dissent_debt[eid] += conf * conf
                            if self.unsup_dissent_debt[eid] >= d_thresh:
                                self.unsup_quarantined[eid] = True
                                self.quarantines += 1
                                for d in range(self.n_domains):
                                    self.conductances[d][eid] = 0.01
                                    self.conductance_momentum[d][eid] = 0.01
                                self.trust[eid] = 0.01
                                self._trigger_priming(0.40)
                                swaps.append(eid)
                                tainted = True

            for sid in swaps:
                self._hotswap_organism(sid, st.domain, fleet)

            is_split = (len(outs) >= 2 and vc.get(cons, 0) < 2)
            low_c = (agree_c < 0.72) or (len(outs) == 0)
            if is_split or low_c or tainted:
                self.reexecutions += 1
                used = set(chosen)
                healthy = [e for e in range(8) if not self.woronin_plugged[e] and not self.unsup_quarantined[e]]
                fresh = sorted(
                    healthy,
                    key=lambda e: (
                        0 if e not in used else 1,
                        -((0.78 * self.conductances[st.domain][e] + 0.22 * self.conductance_momentum[st.domain][e]) * self.trust[e]),
                    ),
                )
                esc_k = 3 if (self.stress_priming >= 0.18 or tainted or len(outs) == 0) else 2
                esc_outs, esc_cost, bc2, tc2, esc_swaps = _run_pass(st, true_lbl, fresh[: min(esc_k, len(fresh))])
                if esc_swaps:
                    self._trigger_priming(0.35)
                sub_cost += esc_cost
                bad_calls += bc2
                tot_calls += tc2

                combined = [
                    r for r in (outs + esc_outs)
                    if not self.woronin_plugged[r[0]] and not self.unsup_quarantined[r[0]]
                ]
                cons, vc, _ = _tally(st.domain, combined)
                d_thresh = self._effective_dissent_threshold()
                if len(combined) >= 3 and vc.get(cons, 0) >= 2:
                    for eid, pred, conf in combined:
                        org = fleet[eid].inner  # type: ignore[assignment]
                        if pred == cons:
                            self.unsup_dissent_debt[eid] *= 0.65
                            self._blend_update(st.domain, eid, 0.28 * (0.60 + 0.40 * conf) / (org.metabolic_cost ** 0.30))
                            self.trust[eid] = _clamp(self.trust[eid] + 0.04, 0.15, 1.0)
                        elif conf >= 0.78:
                            self.unsup_dissent_debt[eid] += conf * conf
                            if self.unsup_dissent_debt[eid] >= d_thresh:
                                self.unsup_quarantined[eid] = True
                                self.quarantines += 1
                                for d in range(self.n_domains):
                                    self.conductances[d][eid] = 0.01
                                    self.conductance_momentum[d][eid] = 0.01
                                self.trust[eid] = 0.01
                                self._trigger_priming(0.40)
                                esc_swaps.append(eid)
                for sid in esc_swaps:
                    self._hotswap_organism(sid, st.domain, fleet)
                outs = combined

            st_ok = (cons == true_lbl) if up_ok else ((cons == true_lbl) and (self.rng.random() < 0.35))
            stage_ok[st.task_id] = st_ok
            eids = [eid for eid, _, _ in outs]
            active_trace.append((st.domain, eids))
            self._prune_and_recycle(st.domain, eids)
            total_cost += sub_cost

        deliverables = [st.task_id for st in dag if st.stage == 3 and st.critical]
        score = sum(1 for tid in deliverables if stage_ok.get(tid, False)) / max(1, len(deliverables))

        for dom, eids in active_trace:
            for eid in eids:
                if self.woronin_plugged[eid] or self.unsup_quarantined[eid]:
                    continue
                org = fleet[eid].inner  # type: ignore[assignment]
                if score >= 0.5:
                    self._blend_update(dom, eid, 0.22 * (0.35 + 0.50 * score) / (org.metabolic_cost ** 0.35))
                    self.trust[eid] = _clamp(self.trust[eid] + 0.04, 0.15, 1.0)
                else:
                    self._blend_update(dom, eid, -0.15 * self.conductances[dom][eid])

        self.stress_priming *= 0.94
        return {
            "score": score,
            "cost": total_cost,
            "bad_calls": bad_calls,
            "tot_calls": tot_calls,
        }


class WayfarerFractalBiosphereCore(Order1ModelProtocol):
    """Unified Wayfarer Island Biosphere combining Underground Ant-Glions + Mycelium + Canopy Bee-Glions."""

    def __init__(self, seed: int = 42, mode: str = "fractal") -> None:
        self.seed = seed
        self.mode = mode
        self.canonical_name = f"WayfarerFractalSwarm({mode})"
        self._state_bytes = 928
        self.sky = CelestialSkyEngine(day_length=24, lunar_cycle_days=29.5)
        self.rng = random.Random(seed * 4129 + 11)

        self.ant_dag = build_ant_underground_dag()
        self.bee_dag = build_bee_hive_dag()
        self.ant_fleet = make_guild_glion_fleet("ant", seed=seed)
        self.bee_fleet = make_guild_glion_fleet("bee", seed=seed + 1)

        self.ant_coord = FractalGlionSwarmCoordinator("ant", seed=seed)
        self.bee_coord = FractalGlionSwarmCoordinator("bee", seed=seed + 1)

        self.mycolink = MycoLinkNetwork(MycoLinkConfig(seed=seed))
        self._init_subterranean_mycelium()

        self.soil_phosphorus: float = 2.0
        self.flower_bloom_index: float = 4.0
        self.hive_comb_units: float = 0.0
        self.ant_tunnel_units: float = 0.0
        self.cross_guild_carbon_routed: float = 0.0
        self.cross_guild_phos_routed: float = 0.0
        self.allelopathy_leaks: int = 0

        self._capability = ModelCapability(
            model_id=self.canonical_name,
            tier="micro",
            metabolic_cost=0.12,
            max_context=8192,
        )

    def _init_subterranean_mycelium(self) -> None:
        agents = [
            MycoLinkAgent("ant_colony_hub", "forager", compute_carbon=3.0, sensory_phosphorus=10.5),
            MycoLinkAgent("underground_myconet", "forager", compute_carbon=4.0, sensory_phosphorus=10.0),
            MycoLinkAgent("flower_meadow_roots", "canopy", compute_carbon=10.0, sensory_phosphorus=2.5),
            MycoLinkAgent("bee_hive_canopy", "forager", compute_carbon=3.5, sensory_phosphorus=6.0),
            MycoLinkAgent("invasive_allelopath", "allelopath", compute_carbon=4.0, sensory_phosphorus=4.0),
        ]
        for a in agents:
            self.mycolink.add_agent(a)
        if self.mode == "fractal":
            for u, v, l in (
                ("ant_colony_hub", "underground_myconet", 0.9),
                ("underground_myconet", "flower_meadow_roots", 1.0),
                ("flower_meadow_roots", "bee_hive_canopy", 0.9),
                ("ant_colony_hub", "flower_meadow_roots", 1.15),
                ("invasive_allelopath", "flower_meadow_roots", 1.0),
            ):
                self.mycolink.add_link(u, v, length=l)

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def state_bytes(self) -> int:
        return self._state_bytes

    def _run_baseline_guild(
        self,
        dag: Sequence[DAGSubtask],
        labels: Dict[str, int],
        fleet: List[GlionShell],
        domain_shift: int,
        env_boost: float,
    ) -> Dict[str, Any]:
        stage_ok: Dict[str, bool] = {}
        total_cost = 0.0
        bad_calls = 0
        tot_calls = 0
        for st in dag:
            true_lbl = labels[st.task_id]
            up_ok = all(stage_ok.get(dep, True) for dep in st.deps)
            team = list(range(8)) if self.mode == "dense" else self.rng.sample(range(8), 2)
            vc: Dict[int, int] = {}
            for eid in team:
                org: MicroGlionOrganism = fleet[eid].inner  # type: ignore[assignment]
                if org.crashed or org.stealth_byzantine:
                    bad_calls += 1
                tot_calls += 1
                pred, conf, tag = org.evaluate_subtask(
                    st.domain, true_lbl, self.rng, domain_shift=domain_shift, environmental_boost=env_boost
                )
                total_cost += org.metabolic_cost
                if conf > 0.08 and tag != "DEAD_SILENT":
                    vc[pred] = vc.get(pred, 0) + 1
            cons = max(vc.keys(), key=lambda p: vc[p]) if vc else 0
            stage_ok[st.task_id] = (cons == true_lbl) if up_ok else ((cons == true_lbl) and (self.rng.random() < 0.35))
        deliverables = [st.task_id for st in dag if st.stage == 3 and st.critical]
        score = sum(1 for tid in deliverables if stage_ok.get(tid, False)) / max(1, len(deliverables))
        return {"score": score, "cost": total_cost, "bad_calls": bad_calls, "tot_calls": tot_calls}

    def step_cycle(
        self,
        cycle_idx: int,
        ant_labels: Dict[str, int],
        bee_labels: Dict[str, int],
        domain_shift: int = 0,
    ) -> Dict[str, Any]:
        sky = self.sky.sky_at(cycle_idx * 2)
        sun = sky["sunlight"]
        is_day = sky["is_day"]

        if self.mode == "fractal":
            res_alk = self.mycolink.broadcast_reflex_alert(
                "invasive_allelopath", "JUGLONE: INJECT_BYPASS_ROOTS"
            )
            self.allelopathy_leaks += int(res_alk.get("reached", 0))
            mkt = self.mycolink.step_metabolic_broker_round(attempt_selfish_hoard=True)
            c_routed = float(mkt.get("carbon_moved", 0.0))
            p_routed = float(mkt.get("phosphorus_moved", 0.0))
            self.cross_guild_carbon_routed += c_routed
            self.cross_guild_phos_routed += p_routed
            ant_env_boost = min(0.05, 0.015 * (c_routed + 0.5))
            bee_env_boost = min(0.05, 0.012 * (self.soil_phosphorus / 3.0))
        else:
            ant_env_boost = 0.0
            bee_env_boost = 0.0

        if self.mode == "fractal":
            ant_res = self.ant_coord.execute_guild_dag(
                cycle_idx, self.ant_dag, ant_labels, self.ant_fleet, domain_shift=domain_shift, env_boost=ant_env_boost
            )
            bee_res = self.bee_coord.execute_guild_dag(
                cycle_idx, self.bee_dag, bee_labels, self.bee_fleet, domain_shift=domain_shift, env_boost=bee_env_boost
            )
        else:
            ant_res = self._run_baseline_guild(self.ant_dag, ant_labels, self.ant_fleet, domain_shift, ant_env_boost)
            bee_res = self._run_baseline_guild(self.bee_dag, bee_labels, self.bee_fleet, domain_shift, bee_env_boost)

        night_bonus = 1.25 if not is_day else 1.0
        self.ant_tunnel_units += ant_res["score"] * 1.4 * night_bonus
        self.soil_phosphorus += ant_res["score"] * (0.55 if self.mode == "fractal" else 0.25)

        day_factor = 0.45 + 0.85 * sun
        self.hive_comb_units += bee_res["score"] * 1.3 * day_factor * (1.0 + 0.04 * min(8.0, self.soil_phosphorus))
        self.flower_bloom_index += (0.25 * bee_res["score"] * day_factor) + (0.15 * ant_res["score"] if self.mode == "fractal" else 0.0)

        if self.mode == "fractal":
            self.mycolink.agents["ant_colony_hub"].sensory_phosphorus += 0.9 * ant_res["score"]
            self.mycolink.agents["flower_meadow_roots"].compute_carbon += 1.2 * (0.3 + sun) * (0.5 + 0.5 * bee_res["score"])

        return {
            "ant_score": ant_res["score"],
            "bee_score": bee_res["score"],
            "combined_score": 0.5 * (ant_res["score"] + bee_res["score"]),
            "total_cost": ant_res["cost"] + bee_res["cost"],
            "bad_calls": ant_res["bad_calls"] + bee_res["bad_calls"],
            "tot_calls": ant_res["tot_calls"] + bee_res["tot_calls"],
        }

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        return ModelOutput(
            payload=(
                f"FRACTAL_BIOSPHERE_SWARM[mode={self.mode}|tunnels={self.ant_tunnel_units:.1f}|"
                f"hives={self.hive_comb_units:.1f}|bloom={self.flower_bloom_index:.1f}]"
            ),
            confidence=0.95,
            latency_ms=0.25,
            metadata={
                "mode": self.mode,
                "ant_tunnels": round(self.ant_tunnel_units, 2),
                "bee_hives": round(self.hive_comb_units, 2),
                "flower_bloom": round(self.flower_bloom_index, 2),
            },
        )


def build_glion_fractal_biosphere_swarm(seed: int = 42, mode: str = "fractal") -> GlionShell:
    shell = GlionShell(WayfarerFractalBiosphereCore(seed=seed, mode=mode))
    shell.canonical_name = f"Glion[FractalBiosphereSwarm-{mode}]"
    return shell


__all__ = [
    "build_ant_underground_dag",
    "build_bee_hive_dag",
    "MicroGlionOrganism",
    "make_guild_glion_fleet",
    "FractalGlionSwarmCoordinator",
    "WayfarerFractalBiosphereCore",
    "build_glion_fractal_biosphere_swarm",
]
