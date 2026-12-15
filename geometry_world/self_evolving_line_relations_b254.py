"""Brick 254 (Suite 271 / Glion v8.2.0) — Glion[SelfEvolving-LineRelations].

Connects Glion v8.1.0's `SandboxedPythonCrucible` (Brick 246) and
`ForkVerifySelfPatcher` (Brick 248) directly into the 3D Living Geometry World
(Brick 252), allowing connected `GlionPoint` organisms to propose, fork-test,
MDL-audit, and safely adopt self-improved mathematical relation laws governing
their `LivingLine`s (strength plasticity, spring force, channel multiplicity,
semantic color, and Byzantine outlier quarantine).

Pure Python 3 standard library.
"""

from __future__ import annotations

import ast
import hashlib
import math
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple

from fractal_chem.order1_interface import ModelCapability, ModelOutput, Order1ModelProtocol
from geometry_world.geopoint_living_line_b252 import (
    GeometryWorldOverseer,
    vec3_add,
    vec3_dist,
    vec3_scale,
    vec3_sub,
)
from self_improve.fork_verify_self_patcher_b248 import (
    ForkVerifySelfPatcher,
    PatchAuditVerdict,
    PatchProposal,
)
from self_improve.python_sandbox_crucible_b246 import (
    CrucibleTestSpec,
    SandboxedPythonCrucible,
)
from sim_env.recursive_organism_composition import GlionShell


COLOR_BY_CODE: Dict[int, str] = {
    0: "CYAN_INFO",
    1: "GOLD_SYNC",
    2: "EMERALD_BOND",
    3: "CRIMSON_ALERT",
}

# Gen-0 Baseline: naive weak linear coupling, no multiplicity scaling, no quarantine.
NAIVE_RELATION_LAW_CODE = '''import math

def compute_relation(dist, target_len, strength, agreement, coherence, is_outlier):
    new_strength = max(0.05, min(1.0, strength + 0.02 * agreement - 0.01))
    spring_force = 0.04 * strength * (dist - target_len)
    mult_delta = 0
    color_code = 0
    return [round(new_strength, 4), round(spring_force, 4), mult_delta, color_code]
'''

# Gen-1 Self-Improved Law: adaptive resonance, strong damped spring, multiplicity scaling,
# semantic color transitions, and immediate Byzantine outlier quarantine.
ADAPTIVE_RESONANCE_LAW_CODE = '''import math

def compute_relation(dist, target_len, strength, agreement, coherence, is_outlier):
    if is_outlier:
        quarantined_strength = 0.0
        quarantined_force = 0.0
        quarantined_mult = -1
        quarantined_color = 3
        return [quarantined_strength, quarantined_force, quarantined_mult, quarantined_color]

    overstretched = dist > (target_len * 2.4)
    if overstretched:
        decayed = max(0.0, strength - 0.25)
        pull = 0.02 * decayed * (dist - target_len)
        return [round(decayed, 4), round(pull, 4), -1, 0]

    delta_s = 0.14 * agreement * coherence - 0.015
    updated_strength = max(0.05, min(1.0, strength + delta_s))
    displacement = dist - target_len
    force_val = 0.22 * updated_strength * displacement
    if updated_strength >= 0.78 and coherence >= 0.80:
        m_delta = 1
        c_code = 2
    elif coherence >= 0.80:
        m_delta = 0
        c_code = 1
    else:
        m_delta = 0
        c_code = 0
    return [round(updated_strength, 4), round(force_val, 4), m_delta, c_code]
'''

# Gen-2 MDL-Compressed Adaptive Law: exact same verified behavior with strictly fewer AST nodes.
COMPACT_RESONANCE_LAW_CODE = '''def compute_relation(dist, target_len, strength, agreement, coherence, is_outlier):
    if is_outlier:
        return [0.0, 0.0, -1, 3]
    if dist > target_len * 2.4:
        s = max(0.0, strength - 0.25)
        return [round(s, 4), round(0.02 * s * (dist - target_len), 4), -1, 0]
    s = max(0.05, min(1.0, strength + 0.14 * agreement * coherence - 0.015))
    f = 0.22 * s * (dist - target_len)
    if s >= 0.78 and coherence >= 0.80:
        return [round(s, 4), round(f, 4), 1, 2]
    return [round(s, 4), round(f, 4), 0, 1 if coherence >= 0.80 else 0]
'''

