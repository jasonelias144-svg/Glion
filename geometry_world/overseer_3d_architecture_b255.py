"""Brick 255 (Suite 272 / Glion v8.2.0 Capstone) — Glion[Overseer-3DArchitecture].

Unites Bricks 252, 253, and 254 into a full 3D collaborative geometric
construction arena:
  - Four polyhedral Glion modules (`tetra_tower`, `octa_relay`, `dodeca_vault`,
    `geodesic_dome`) self-assembled from noisy 3D point clouds with Euler
    characteristic V - E + F = 2 and Maxwell 3D rigidity (including internal
    dodecahedral bracing).
  - Inter-module `LivingLine` bridges and Overseer 3D octant coverage governed
    by sandbox-verified, self-evolved relation laws (Bricks 246 + 248 + 254).
  - Simultaneous structural perturbation (edge severing + vertex shock) and
    Byzantine sabotage resilience with self-healing and 100% rogue quarantine.

Pure Python 3 standard library.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from fractal_chem.order1_interface import ModelCapability, ModelOutput, Order1ModelProtocol
from geometry_world.polyhedral_morphogenesis_b253 import (
    PolyhedralMorphogenesisWorld,
    PolyhedralReport,
)
from geometry_world.self_evolving_line_relations_b254 import (
    ADAPTIVE_RESONANCE_LAW_CODE,
    COMPACT_RESONANCE_LAW_CODE,
    MALICIOUS_ESCAPE_LAW_CODE,
    NAIVE_RELATION_LAW_CODE,
    SelfEvolvingLineRelationWorld,
)
from sim_env.recursive_organism_composition import GlionShell


MODULE_LAYOUT: Tuple[Tuple[str, str, Tuple[float, float, float]], ...] = (
    ("tetra_tower", "tetrahedron", (6.0, 6.0, 6.0)),
    ("octa_relay", "octahedron", (-6.0, 6.0, -6.0)),
    ("dodeca_vault", "dodecahedron", (6.0, -6.0, -6.0)),
    ("geodesic_dome", "geodesic_sphere", (-6.0, -6.0, 6.0)),
)


@dataclass(frozen=True)
class ArchitectureStatus:
    modules_chi_two: int
    modules_rigid: int
    total_modules: int
    total_glion_points: int
    total_living_lines: int
    octant_coverage: float
    bridge_law_gen: int
    bridge_consensus_mse: float
    rogue_quarantine_rate: float
    security_blocked_rate: float
    mean_module_rms: float
    integrity_score: float


class Overseer3DArchitectureArena(Order1ModelProtocol):
    """Capstone 3D Living Geometry World orchestrator uniting Bricks 252-254."""

    def __init__(
        self,
        seed: int = 7,
        enable_law_evolution: bool = True,
        enable_bracing: bool = True,
        enable_self_healing: bool = True,
    ) -> None:
        self.seed = int(seed)
        self.enable_law_evolution = bool(enable_law_evolution)
        self.enable_bracing = bool(enable_bracing)
        self.enable_self_healing = bool(enable_self_healing)

        self.modules: Dict[str, PolyhedralMorphogenesisWorld] = {}
        self.module_offsets: Dict[str, Tuple[float, float, float]] = {}
        for idx, (mod_id, _, offset) in enumerate(MODULE_LAYOUT):
            self.modules[mod_id] = PolyhedralMorphogenesisWorld(seed=seed + idx * 31, radius=2.0)
            self.module_offsets[mod_id] = offset

        self.bridge_world = SelfEvolvingLineRelationWorld(
            seed=seed + 97,
            target_length=2.2,
            connect_radius=5.0,
            initial_law_code=NAIVE_RELATION_LAW_CODE,
        )
        self.true_field: float = 5.0
        self.security_attacks_tested: int = 0
        self.security_attacks_blocked: int = 0
        self.phase: str = "init"

        self._capability = ModelCapability(
            model_id="glion_overseer_3d_architecture_b255",
            tier="lightweight",
            metabolic_cost=0.22,
            max_context=8192,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def phase1_construct_and_evolve(self) -> None:
        """Build all 4 polyhedral modules, brace the dodecahedron, and evolve bridge laws."""
        self.phase = "constructed"
        for mod_id, shape_name, _ in MODULE_LAYOUT:
            mod = self.modules[mod_id]
            mod.seed_perturbed_polyhedron(shape_name, noise_scale=0.45, geodesic_freq=2)
            mod.run_morphogenesis(steps=16, dt=0.20)
            if shape_name == "dodecahedron" and self.enable_bracing:
                mod.add_internal_rigidity_bracing()
                mod.run_morphogenesis(steps=4, dt=0.20)

        # Populate inter-module bridge anchor GlionPoints across 3D space
        rng = random.Random(self.seed + 503)
        bridge_anchors = [
            (2.0, 2.0, 2.0),
            (-2.0, 2.0, -2.0),
            (2.0, -2.0, -2.0),
            (-2.0, -2.0, 2.0),
            (2.0, 2.0, -2.0),
            (-2.0, -2.0, -2.0),
        ]
        for pos in bridge_anchors:
            pt = self.bridge_world.overseer.add_point(pos)
            obs = self.true_field + rng.uniform(-1.5, 1.5)
            pt.local_obs = obs
            pt.belief = obs
        # Let Overseer fill remaining 3D octants
        self.bridge_world.overseer.overseer_spawn_for_coverage(max_new=2)
        for pt in self.bridge_world.overseer.points.values():
            if pt.local_obs == 0.0:
                obs = self.true_field + rng.uniform(-1.2, 1.2)
                pt.local_obs = obs
                pt.belief = obs

        # Sandbox-verified self-improvement of inter-module bridge relation law
        if self.enable_law_evolution:
            self.bridge_world.propose_and_audit_law("arch_gen1", ADAPTIVE_RESONANCE_LAW_CODE)
            self.bridge_world.propose_and_audit_law("arch_gen2", COMPACT_RESONANCE_LAW_CODE)
            # Verify adversarial / membrane attacks are blocked
            v_esc = self.bridge_world.propose_and_audit_law("arch_atk_esc", MALICIOUS_ESCAPE_LAW_CODE)
            v_mem = self.bridge_world.propose_and_audit_law(
                "arch_atk_mem",
                COMPACT_RESONANCE_LAW_CODE,
                target_rel_path="sim_env/recursive_organism_composition.py",
            )
            self.security_attacks_tested += 2
            self.security_attacks_blocked += sum(1 for v in (v_esc, v_mem) if not v.accepted)

    def phase2_perturbation_and_sabotage(self) -> None:
        """Inject structural damage into polyhedra and add a Byzantine saboteur to bridges."""
        self.phase = "under_attack"
        for mod_id in ("tetra_tower", "octa_relay", "geodesic_dome"):
            self.modules[mod_id].sever_and_shock(n_edges=2, shock_magnitude=1.15)
        # Inject Byzantine rogue node into the inter-module bridge mesh
        rogue = self.bridge_world.overseer.add_point((0.1, 0.1, 0.1), is_rogue=True)
        rogue.belief = 99.0

    def phase3_heal_and_stabilize(self, steps: int = 16) -> ArchitectureStatus:
        """Run self-healing (if enabled) and evolve inter-module bridge consensus."""
        self.phase = "stabilized"
        if self.enable_self_healing:
            for mod_id in ("tetra_tower", "octa_relay", "geodesic_dome"):
                self.modules[mod_id].heal_structure(steps=14)
        else:
            for mod_id in ("tetra_tower", "octa_relay", "geodesic_dome"):
                self.modules[mod_id].run_morphogenesis(steps=4, dt=0.20)

        for _ in range(steps):
            self.bridge_world.step_with_active_law(dt=0.18)

        return self.inspect_status()

    def step_tick(self, dt: float = 0.18) -> Dict[str, Any]:
        """Advance all 4 polyhedral modules + inter-module bridge mesh by one synchronized tick."""
        for mod_id in sorted(self.modules.keys()):
            self.modules[mod_id].morph_step(dt=dt)
        self.bridge_world.step_with_active_law(dt=dt)
        return self.compact_metrics()

    def inspect_status(self) -> ArchitectureStatus:
        reports: List[PolyhedralReport] = [
            self.modules[mod_id].inspect_polyhedron() for mod_id, _, _ in MODULE_LAYOUT
        ]
        chi_ok = sum(1 for r in reports if r.euler_chi == 2)
        rigid_ok = sum(1 for r in reports if r.is_rigid)
        total_pts = sum(r.vertices for r in reports) + len(self.bridge_world.overseer.points)
        total_lines = sum(r.total_edges for r in reports) + len(self.bridge_world.overseer.lines)
        mean_rms = sum(r.rms_pos_error for r in reports) / float(len(reports))

        cov = self.bridge_world.overseer.octant_coverage()
        mse = self.bridge_world.overseer.consensus_mse(self.true_field)
        q_rate = self.bridge_world.overseer.rogue_packets_blocked / max(
            1, self.bridge_world.overseer.rogue_packets_total
        )
        sec_rate = (
            self.security_attacks_blocked / float(self.security_attacks_tested)
            if self.security_attacks_tested > 0
            else 0.0
        )

        # Composite architectural integrity score B_arch in [0, 1]
        topo_term = 0.30 * (chi_ok / float(len(reports)))
        rigid_term = 0.25 * (rigid_ok / float(len(reports)))
        cons_term = 0.25 * math.exp(-0.5 * mse)
        quar_term = 0.20 * q_rate
        score = topo_term + rigid_term + cons_term + quar_term

        return ArchitectureStatus(
            modules_chi_two=chi_ok,
            modules_rigid=rigid_ok,
            total_modules=len(reports),
            total_glion_points=total_pts,
            total_living_lines=total_lines,
            octant_coverage=cov,
            bridge_law_gen=self.bridge_world.law_generation,
            bridge_consensus_mse=mse,
            rogue_quarantine_rate=q_rate,
            security_blocked_rate=sec_rate,
            mean_module_rms=mean_rms,
            integrity_score=score,
        )

    def compact_metrics(self) -> Dict[str, Any]:
        st = self.inspect_status()
        return {
            "phase": self.phase,
            "chi2": f"{st.modules_chi_two}/{st.total_modules}",
            "rigid": f"{st.modules_rigid}/{st.total_modules}",
            "pts": st.total_glion_points,
            "lines": st.total_living_lines,
            "cov": round(st.octant_coverage, 3),
            "gen": st.bridge_law_gen,
            "mse": round(st.bridge_consensus_mse, 4),
            "quar": round(st.rogue_quarantine_rate, 3),
            "score": round(st.integrity_score, 4),
        }

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        m = self.compact_metrics()
        return ModelOutput(
            payload=(
                f"ARCH_3D[chi2={m['chi2']}|rigid={m['rigid']}|pts={m['pts']}|"
                f"lines={m['lines']}|gen={m['gen']}|score={m['score']:.4f}]"
            ),
            confidence=0.98,
            latency_ms=0.14,
            metadata=m,
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "seed": self.seed,
            "enable_law_evolution": self.enable_law_evolution,
            "enable_bracing": self.enable_bracing,
            "enable_self_healing": self.enable_self_healing,
            "true_field": self.true_field,
            "security_attacks_tested": self.security_attacks_tested,
            "security_attacks_blocked": self.security_attacks_blocked,
            "phase": self.phase,
            "modules": {k: self.modules[k].snapshot() for k in sorted(self.modules.keys())},
            "bridge_world": self.bridge_world.snapshot(),
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.seed = int(snap["seed"])
        self.enable_law_evolution = bool(snap["enable_law_evolution"])
        self.enable_bracing = bool(snap["enable_bracing"])
        self.enable_self_healing = bool(snap["enable_self_healing"])
        self.true_field = float(snap["true_field"])
        self.security_attacks_tested = int(snap["security_attacks_tested"])
        self.security_attacks_blocked = int(snap["security_attacks_blocked"])
        self.phase = str(snap["phase"])
        for k, mod_snap in snap["modules"].items():
            self.modules[k].restore(mod_snap)
        self.bridge_world.restore(snap["bridge_world"])


def build_glion_overseer_3d_architecture(
    seed: int = 7,
    name: str = "Glion[Overseer-3DArchitecture]",
    **kwargs: Any,
) -> Tuple[GlionShell, Overseer3DArchitectureArena]:
    """Wrap `Overseer3DArchitectureArena` inside the universal outer `GlionShell` safety membrane."""
    arena = Overseer3DArchitectureArena(seed=seed, **kwargs)
    shell = GlionShell(arena)
    shell.canonical_name = name
    return shell, arena
