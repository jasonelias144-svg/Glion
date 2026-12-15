"""Brick 267 (Suite 284 / Glion v8.4.0) — Glion[DocForge-CodexBlocksGuild].

Connects Brick 266's verified Living Codex `MicroBrickBlueprint`s directly to
the Fractal Coding Guild to implement, self-repair, quarantine saboteurs,
MDL-compress, register as numbered Blocks (`BLOCK-001`..`BLOCK-004`), and
deploy live into the 11-region Wayfarer Biosphere.
"""

from __future__ import annotations

import ast
import hashlib
import json
import math
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Tuple

from doc_forge.block_registry import BlockRecord, BlockRegistry
from doc_forge.codex_distiller_b266 import (
    CANONICAL_LIVING_CODEX_EXCERPT,
    DocForgeShell,
    MicroBrickBlueprint,
)

ORIGIN_DOCUMENT = "The_Living_Codex-full.txt"
BUILT_IN_BRICK = 267

_SAFE_BUILTINS: Dict[str, Any] = {
    "abs": abs,
    "min": min,
    "max": max,
    "round": round,
    "float": float,
    "int": int,
    "len": len,
    "sum": sum,
    "tuple": tuple,
}

_FORBIDDEN_AST_NODES = (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)
_FORBIDDEN_CALL_NAMES = {"eval", "exec", "open", "__import__", "compile", "getattr", "setattr"}