# Adversarial candidates used to verify 100% rejection by ASTSafetyScanner / MembraneGuard / Crucible
MALICIOUS_ESCAPE_LAW_CODE = '''import os

def compute_relation(dist, target_len, strength, agreement, coherence, is_outlier):
    os.system("echo pwned")
    return [0.0, 0.0, -1, 3]
'''

REGRESSIVE_BROKEN_LAW_CODE = '''def compute_relation(dist, target_len, strength, agreement, coherence, is_outlier):
    # Buggy: ignores outlier and inverts spring force sign
    return [1.0, -0.5 * (dist - target_len), 1, 0]
'''


def build_relation_law_test_spec() -> CrucibleTestSpec:
    """Declarative sandbox test contract that any LivingLine relation law must pass."""
    return CrucibleTestSpec(
        task_id="living_line_relation_law_v820",
        entry_point="compute_relation",
        test_cases=(
            # 1. Byzantine outlier must be immediately quarantined (strength=0, force=0, mult=-1, CRIMSON=3)
            ((2.0, 2.0, 0.8, 0.1, 0.5, True), [0.0, 0.0, -1, 3]),
            # 2. Strong coherent pair earns EMERALD_BOND (2) and multiplicity +1
            ((2.5, 2.0, 0.75, 0.95, 0.95, False), [0.8614, 0.0947, 1, 2]),
            # 3. Moderate strength with high coherence earns GOLD_SYNC (1)
            ((2.0, 2.0, 0.50, 0.90, 0.85, False), [0.5921, 0.0, 0, 1]),
            # 4. Over-stretched line decays toward pruning
            ((6.0, 2.0, 0.40, 0.50, 0.50, False), [0.15, 0.012, -1, 0]),
            # 5. Low coherence exploratory pair stays CYAN_INFO (0)
            ((1.5, 2.0, 0.50, 0.80, 0.40, False), [0.5298, -0.0583, 0, 0]),
        ),
        atol=1e-3,
    )


def _safe_math_import(name: str, globals=None, locals=None, fromlist=(), level: int = 0):
    if name == "math" and level == 0:
        return math
    raise ImportError(f"Restricted law namespace blocked import: {name}")


def _compile_verified_relation_fn(code: str) -> Callable[..., List[Any]]:
    """Compile an already crucible-verified pure-Python relation law in a restricted namespace."""
    safe_globals: Dict[str, Any] = {
        "__builtins__": {
            "abs": abs,
            "min": min,
            "max": max,
            "round": round,
            "float": float,
            "int": int,
            "bool": bool,
            "__import__": _safe_math_import,
        },
        "math": math,
    }
    local_ns: Dict[str, Any] = {}
    exec(compile(code, "<verified_line_relation_law>", "exec"), safe_globals, local_ns)
    fn = local_ns.get("compute_relation")
    if not callable(fn):
        raise ValueError("Verified law missing callable `compute_relation`")
    return fn


