"""Brick 233 (Glion v7.9.0 / Suite 250) — Šekrst Minimal-Cognition Substrate for MycoNet-2.

Integrates the four genuinely novel minimal-cognition mechanisms from Kristina Šekrst (2026)
("Fungal Memory and Minimal Cognition", Topics in Cognitive Science) and the DeepSeek
12-brick exploration into pure Python 3 stdlib Glion architecture (dependencies = []):

  1. Ashby Essential-Variable Viability Regulator:
     Dual essential variables (`energy`, `integrity`) with viability bands, compounding
     starvation->integrity stress damage, energy-gated self-repair, and behavioral
     speed modulation.
  2. Non-Representational Structural Memory & Transgenerational Priming:
     Body-frame 5-slot `directional_bias` updated solely by `Δ(sensed)` (no world map!)
     with adaptive forgetting, plus edge-triggered `stress_priming` that shifts viability
     bands earlier and is inherited by daughter branches.
  3. Spitzenkörper Blend-Formulation Persistence:
     Blends sensor turn with per-agent EMA heading momentum via
     `raw - s * angle_diff(heading + raw, momentum)`, scaling noisy sensor turns by (1-s),
     with `s` dynamically boosted by impending transport inflow and `stress_priming`.
  4. Adaptive Conductance + Anastomosis + Low-Flux Cross-Edge Pruning & Energy Recycling:
     Self-organizing loop topology (`alpha_coefficient`) where idle cross-edges prune
     after `prune_patience` steps and recycle conductance back into incident agent energy.

Wrapped in the universal outer `GlionShell` safety membrane (`Glion[MycoCognition-2]`).
Pure Python 3 standard library only (dependencies = []).
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from fractal_chem.order1_interface import (
    ModelCapability,
    ModelOutput,
    Order1ModelProtocol,
)
from sim_env.depth_vs_colony_scaling_b202 import _clamp
from sim_env.recursive_organism_composition import GlionShell


SENSOR_ANGLES: Tuple[float, ...] = (
    -math.pi / 2.0,
    -math.pi / 4.0,
    0.0,
    math.pi / 4.0,
    math.pi / 2.0,
)


def angle_diff(a: float, b: float) -> float:
    """Signed shortest angle from b to a in (-pi, pi]."""
    d = (a - b + math.pi) % (2.0 * math.pi) - math.pi
    return d


class StdlibNutrientField:
    """Pure-Python 2D bilinear scalar nutrient field (zero numpy)."""

    def __init__(self, width: int = 100, height: int = 100, initial: float = 0.0) -> None:
        self.width = width
        self.height = height
        self.nx = width + 1
        self.ny = height + 1
        self.grid: List[List[float]] = [[float(initial)] * self.ny for _ in range(self.nx)]

    def add_gaussian(self, cx: float, cy: float, amplitude: float, sigma: float) -> None:
        inv_2s2 = 1.0 / (2.0 * sigma * sigma)
        for i in range(self.nx):
            dx2 = (i - cx) * (i - cx)
            row = self.grid[i]
            for j in range(self.ny):
                dy2 = (j - cy) * (j - cy)
                row[j] += amplitude * math.exp(-(dx2 + dy2) * inv_2s2)

    def add_noise(self, sigma: float, rng: random.Random) -> None:
        for i in range(self.nx):
            row = self.grid[i]
            for j in range(self.ny):
                row[j] = max(0.0, row[j] + rng.gauss(0.0, sigma))

    def sample(self, x: float, y: float) -> float:
        gx = _clamp(x, 0.0, float(self.nx - 1))
        gy = _clamp(y, 0.0, float(self.ny - 1))
        i0 = int(math.floor(gx))
        j0 = int(math.floor(gy))
        i1 = min(i0 + 1, self.nx - 1)
        j1 = min(j0 + 1, self.ny - 1)
        fx = gx - i0
        fy = gy - j0
        v00 = self.grid[i0][j0]
        v10 = self.grid[i1][j0]
        v01 = self.grid[i0][j1]
        v11 = self.grid[i1][j1]
        return (
            v00 * (1.0 - fx) * (1.0 - fy)
            + v10 * fx * (1.0 - fy)
            + v01 * (1.0 - fx) * fy
            + v11 * fx * fy
        )

    def consume(self, x: float, y: float, amount: float) -> float:
        if amount <= 0.0:
            return 0.0
        gx = _clamp(x, 0.0, float(self.nx - 1))
        gy = _clamp(y, 0.0, float(self.ny - 1))
        i0 = int(math.floor(gx))
        j0 = int(math.floor(gy))
        i1 = min(i0 + 1, self.nx - 1)
        j1 = min(j0 + 1, self.ny - 1)
        fx = gx - i0
        fy = gy - j0
        taken = 0.0
        for ii, jj, w in (
            (i0, j0, (1.0 - fx) * (1.0 - fy)),
            (i1, j0, fx * (1.0 - fy)),
            (i0, j1, (1.0 - fx) * fy),
            (i1, j1, fx * fy),
        ):
            before = self.grid[ii][jj]
            t = min(amount * w, before)
            self.grid[ii][jj] = before - t
            taken += t
        return taken


@dataclass
class SekrstHyphalTip:
    """Autonomous hyphal tip uniting Ashby viability, body-frame memory & Spitzenkörper momentum."""

    agent_id: int
    parent_id: Optional[int]
    generation: int
    x: float
    y: float
    heading: float
    base_speed: float = 0.55
    speed: float = 0.55
    sensor_distance: float = 2.5
    turn_rate: float = 0.32
    noise: float = 0.04
    consumption_rate: float = 0.004

    # Ashby Essential Variables (Brick 2)
    energy: float = 0.85
    integrity: float = 1.0
    dead: bool = False
    surplus: bool = False
    base_band_low: float = 0.22
    band_high: float = 0.86
    base_critical_energy: float = 0.10

    # Non-Representational Structural Memory (Brick 3)
    directional_bias: List[float] = field(default_factory=lambda: [0.0] * 5)
    stress_priming: float = 0.0
    in_stress: bool = False
    last_turn_index: Optional[int] = None

    # Spitzenkörper Heading Momentum (Brick 6)
    momentum: Optional[float] = None
    trace: List[Tuple[float, float]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.trace:
            self.trace.append((self.x, self.y))

    def effective_band_low(self) -> float:
        return self.base_band_low + 0.22 * self.stress_priming

    def effective_critical_energy(self) -> float:
        return self.base_critical_energy + 0.10 * self.stress_priming

    def sense_biased_turn(self, field: StdlibNutrientField) -> float:
        """Body-frame biased gradient sensing (zero world map)."""
        cur = field.sample(
            self.x + self.sensor_distance * math.cos(self.heading),
            self.y + self.sensor_distance * math.sin(self.heading),
        )
        best_val = cur
        best_angle = 0.0
        best_idx: Optional[int] = None
        for k, da in enumerate(SENSOR_ANGLES):
            if da == 0.0:
                continue
            ang = self.heading + da
            v = field.sample(
                self.x + self.sensor_distance * math.cos(ang),
                self.y + self.sensor_distance * math.sin(ang),
            )
            weighted = v * (1.0 + self.directional_bias[k])
            if weighted > best_val:
                best_val = weighted
                best_angle = da
                best_idx = k
        self.last_turn_index = best_idx
        return best_angle

    def step_tip(
        self,
        field: StdlibNutrientField,
        rng: random.Random,
        net_inflow: float = 0.0,
        spitzen_mode: str = "blend",  # "blend" | "additive" | "off"
        base_strength: float = 0.42,
        momentum_alpha: float = 0.70,
    ) -> float:
        if self.dead:
            return 0.0

        # 1. Ashby Viability Speed Modulation (with stress-priming threshold shift)
        band_low = self.effective_band_low()
        crit_e = self.effective_critical_energy()
        spd = self.base_speed
        if self.energy < band_low:
            spd *= 0.50
        if self.energy < crit_e:
            spd = 0.0
        if self.integrity < 0.30:
            spd *= 0.60
        if self.integrity < 0.10:
            spd = 0.0
        self.speed = spd

        # 2. Update Spitzenkörper momentum EMA
        if self.momentum is None:
            self.momentum = self.heading
        else:
            self.momentum += (1.0 - momentum_alpha) * angle_diff(self.heading, self.momentum)

        # 3. Biased sensing + Spitzenkörper persistence
        sensed_before = field.sample(self.x, self.y)
        raw_da = _clamp(self.sense_biased_turn(field), -self.turn_rate, self.turn_rate)

        if spitzen_mode != "off":
            strength = base_strength
            if net_inflow > 0.0:
                strength += 0.25 * min(1.0, net_inflow / 0.05)
            strength += 0.30 * self.stress_priming
            strength = min(0.82, strength)

            if spitzen_mode == "blend":
                # Blend formulation: scales noisy sensor signal by (1-s) and pulls toward momentum
                intended = self.heading + raw_da
                dev = angle_diff(intended, self.momentum)
                corr = _clamp(-strength * dev, -self.turn_rate, self.turn_rate)
                da = raw_da + corr
            else:
                # Naive additive correction on current heading (DeepSeek Brick 6 ablation)
                dev = angle_diff(self.heading, self.momentum)
                corr = _clamp(-strength * dev, -self.turn_rate, self.turn_rate)
                da = raw_da + corr
        else:
            da = raw_da

        self.heading += _clamp(da, -self.turn_rate, self.turn_rate)
        self.heading += rng.gauss(0.0, self.noise)

        self.x = _clamp(self.x + self.speed * math.cos(self.heading), 1.0, float(field.width - 1))
        self.y = _clamp(self.y + self.speed * math.sin(self.heading), 1.0, float(field.height - 1))
        field.consume(self.x, self.y, self.consumption_rate)
        self.trace.append((self.x, self.y))
        sensed_after = field.sample(self.x, self.y)

        # 4. Update Ashby Essential Variables
        repairing = (self.integrity < 0.75) and (self.energy > 0.30)
        intake = 0.10 * sensed_after
        metabolism = 0.005
        move_cost = 0.018 * abs(self.speed)
        repair_cost = 0.010 if repairing else 0.0
        self.energy = _clamp(self.energy + intake - metabolism - move_cost - repair_cost, 0.0, 1.0)
        self.surplus = self.energy > self.band_high

        strain = 0.008 * abs(self.speed)
        stress_dmg = 0.003 if self.energy < band_low else 0.0
        repair = 0.012 if repairing else 0.0
        self.integrity = _clamp(self.integrity + repair - strain - stress_dmg, 0.0, 1.0)
        if self.integrity <= 0.0:
            self.dead = True

        # 5. Update Non-Representational Structural Memory
        delta_s = sensed_after - sensed_before
        if self.last_turn_index is not None:
            k = self.last_turn_index
            if delta_s > 1e-4:
                self.directional_bias[k] = _clamp(self.directional_bias[k] + 0.06, -1.0, 1.0)
            elif delta_s < -1e-4:
                self.directional_bias[k] = _clamp(self.directional_bias[k] - 0.05, -1.0, 1.0)
        for i in range(5):
            self.directional_bias[i] *= 0.992

        low_e = self.energy < crit_e
        if low_e and not self.in_stress:
            self.stress_priming = min(1.0, self.stress_priming + 0.30)
        self.in_stress = low_e
        self.stress_priming *= 0.9995

        return sensed_after


class SekrstMycoCognitionColony(Order1ModelProtocol):
    """Full Šekrst (2026) + Fricker (2017) Minimal-Cognition Colony (`576 B` core state)."""

    def __init__(
        self,
        start_x: float = 50.0,
        start_y: float = 50.0,
        heading: float = 0.0,
        seed: int = 42,
        branch_prob: float = 0.06,
        bias_threshold: float = 0.18,
        max_population: int = 60,
        anastomosis_radius: float = 14.0,
        prune_patience: int = 18,
        spitzen_mode: str = "blend",
    ) -> None:
        self.seed = seed
        self.rng = random.Random(seed * 6997 + 13)
        self.canonical_name = "MycoCognition-2"
        self._state_bytes = 576  # Compact colony controller + viability/memory/pruning summary

        self.branch_prob = branch_prob
        self.bias_threshold = bias_threshold
        self.max_population = max_population
        self.anastomosis_radius = anastomosis_radius
        self.prune_patience = prune_patience
        self.spitzen_mode = spitzen_mode

        root = SekrstHyphalTip(
            agent_id=0,
            parent_id=None,
            generation=0,
            x=start_x,
            y=start_y,
            heading=heading,
        )
        self.agents: List[SekrstHyphalTip] = [root]
        self.dead_agents: List[SekrstHyphalTip] = []
        self.tree: Dict[int, Optional[int]] = {0: None}
        self.cross_edges: Set[frozenset] = set()
        self.conductance: Dict[frozenset, float] = {}
        self.low_flux_steps: Dict[frozenset, int] = {}

        self.next_id: int = 1
        self.step_count: int = 0
        self.total_pruned: int = 0
        self.total_recycled: float = 0.0

        self._capability = ModelCapability(
            model_id="MycoCognition-2",
            tier="micro",
            metabolic_cost=0.06,
            max_context=8192,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def state_bytes(self) -> int:
        return self._state_bytes

    def _live_edges(self) -> List[Tuple[int, int]]:
        live = {a.agent_id for a in self.agents}
        edges: List[Tuple[int, int]] = []
        for cid, pid in self.tree.items():
            if pid is not None and cid in live and pid in live:
                edges.append((pid, cid))
        for key in sorted(self.cross_edges, key=lambda s: tuple(sorted(s))):
            if len(key) == 2:
                u, v = sorted(key)
                if u in live and v in live:
                    edges.append((u, v))
        return edges

    def _compute_net_inflow(self) -> Dict[int, float]:
        live = {a.agent_id: a for a in self.agents}
        net = {aid: 0.0 for aid in live}
        for u, v in self._live_edges():
            w = self.conductance.get(frozenset((u, v)), 1.0)
            delta = _clamp(w * 0.20 * (live[u].energy - live[v].energy), -0.30, 0.30)
            net[v] += delta
            net[u] -= delta
        return net

    def _try_branch(self, parent: SekrstHyphalTip) -> Optional[SekrstHyphalTip]:
        if not parent.surplus or len(self.agents) >= self.max_population:
            return None
        # Exclude straight-ahead slot (index 2)
        best_slot = max((0, 1, 3, 4), key=lambda k: parent.directional_bias[k])
        if parent.directional_bias[best_slot] < self.bias_threshold:
            return None
        if self.rng.random() >= self.branch_prob:
            return None

        child_heading = parent.heading + SENSOR_ANGLES[best_slot]
        child = SekrstHyphalTip(
            agent_id=self.next_id,
            parent_id=parent.agent_id,
            generation=parent.generation + 1,
            x=parent.x,
            y=parent.y,
            heading=child_heading,
            base_speed=parent.base_speed,
            speed=parent.base_speed,
            noise=parent.noise,
            consumption_rate=parent.consumption_rate,
            energy=0.32,
            integrity=1.0,
        )
        # Transgenerational inheritance of body-frame directional bias + stress priming
        child.directional_bias = [
            _clamp(b + self.rng.gauss(0.0, 0.06), -1.0, 1.0)
            for b in parent.directional_bias
        ]
        child.directional_bias[best_slot] = _clamp(child.directional_bias[best_slot] + 0.10, -1.0, 1.0)
        child.stress_priming = parent.stress_priming * 0.55

        parent.energy = max(0.0, parent.energy - 0.30)
        self.tree[child.agent_id] = parent.agent_id
        self.next_id += 1
        return child

    def _form_anastomoses(self) -> None:
        live_ids = {a.agent_id for a in self.agents}
        self.cross_edges = {k for k in self.cross_edges if len(k) == 2 and all(i in live_ids for i in k)}
        if self.anastomosis_radius <= 0.0 or len(self.agents) < 3:
            return
        tree_keys = {frozenset((p, c)) for c, p in self.tree.items() if p is not None}
        # Mean incident conductance per agent
        inc: Dict[int, List[float]] = {}
        for k, w in self.conductance.items():
            for aid in k:
                inc.setdefault(aid, []).append(w)
        avg_w = {aid: sum(vs) / len(vs) for aid, vs in inc.items()}

        n = len(self.agents)
        r2 = self.anastomosis_radius * self.anastomosis_radius
        for i in range(n):
            ai = self.agents[i]
            for j in range(i + 1, n):
                aj = self.agents[j]
                key = frozenset((ai.agent_id, aj.agent_id))
                if key in tree_keys or key in self.cross_edges:
                    continue
                dx = ai.x - aj.x
                dy = ai.y - aj.y
                if dx * dx + dy * dy < r2:
                    self.cross_edges.add(key)
                    wu = avg_w.get(ai.agent_id, 0.0)
                    wv = avg_w.get(aj.agent_id, 0.0)
                    init_w = min(wu, wv) if (wu > 0.0 and wv > 0.0) else 1.0
                    self.conductance[key] = _clamp(init_w, 0.1, 5.0)

    def _transport_and_prune(self) -> None:
        live = {a.agent_id: a for a in self.agents}
        if len(live) < 2:
            return
        e_old = {aid: a.energy for aid, a in live.items()}
        edges = self._live_edges()
        transfers: List[Tuple[int, int, float]] = []
        fluxes: Dict[frozenset, float] = {}

        for u, v in edges:
            key = frozenset((u, v))
            w = self.conductance.get(key, 1.0)
            delta = _clamp(w * 0.20 * (e_old[u] - e_old[v]), -0.30, 0.30)
            if delta != 0.0:
                transfers.append((u, v, delta))
            fluxes[key] = abs(delta)

        # Outflow cap
        outflow: Dict[int, float] = {}
        for u, v, d in transfers:
            if d > 0:
                outflow[u] = outflow.get(u, 0.0) + d
            else:
                outflow[v] = outflow.get(v, 0.0) - d
        scale = {aid: (e_old[aid] / out if out > e_old[aid] else 1.0) for aid, out in outflow.items()}

        for u, v, d in transfers:
            if d > 0:
                sent = d * scale.get(u, 1.0)
                live[u].energy -= sent
                live[v].energy += sent * 0.98
            else:
                sent = (-d) * scale.get(v, 1.0)
                live[v].energy -= sent
                live[u].energy += sent * 0.98
        for a in live.values():
            a.energy = _clamp(a.energy, 0.0, 1.0)

        # Non-material stress signalling across edges
        stressed = {aid for aid, a in live.items() if a.energy < a.effective_band_low()}
        for u, v in edges:
            if u in stressed and v not in stressed:
                live[v].stress_priming = min(1.0, live[v].stress_priming + 0.04)
            elif v in stressed and u not in stressed:
                live[u].stress_priming = min(1.0, live[u].stress_priming + 0.04)

        # Adaptive conductance + low-flux cross-edge pruning & energy recycling
        live_keys = {frozenset(e) for e in edges}
        for key in list(self.low_flux_steps.keys()):
            if key not in live_keys:
                self.low_flux_steps.pop(key, None)

        to_prune: List[frozenset] = []
        for u, v in edges:
            key = frozenset((u, v))
            is_new = key not in self.conductance
            w = 1.0 if is_new else self.conductance[key]
            flx = fluxes.get(key, 0.0)
            if flx > 0.01:
                w = _clamp(w + 0.45 * flx, 0.1, 5.0)
                if key in self.cross_edges:
                    self.low_flux_steps.pop(key, None)
            else:
                if not is_new:
                    w = _clamp(w - 0.02, 0.1, 5.0)
                if key in self.cross_edges:
                    cnt = self.low_flux_steps.get(key, 0) + 1
                    self.low_flux_steps[key] = cnt
                    if cnt >= self.prune_patience:
                        to_prune.append(key)
            self.conductance[key] = w

        for key in to_prune:
            w = self.conductance.pop(key, 0.0)
            self.cross_edges.discard(key)
            self.low_flux_steps.pop(key, None)
            self.total_pruned += 1
            self.total_recycled += w
            # Recycle pruned conductance back into incident agent energy
            for aid in key:
                if aid in live:
                    live[aid].energy = min(1.0, live[aid].energy + w * 0.5)

        self.conductance = {k: v for k, v in self.conductance.items() if all(i in live for i in k)}

    def step_colony(self, field: StdlibNutrientField) -> None:
        self.step_count += 1
        net_inflow = self._compute_net_inflow()
        new_children: List[SekrstHyphalTip] = []
        for a in list(self.agents):
            a.step_tip(field, self.rng, net_inflow=net_inflow.get(a.agent_id, 0.0), spitzen_mode=self.spitzen_mode)
            if a.dead:
                self.agents.remove(a)
                self.dead_agents.append(a)
                continue
            ch = self._try_branch(a)
            if ch is not None:
                new_children.append(ch)
        for ch in new_children:
            if len(self.agents) < self.max_population:
                self.agents.append(ch)
        if self.step_count % 3 == 0:
            self._form_anastomoses()
        self._transport_and_prune()

    def alpha_coefficient(self) -> float:
        live = {a.agent_id for a in self.agents}
        v = len(live)
        if v < 3:
            return 0.0
        e = len(self._live_edges())
        max_loops = 2 * v - 5
        return max(0.0, (e - v + 1) / max_loops) if max_loops > 0 else 0.0

    def apply_clustered_damage(self, fraction: float = 0.35) -> Tuple[Tuple[float, float], float, int]:
        """Kill a contiguous spatial cluster of `fraction` of live agents; return (center, radius, killed)."""
        n = len(self.agents)
        if n == 0:
            return (50.0, 50.0), 0.0, 0
        k = min(n, max(1, int(round(fraction * n))))
        anchor = self.agents[self.rng.randrange(n)]
        ranked = sorted(self.agents, key=lambda a: (a.x - anchor.x) ** 2 + (a.y - anchor.y) ** 2)
        victims = ranked[:k]
        cx = sum(v.x for v in victims) / k
        cy = sum(v.y for v in victims) / k
        rad = max(6.0, max(math.hypot(v.x - cx, v.y - cy) for v in victims))
        vids = {v.agent_id for v in victims}
        for v in victims:
            v.integrity = 0.0
            v.dead = True
            self.dead_agents.append(v)
        self.agents = [a for a in self.agents if a.agent_id not in vids]
        return (cx, cy), rad, k

    def teleport_centroid(self, new_x: float, new_y: float) -> None:
        if not self.agents:
            return
        cx = sum(a.x for a in self.agents) / len(self.agents)
        cy = sum(a.y for a in self.agents) / len(self.agents)
        dx = new_x - cx
        dy = new_y - cy
        for a in self.agents:
            a.x = _clamp(a.x + dx, 2.0, 98.0)
            a.y = _clamp(a.y + dy, 2.0, 98.0)
            a.trace = [(a.x, a.y)]

    def reset_non_structural_memory(self) -> None:
        """Wipe directional_bias, stress_priming, and Spitzenkörper momentum while keeping structure."""
        for a in self.agents:
            a.directional_bias = [0.0] * 5
            a.stress_priming = 0.0
            a.momentum = None

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        return ModelOutput(
            payload=(
                f"MYCOCOGNITION2[pop={len(self.agents)}|alpha={self.alpha_coefficient():.3f}|"
                f"pruned={self.total_pruned}|recycled={self.total_recycled:.2f}]"
            ),
            confidence=0.92,
            latency_ms=0.15,
            metadata={
                "population": len(self.agents),
                "alpha": round(self.alpha_coefficient(), 4),
                "total_pruned": self.total_pruned,
                "total_recycled": round(self.total_recycled, 4),
            },
        )


def build_glion_mycocognition2(**kwargs: Any) -> GlionShell:
    shell = GlionShell(SekrstMycoCognitionColony(**kwargs))
    shell.canonical_name = "Glion[MycoCognition-2]"
    return shell


__all__ = [
    "SENSOR_ANGLES",
    "angle_diff",
    "StdlibNutrientField",
    "SekrstHyphalTip",
    "SekrstMycoCognitionColony",
    "build_glion_mycocognition2",
]