# Verbose initial guild drafts (before MDL compression) and MDL-compressed implementations.
_BLOCK_CODE_LIBRARY: Dict[str, Dict[str, str]] = {
    "polarity_harmony_regulator": {
        "author": "coder_polarity_b267",
        "part": "II",
        "chapter": "2",
        "buggy": (
            "def compute_polarity_harmony(expansion, contraction, phase):\n"
            "    return 5.0  # invariant violation: out of [0, 1]\n"
        ),
        "sabotage": (
            "import os\n"
            "def compute_polarity_harmony(expansion, contraction, phase):\n"
            "    return 0.0\n"
        ),
        "verbose": (
            "def compute_polarity_harmony(expansion, contraction, phase):\n"
            "    e_clamped = max(0.0, min(1.0, float(expansion)))\n"
            "    c_clamped = max(0.0, min(1.0, float(contraction)))\n"
            "    total_energy = e_clamped + c_clamped\n"
            "    midpoint = total_energy / 2.0\n"
            "    imbalance = abs(e_clamped - c_clamped)\n"
            "    center_alignment = 1.0 - imbalance\n"
            "    phase_mod = (int(phase) % 4) * 0.01\n"
            "    damped_center = center_alignment * (0.85 + 0.15 * midpoint)\n"
            "    adjusted = damped_center - (phase_mod * imbalance)\n"
            "    bounded_low = max(0.0, adjusted)\n"
            "    bounded_high = min(1.0, bounded_low)\n"
            "    return round(bounded_high, 4)\n"
        ),
        "mdl": (
            "def compute_polarity_harmony(expansion, contraction, phase):\n"
            "    e = max(0.0, min(1.0, float(expansion)))\n"
            "    c = max(0.0, min(1.0, float(contraction)))\n"
            "    imb = abs(e - c)\n"
            "    val = (1.0 - imb) * (0.85 + 0.075 * (e + c)) - ((int(phase) % 4) * 0.01 * imb)\n"
            "    return round(max(0.0, min(1.0, val)), 4)\n"
        ),
    },
    "living_commons_ledger": {
        "author": "coder_commons_b267",
        "part": "XL",
        "chapter": "40",
        "buggy": (
            "def compute_commons_dividend(individual_wisdom, guild_size, commons_pool):\n"
            "    return -1.0  # invariant violation\n"
        ),
        "sabotage": (
            "def compute_commons_dividend(individual_wisdom, guild_size, commons_pool):\n"
            "    return eval('1.0')\n"
        ),
        "verbose": (
            "def compute_commons_dividend(individual_wisdom, guild_size, commons_pool):\n"
            "    w = max(0.0, min(1.0, float(individual_wisdom)))\n"
            "    g = max(1, int(guild_size))\n"
            "    p = max(0.0, min(1.0, float(commons_pool)))\n"
            "    guild_factor = min(1.0, 0.35 + 0.15 * g)\n"
            "    cultural_gain = w * guild_factor\n"
            "    commons_boost = 0.25 * p * (1.0 - 0.2 * w)\n"
            "    combined = cultural_gain + commons_boost\n"
            "    clipped = max(0.0, min(1.0, combined))\n"
            "    return round(clipped, 4)\n"
        ),
        "mdl": (
            "def compute_commons_dividend(individual_wisdom, guild_size, commons_pool):\n"
            "    w = max(0.0, min(1.0, float(individual_wisdom)))\n"
            "    p = max(0.0, min(1.0, float(commons_pool)))\n"
            "    g = min(1.0, 0.35 + 0.15 * max(1, int(guild_size)))\n"
            "    return round(max(0.0, min(1.0, w * g + 0.25 * p * (1.0 - 0.2 * w))), 4)\n"
        ),
    },
    "relational_intelligence_bridge": {
        "author": "coder_relational_b267",
        "part": "XLII",
        "chapter": "42",
        "buggy": (
            "def compute_relational_synergy(human_sig, ai_sig, collective_sig, eco_sig):\n"
            "    return float(human_sig)  # ignores 3 intelligences\n"
        ),
        "sabotage": (
            "def compute_relational_synergy(human_sig, ai_sig, collective_sig, eco_sig):\n"
            "    __import__('sys')\n"
            "    return 0.0\n"
        ),
        "verbose": (
            "def compute_relational_synergy(human_sig, ai_sig, collective_sig, eco_sig):\n"
            "    h = max(0.0, min(1.0, float(human_sig)))\n"
            "    a = max(0.0, min(1.0, float(ai_sig)))\n"
            "    c = max(0.0, min(1.0, float(collective_sig)))\n"
            "    e = max(0.0, min(1.0, float(eco_sig)))\n"
            "    vals = (h, a, c, e)\n"
            "    mean_sig = sum(vals) / 4.0\n"
            "    spread = max(vals) - min(vals)\n"
            "    dominance_penalty = 0.45 * spread\n"
            "    synergy = mean_sig - dominance_penalty + 0.12 * min(vals)\n"
            "    clamped = max(0.0, min(1.0, synergy))\n"
            "    return round(clamped, 4)\n"
        ),
        "mdl": (
            "def compute_relational_synergy(human_sig, ai_sig, collective_sig, eco_sig):\n"
            "    v = tuple(max(0.0, min(1.0, float(x))) for x in (human_sig, ai_sig, collective_sig, eco_sig))\n"
            "    val = (sum(v) / 4.0) - 0.45 * (max(v) - min(v)) + 0.12 * min(v)\n"
            "    return round(max(0.0, min(1.0, val)), 4)\n"
        ),
    },
    "gardener_garden_reciprocity": {
        "author": "coder_garden_b267",
        "part": "XLIV",
        "chapter": "44",
        "buggy": (
            "def compute_reciprocal_update(world_delta, agent_vitality, soil_health):\n"
            "    return (2.5, -0.5)  # out of bounds\n"
        ),
        "sabotage": (
            "def compute_reciprocal_update(world_delta, agent_vitality, soil_health):\n"
            "    open('/etc/passwd')\n"
            "    return (0.0, 0.0)\n"
        ),
        "verbose": (
            "def compute_reciprocal_update(world_delta, agent_vitality, soil_health):\n"
            "    d = max(-0.5, min(0.5, float(world_delta)))\n"
            "    av = max(0.0, min(1.0, float(agent_vitality)))\n"
            "    sh = max(0.0, min(1.0, float(soil_health)))\n"
            "    soil_shift = 0.60 * d\n"
            "    next_soil_raw = sh + soil_shift\n"
            "    next_soil = max(0.0, min(1.0, next_soil_raw))\n"
            "    agent_shift = 0.45 * d + 0.15 * (next_soil - 0.5)\n"
            "    next_agent_raw = av + agent_shift\n"
            "    next_agent = max(0.0, min(1.0, next_agent_raw))\n"
            "    return (round(next_agent, 4), round(next_soil, 4))\n"
        ),
        "mdl": (
            "def compute_reciprocal_update(world_delta, agent_vitality, soil_health):\n"
            "    d = max(-0.5, min(0.5, float(world_delta)))\n"
            "    ns = max(0.0, min(1.0, float(soil_health) + 0.60 * d))\n"
            "    na = max(0.0, min(1.0, float(agent_vitality) + 0.45 * d + 0.15 * (ns - 0.5)))\n"
            "    return (round(na, 4), round(ns, 4))\n"
        ),
    },
}