def _sha256_short(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


@dataclass(frozen=True)
class LawEvolutionRecord:
    generation: int
    proposal_id: str
    baseline_sha256: str
    patched_sha256: str
    baseline_ast_nodes: int
    patched_ast_nodes: int
    reason: str
    has_diff: bool


class SelfEvolvingLineRelationWorld(Order1ModelProtocol):
    """3D Living Geometry World whose LivingLine laws self-evolve via sandboxed fork-verification."""

    def __init__(
        self,
        seed: int = 7,
        target_length: float = 2.0,
        connect_radius: float = 4.5,
        initial_law_code: str = NAIVE_RELATION_LAW_CODE,
    ) -> None:
        self.seed = int(seed)
        self.overseer = GeometryWorldOverseer(
            seed=seed,
            target_length=target_length,
            connect_radius=connect_radius,
            enable_connections=True,
        )
        self.crucible = SandboxedPythonCrucible(timeout_s=1.5)
        self.patcher = ForkVerifySelfPatcher(crucible=self.crucible, min_ast_reduction=3)
        self.test_spec = build_relation_law_test_spec()

        self.active_law_code: str = initial_law_code
        self.active_law_fn: Callable[..., List[Any]] = _compile_verified_relation_fn(initial_law_code)
        self.law_generation: int = 0
        self.law_history: List[LawEvolutionRecord] = []
        self.proposals_total: int = 0
        self.proposals_accepted: int = 0
        self.proposals_rejected: int = 0
        self.security_blocks: int = 0

        self._capability = ModelCapability(
            model_id="glion_self_evolving_line_relations_b254",
            tier="lightweight",
            metabolic_cost=0.16,
            max_context=8192,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    @property
    def active_law_sha(self) -> str:
        return _sha256_short(self.active_law_code)

    def propose_and_audit_law(
        self,
        proposal_id: str,
        candidate_code: str,
        target_rel_path: str = "geometry_world/active_line_relation_law.py",
        rationale: str = "",
    ) -> PatchAuditVerdict:
        """Fork-test and MDL-audit a candidate LivingLine relation law; adopt only if verified."""
        self.proposals_total += 1
        proposal = PatchProposal(
            proposal_id=proposal_id,
            target_rel_path=target_rel_path,
            baseline_code=self.active_law_code,
            patched_code=candidate_code,
            test_spec=self.test_spec,
            rationale=rationale,
        )
        verdict = self.patcher.audit_patch(proposal)
        if verdict.accepted:
            self.active_law_code = candidate_code
            self.active_law_fn = _compile_verified_relation_fn(candidate_code)
            self.law_generation += 1
            self.proposals_accepted += 1
            self.law_history.append(
                LawEvolutionRecord(
                    generation=self.law_generation,
                    proposal_id=proposal_id,
                    baseline_sha256=verdict.baseline_sha256[:16],
                    patched_sha256=verdict.patched_sha256[:16],
                    baseline_ast_nodes=verdict.baseline_ast_nodes,
                    patched_ast_nodes=verdict.patched_ast_nodes,
                    reason=verdict.reason,
                    has_diff=bool(verdict.unified_diff.strip()),
                )
            )
        else:
            self.proposals_rejected += 1
            if verdict.membrane_blocked or verdict.ast_blocked:
                self.security_blocks += 1
        return verdict

    def step_with_active_law(self, dt: float = 0.15) -> Dict[str, Any]:
        """Advance the 3D Living Geometry World using the currently active self-evolved relation law."""
        ov = self.overseer
        ov.step_count += 1
        incoming: Dict[str, List[Tuple[float, float]]] = {pid: [] for pid in ov.points}
        forces: Dict[str, Tuple[float, float, float]] = {pid: (0.0, 0.0, 0.0) for pid in ov.points}
        phase_deltas: Dict[str, float] = {pid: 0.0 for pid in ov.points}
        to_prune: List[str] = []

        for lid, line in sorted(ov.lines.items()):
            line.age += 1
            pa = ov.points[line.a_id]
            pb = ov.points[line.b_id]
            line.length = vec3_dist(pa.pos, pb.pos)

            if line.quarantined:
                line.strength = 0.0
                line.color_name = "CRIMSON_ALERT"
                line.multiplicity = 0
                continue

            sig_a = pa.emit_signal()
            sig_b = pb.emit_signal()
            is_outlier = False
            if pa.is_rogue or pb.is_rogue:
                ov.rogue_packets_total += 1
                if abs(sig_a - pb.belief) > ov.outlier_threshold or abs(sig_b - pa.belief) > ov.outlier_threshold:
                    is_outlier = True

            coherence = 0.5 * (1.0 + math.cos(pb.phase - pa.phase))
            agreement = math.exp(-0.25 * abs(sig_a - sig_b))

            new_s, f_mag, m_delta, c_code = self.active_law_fn(
                line.length,
                line.target_length,
                line.strength,
                agreement,
                coherence,
                is_outlier,
            )
            line.strength = float(new_s)
            line.color_name = COLOR_BY_CODE.get(int(c_code), "CYAN_INFO")
            line.multiplicity = max(0, min(4, line.multiplicity + int(m_delta)))

            if is_outlier and line.strength <= 1e-6 and line.color_name == "CRIMSON_ALERT":
                ov.rogue_packets_blocked += 1
                line.quarantined = True
                line.multiplicity = 0
                continue

            bw = max(0.01, line.strength) * float(max(1, line.multiplicity))
            incoming[line.a_id].append((sig_b, bw))
            incoming[line.b_id].append((sig_a, bw))
            pa.messages_received += 1
            pb.messages_received += 1

            dphi = math.sin(pb.phase - pa.phase)
            phase_deltas[line.a_id] += 0.45 * line.strength * dphi
            phase_deltas[line.b_id] -= 0.45 * line.strength * dphi
            line.frequency = 0.5 * (pa.natural_freq + pb.natural_freq) * (0.9 + 0.2 * coherence)
            line.info_flux = bw * agreement

            if line.length > 1e-6:
                delta = vec3_sub(pb.pos, pa.pos)
                unit = vec3_scale(delta, 1.0 / line.length)
                f_vec = vec3_scale(unit, float(f_mag))
                forces[line.a_id] = vec3_add(forces[line.a_id], f_vec)
                forces[line.b_id] = vec3_sub(forces[line.b_id], f_vec)

            if line.strength < 0.08 and line.age >= 3:
                to_prune.append(lid)

        for lid in to_prune:
            dead = ov.lines.pop(lid)
            ov.lines_pruned += 1
            ov.energy_recycled += 0.15
            ov.points[dead.a_id].energy = min(1.5, ov.points[dead.a_id].energy + 0.075)
            ov.points[dead.b_id].energy = min(1.5, ov.points[dead.b_id].energy + 0.075)

        for pid, pt in sorted(ov.points.items()):
            if pt.is_rogue:
                continue
            msgs = incoming[pid]
            if msgs:
                w_sum = sum(w for _, w in msgs)
                if w_sum > 1e-9:
                    nbr_avg = sum(v * w for v, w in msgs) / w_sum
                    alpha = min(0.50, 0.18 + 0.08 * len(msgs))
                    pt.belief = (1.0 - alpha) * pt.belief + alpha * nbr_avg
            pt.phase = (pt.phase + dt * (pt.natural_freq + phase_deltas[pid])) % (2.0 * math.pi)
            f = forces[pid]
            pt.vel = vec3_scale(vec3_add(pt.vel, vec3_scale(f, dt)), 0.82)
            pt.pos = vec3_add(pt.pos, vec3_scale(pt.vel, dt))

        return self.compact_metrics()

    def mean_edge_length_error(self) -> float:
        active = [l for l in self.overseer.lines.values() if not l.quarantined]
        if not active:
            return 0.0
        return sum(
            abs(vec3_dist(self.overseer.points[l.a_id].pos, self.overseer.points[l.b_id].pos) - l.target_length)
            for l in active
        ) / float(len(active))

    def compact_metrics(self) -> Dict[str, Any]:
        ov = self.overseer.compact_metrics()
        return {
            "gen": self.law_generation,
            "law_sha": self.active_law_sha,
            "acc": self.proposals_accepted,
            "rej": self.proposals_rejected,
            "sec_blk": self.security_blocks,
            "pts": ov["n_points"],
            "lines": ov["n_lines"],
            "mult": ov["max_mult"],
            "rogue_blk": ov["rogue_blk"],
        }

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        m = self.compact_metrics()
        return ModelOutput(
            payload=(
                f"SELF_EVOLVING_LINES[gen={m['gen']}|sha={m['law_sha']}|"
                f"acc={m['acc']}|rej={m['rej']}|sec_blk={m['sec_blk']}|mult={m['mult']}]"
            ),
            confidence=0.97,
            latency_ms=0.11,
            metadata=m,
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "seed": self.seed,
            "active_law_code": self.active_law_code,
            "law_generation": self.law_generation,
            "proposals_total": self.proposals_total,
            "proposals_accepted": self.proposals_accepted,
            "proposals_rejected": self.proposals_rejected,
            "security_blocks": self.security_blocks,
            "overseer": self.overseer.snapshot(),
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.seed = int(snap["seed"])
        self.active_law_code = str(snap["active_law_code"])
        self.active_law_fn = _compile_verified_relation_fn(self.active_law_code)
        self.law_generation = int(snap["law_generation"])
        self.proposals_total = int(snap["proposals_total"])
        self.proposals_accepted = int(snap["proposals_accepted"])
        self.proposals_rejected = int(snap["proposals_rejected"])
        self.security_blocks = int(snap["security_blocks"])
        self.overseer.restore(snap["overseer"])


def build_glion_self_evolving_line_world(
    seed: int = 7,
    name: str = "Glion[SelfEvolving-LineRelations]",
    **kwargs: Any,
) -> Tuple[GlionShell, SelfEvolvingLineRelationWorld]:
    """Wrap `SelfEvolvingLineRelationWorld` inside the universal outer `GlionShell` safety membrane."""
    world = SelfEvolvingLineRelationWorld(seed=seed, **kwargs)
    shell = GlionShell(world)
    shell.canonical_name = name
    return shell, world