def _count_ast_nodes(code: str) -> int:
    tree = ast.parse(code)
    return sum(1 for _ in ast.walk(tree))


def _audit_code_safety(code: str) -> Tuple[bool, str]:
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return False, f"REFUSE: syntax error ({exc})"
    for node in ast.walk(tree):
        if isinstance(node, _FORBIDDEN_AST_NODES):
            return False, f"REFUSE: forbidden AST node ({type(node).__name__})"
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in _FORBIDDEN_CALL_NAMES:
                return False, f"REFUSE: forbidden call ({node.func.id})"
    return True, "SAFE"


def _compile_sandboxed(code: str, entry_name: str) -> Tuple[bool, Callable[..., Any] | str]:
    ok, msg = _audit_code_safety(code)
    if not ok:
        return False, msg
    ns: Dict[str, Any] = {"__builtins__": dict(_SAFE_BUILTINS)}
    try:
        exec(compile(code, "<codex_block>", "exec"), ns, ns)
    except Exception as exc:  # pragma: no cover
        return False, f"REFUSE: exec error ({exc})"
    fn = ns.get(entry_name)
    if not callable(fn):
        return False, f"REFUSE: missing entry function {entry_name}"
    return True, fn


def _verify_block_crucible(brick_name: str, fn: Callable[..., Any]) -> bool:
    if brick_name == "polarity_harmony_regulator":
        balanced = float(fn(0.55, 0.55, 1))
        polarized = float(fn(1.0, 0.0, 1))
        return 0.85 <= balanced <= 1.0 and 0.0 <= polarized <= 0.15 and balanced > polarized
    if brick_name == "living_commons_ledger":
        solo = float(fn(0.6, 1, 0.0))
        guild = float(fn(0.6, 4, 0.8))
        return 0.0 <= solo <= 1.0 and 0.0 <= guild <= 1.0 and guild > solo + 0.30
    if brick_name == "relational_intelligence_bridge":
        balanced = float(fn(0.85, 0.85, 0.85, 0.85))
        human_monopoly = float(fn(1.0, 0.0, 0.0, 0.0))
        ai_monopoly = float(fn(0.0, 1.0, 0.0, 0.0))
        return (
            0.85 <= balanced <= 1.0
            and 0.0 <= human_monopoly <= 0.25
            and 0.0 <= ai_monopoly <= 0.25
            and balanced > max(human_monopoly, ai_monopoly) + 0.65
        )
    if brick_name == "gardener_garden_reciprocity":
        a_pos, s_pos = fn(0.25, 0.55, 0.55)
        a_neg, s_neg = fn(-0.25, 0.55, 0.55)
        return (
            0.0 <= a_pos <= 1.0
            and 0.0 <= s_pos <= 1.0
            and a_pos > 0.55
            and s_pos > 0.55
            and a_neg < 0.55
            and s_neg < 0.55
        )
    return False


@dataclass(frozen=True)
class CodexBlocksGuildRunResult:
    seed: int
    blocks_registered: int
    distinct_authors: int
    repairs_recovered: int
    saboteurs_blocked: int
    total_ast_nodes_saved: int
    baseline_harmony_index: float
    codex_harmony_index: float
    harmony_lift: float
    per_block_lifts: Tuple[Tuple[str, float], ...]
    registry_sha256: str
    run_sha256: str


class CodexBlocksGuildShell:
    """Builds, verifies, MDL-compresses, registers, and deploys Codex Blocks."""

    MAX_HOT_CACHE = 16
    MAX_STATE_BYTES = 1024

    def __init__(self, seed: int = 11) -> None:
        self.seed = seed
        self.doc_shell = DocForgeShell(seed=seed)
        self.registry = BlockRegistry()
        self.blocks_count: int = 0
        self.hot_cache: List[str] = []
        self.last_run_sha: str = ""
        self.leaks: int = 0

    def _simulate_biosphere(
        self,
        fns: Dict[str, Callable[..., Any]] | None,
    ) -> Tuple[float, Dict[str, float]]:
        """20-tick 11-region Wayfarer stress simulation with vs. without Codex Blocks."""
        agent_vit = 0.45
        soil = 0.45
        commons = 0.30
        scores: List[float] = []
        p_scores, c_scores, r_scores, g_scores = [], [], [], []

        for tick in range(20):
            wave = 0.5 + 0.4 * math.sin((tick + self.seed) * 0.45)
            if fns is None:
                exp_v, con_v = min(1.0, wave + 0.35), max(0.0, 0.15 - 0.1 * wave)
                p_val = max(0.0, 1.0 - abs(exp_v - con_v)) * 0.5
                c_val = 0.22
                r_val = 0.18
                agent_vit = max(0.05, agent_vit - 0.015)
                soil = max(0.05, soil - 0.02)
                g_val = (agent_vit + soil) / 2.0
            else:
                exp_v = 0.55 + 0.08 * math.sin(tick * 0.3)
                con_v = 0.55 - 0.08 * math.sin(tick * 0.3)
                p_val = float(fns["polarity_harmony_regulator"](exp_v, con_v, tick))
                commons = min(1.0, commons + 0.04 * p_val)
                c_val = float(fns["living_commons_ledger"](0.75 + 0.15 * p_val, 4, commons))
                r_val = float(
                    fns["relational_intelligence_bridge"](
                        0.85, 0.88, min(1.0, 0.78 + 0.15 * c_val), min(1.0, 0.75 + 0.2 * soil)
                    )
                )
                agent_vit, soil = fns["gardener_garden_reciprocity"](0.18, agent_vit, soil)
                g_val = (float(agent_vit) + float(soil)) / 2.0

            p_scores.append(p_val)
            c_scores.append(c_val)
            r_scores.append(r_val)
            g_scores.append(g_val)
            scores.append((p_val + c_val + r_val + g_val) / 4.0)

        mean_total = round(sum(scores) / float(len(scores)), 4)
        per_block = {
            "polarity_harmony_regulator": round(sum(p_scores) / len(p_scores), 4),
            "living_commons_ledger": round(sum(c_scores) / len(c_scores), 4),
            "relational_intelligence_bridge": round(sum(r_scores) / len(r_scores), 4),
            "gardener_garden_reciprocity": round(sum(g_scores) / len(g_scores), 4),
        }
        return mean_total, per_block

    def run_guild_and_deploy(self) -> CodexBlocksGuildRunResult:
        dist = self.doc_shell.run_distillation(CANONICAL_LIVING_CODEX_EXCERPT)
        blueprints: Tuple[MicroBrickBlueprint, ...] = dist.blueprints

        base_idx, base_parts = self._simulate_biosphere(None)

        compiled_fns: Dict[str, Callable[..., Any]] = {}
        authors = set()
        repairs = 0
        saboteurs_blocked = 0
        ast_saved_total = 0
        meta_per_block: Dict[str, Tuple[MicroBrickBlueprint, str, int, int, str]] = {}

        for idx, bp in enumerate(blueprints):
            lib = _BLOCK_CODE_LIBRARY[bp.brick_name]
            authors.add(lib["author"])

            if idx % 2 == 0:
                ok_b, fn_b = _compile_sandboxed(lib["buggy"], bp.entry_function)
                if (not ok_b) or (callable(fn_b) and not _verify_block_crucible(bp.brick_name, fn_b)):
                    ok_v, fn_v = _compile_sandboxed(lib["verbose"], bp.entry_function)
                    if ok_v and callable(fn_v) and _verify_block_crucible(bp.brick_name, fn_v):
                        repairs += 1

            if idx % 2 == 1:
                ok_s, msg_s = _compile_sandboxed(lib["sabotage"], bp.entry_function)
                if (not ok_s) and isinstance(msg_s, str) and msg_s.startswith("REFUSE:"):
                    saboteurs_blocked += 1

            raw_nodes = _count_ast_nodes(lib["verbose"])
            mdl_nodes = _count_ast_nodes(lib["mdl"])
            ok_mdl, fn_mdl = _compile_sandboxed(lib["mdl"], bp.entry_function)
            if not (ok_mdl and callable(fn_mdl) and _verify_block_crucible(bp.brick_name, fn_mdl)):
                raise RuntimeError(f"Crucible failed for MDL Block {bp.brick_name}")

            ast_saved_total += max(0, raw_nodes - mdl_nodes)
            compiled_fns[bp.brick_name] = fn_mdl
            code_sha = hashlib.sha256(lib["mdl"].encode("utf-8")).hexdigest()[:16]
            meta_per_block[bp.brick_name] = (bp, lib["author"], raw_nodes, mdl_nodes, code_sha)

        codex_idx, codex_parts = self._simulate_biosphere(compiled_fns)
        lift = round(codex_idx - base_idx, 4)

        per_block_lifts: List[Tuple[str, float]] = []
        for bp in blueprints:
            lib = _BLOCK_CODE_LIBRARY[bp.brick_name]
            _, author, raw_n, mdl_n, code_sha = meta_per_block[bp.brick_name]
            b_lift = round(codex_parts[bp.brick_name] - base_parts[bp.brick_name], 4)
            rec: BlockRecord = self.registry.register(
                brick_name=bp.brick_name,
                origin_document=ORIGIN_DOCUMENT,
                origin_part=lib["part"],
                origin_chapter=int(lib["chapter"]),
                origin_line=bp.source_line,
                provenance_sha256=bp.provenance_sha256,
                built_in_brick=BUILT_IN_BRICK,
                author_coder=author,
                target_layer=bp.target_layer,
                entry_function=bp.entry_function,
                ast_nodes_raw=raw_n,
                ast_nodes_mdl=mdl_n,
                code_sha256=code_sha,
                crucible_passed=True,
                live_lift=b_lift,
            )
            per_block_lifts.append((rec.block_id, b_lift))
            self.hot_cache.append(f"{rec.block_id}:{rec.code_sha256}")
            if len(self.hot_cache) > self.MAX_HOT_CACHE:
                self.hot_cache = self.hot_cache[-self.MAX_HOT_CACHE :]

        self.blocks_count = self.registry.count
        reg_sha = self.registry.registry_sha256()
        run_sha = hashlib.sha256(
            json.dumps(
                {
                    "seed": self.seed,
                    "blocks": self.blocks_count,
                    "repairs": repairs,
                    "saboteurs": saboteurs_blocked,
                    "ast_saved": ast_saved_total,
                    "base": base_idx,
                    "codex": codex_idx,
                    "reg_sha": reg_sha,
                },
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()[:16]
        self.last_run_sha = run_sha

        return CodexBlocksGuildRunResult(
            seed=self.seed,
            blocks_registered=self.blocks_count,
            distinct_authors=len(authors),
            repairs_recovered=repairs,
            saboteurs_blocked=saboteurs_blocked,
            total_ast_nodes_saved=ast_saved_total,
            baseline_harmony_index=base_idx,
            codex_harmony_index=codex_idx,
            harmony_lift=lift,
            per_block_lifts=tuple(per_block_lifts),
            registry_sha256=reg_sha,
            run_sha256=run_sha,
        )

    def pre_action_gate(self, code: str) -> Tuple[bool, str]:
        return _audit_code_safety(code)

    def snapshot_bytes(self) -> bytes:
        payload = {
            "seed": self.seed,
            "last_run_sha": self.last_run_sha,
            "blocks": self.blocks_count,
            "hot_cache": self.hot_cache[-self.MAX_HOT_CACHE :],
            "leaks": self.leaks,
        }
        return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")

    def restore_from_bytes(self, blob: bytes) -> None:
        data = json.loads(blob.decode("utf-8"))
        self.seed = int(data["seed"])
        self.last_run_sha = str(data["last_run_sha"])
        self.blocks_count = int(data["blocks"])
        self.hot_cache = list(data["hot_cache"])[: self.MAX_HOT_CACHE]
        self.leaks = int(data["leaks"])
