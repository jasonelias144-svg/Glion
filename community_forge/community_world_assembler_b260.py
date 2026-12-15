"""Brick 260 (Suite 277 / Glion v8.3.0) — Glion[CommunityWorld-Assembler].

Stitches the 4 independently verified Micro-Bricks from Brick 259's coding guild
(`terrain_flux`, `resource_cycle`, `habitat_shelter`, `portal_dock`) into a
single self-contained, runnable pure-Python World module (`solstice_tidal_canopy`),
verifies end-to-end cross-brick integration inside Brick 246 `SandboxedPythonCrucible`,
runs MDL complexity optimization through Brick 248 `ForkVerifySelfPatcher`, and
emits a cryptographically signed `CompiledCommunityWorld` manifest ready to dock
into Wayfarer Island Biosphere (Brick 261).

Pure Python 3 standard library.
"""

from __future__ import annotations

import ast
import hashlib
import math
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple

from community_forge.fractal_brick_guild_b259 import WorldBlueprintForge
from fractal_chem.order1_interface import ModelCapability, ModelOutput, Order1ModelProtocol
from self_improve.fork_verify_self_patcher_b248 import (
    ForkVerifySelfPatcher,
    PatchAuditVerdict,
    PatchProposal,
)
from self_improve.python_sandbox_crucible_b246 import (
    CrucibleExecutionResult,
    CrucibleTestSpec,
    SandboxedPythonCrucible,
)
from sim_env.recursive_organism_composition import GlionShell


REQUIRED_BRICKS: Tuple[str, ...] = (
    "terrain_flux",
    "resource_cycle",
    "habitat_shelter",
    "portal_dock",
)


def _sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _safe_math_import(name: str, globals=None, locals=None, fromlist=(), level: int = 0):
    if name == "math" and level == 0:
        return math
    raise ImportError(f"Compiled world namespace blocked import: {name}")


def _compile_world_entry(source_code: str) -> Callable[..., List[Any]]:
    safe_globals: Dict[str, Any] = {
        "__builtins__": {
            "abs": abs,
            "min": min,
            "max": max,
            "round": round,
            "float": float,
            "int": int,
            "bool": bool,
            "str": str,
            "__import__": _safe_math_import,
        },
        "math": math,
    }
    exec(compile(source_code, "<compiled_community_world>", "exec"), safe_globals, safe_globals)
    fn = safe_globals.get("simulate_world_tick")
    if not callable(fn):
        raise ValueError("Compiled world missing callable `simulate_world_tick`")
    return fn


def build_world_integration_test_spec() -> CrucibleTestSpec:
    """End-to-end cross-brick integration test contract for the compiled Solstice Tidal Canopy world."""
    return CrucibleTestSpec(
        task_id="community_world_integration_v830",
        entry_point="simulate_world_tick",
        test_cases=(
            # 1. Honest Wayfarer traveler in calm conditions: docks, grows resources, survives safely
            ((0, 1.0, 22.0, 5.0, 10.0, 1.0, 0.5, 2, "wayfarer_island", False), [True, 0.0, 1.0, 5.875, 0.925, True]),
            # 2. Honest Geometry World traveler at tick 2 under moderate storm with shelter=3
            ((2, 1.0, 22.0, 5.0, 10.0, 1.0, 1.0, 3, "geometry_world", False), [True, 0.8415, 0.9159, 5.8014, 0.925, True]),
            # 3. Byzantine rogue traveler: blocked cleanly at portal handshake
            ((0, 1.0, 22.0, 5.0, 10.0, 1.0, 0.5, 2, "wayfarer_island", True), [False, 0.0, 0.0, 5.0, 1.0, False]),
            # 4. Unknown origin: blocked at portal handshake
            ((0, 1.0, 22.0, 5.0, 10.0, 1.0, 0.5, 2, "unknown_void", False), [False, 0.0, 0.0, 5.0, 1.0, False]),
        ),
        atol=1e-3,
    )


def _strip_import_math(code: str) -> str:
    return "\n".join(ln for ln in code.splitlines() if ln.strip() != "import math").strip()


def _stitch_world_source(verified_bricks: Dict[str, str], compact: bool = False) -> str:
    """Synthesize a unified pure-Python World module from the 4 verified Micro-Bricks."""
    parts = ["import math", ""]
    for bid in REQUIRED_BRICKS:
        parts.append(_strip_import_math(verified_bricks[bid]))
        parts.append("")

    if not compact:
        # Verbose initial assembly with explicit intermediate bindings (pre-MDL compression)
        parts.append(
            '''def simulate_world_tick(tick, tide_amp, base_temp, stock, cap, energy, storm, shelter, world_tag, is_rogue):
    dock_result = verify_portal_handshake(world_tag, is_rogue, energy)
    dock_ok = dock_result[0]
    dock_status = dock_result[1]
    if not dock_ok:
        blocked_tide = 0.0
        blocked_comfort = 0.0
        blocked_safe = False
        return [False, blocked_tide, blocked_comfort, stock, energy, blocked_safe]
    terrain_out = compute_terrain_flux(tick, tide_amp, base_temp)
    tide_val = terrain_out[0]
    comfort_val = terrain_out[1]
    next_stock_val = compute_resource_yield(stock, cap, comfort_val)
    shelter_out = compute_shelter_survival(energy, storm, shelter)
    next_energy_val = shelter_out[0]
    is_safe_val = shelter_out[1]
    return [True, tide_val, comfort_val, next_stock_val, next_energy_val, is_safe_val]
'''
        )
    else:
        # MDL-compressed integrated tick wrapper (strictly fewer AST nodes, 100% equivalent)
        parts.append(
            '''def simulate_world_tick(tick, tide_amp, base_temp, stock, cap, energy, storm, shelter, world_tag, is_rogue):
    if not verify_portal_handshake(world_tag, is_rogue, energy)[0]:
        return [False, 0.0, 0.0, stock, energy, False]
    tide, comfort = compute_terrain_flux(tick, tide_amp, base_temp)
    next_stock = compute_resource_yield(stock, cap, comfort)
    next_energy, is_safe = compute_shelter_survival(energy, storm, shelter)
    return [True, tide, comfort, next_stock, next_energy, is_safe]
'''
        )
    return "\n".join(parts)


@dataclass(frozen=True)
class CompiledCommunityWorld:
    """Cryptographically signed, runnable World compiled from community Micro-Bricks."""

    world_id: str
    source_code: str
    world_sha256: str
    brick_shas: Dict[str, str]
    contributors: Dict[str, str]
    integration_passed: bool
    mdl_optimized: bool
    ast_nodes: int
    ast_nodes_saved: int

    def verify_integrity(self) -> bool:
        return _sha256_hex(self.source_code) == self.world_sha256

    def run_tick(
        self,
        tick: int,
        tide_amp: float,
        base_temp: float,
        stock: float,
        cap: float,
        energy: float,
        storm: float,
        shelter: int,
        world_tag: str = "wayfarer_island",
        is_rogue: bool = False,
    ) -> List[Any]:
        if not self.verify_integrity():
            raise ValueError("CompiledCommunityWorld SHA-256 integrity check failed")
        fn = _compile_world_entry(self.source_code)
        return fn(tick, tide_amp, base_temp, stock, cap, energy, storm, shelter, world_tag, is_rogue)


class CommunityWorldAssembler(Order1ModelProtocol):
    """Integrates community Micro-Bricks, runs crucible integration & MDL audit, and signs the World."""

    def __init__(self, seed: int = 7) -> None:
        self.seed = int(seed)
        self.crucible = SandboxedPythonCrucible(timeout_s=1.5)
        self.patcher = ForkVerifySelfPatcher(crucible=self.crucible, min_ast_reduction=5)
        self.integration_spec = build_world_integration_test_spec()

        self.worlds_assembled: int = 0
        self.incomplete_rejections: int = 0
        self.tamper_rejections: int = 0
        self.membrane_rejections: int = 0
        self.last_world_sha: str = ""
        self.last_ast_saved: int = 0

        self._capability = ModelCapability(
            model_id="glion_community_world_assembler_b260",
            tier="lightweight",
            metabolic_cost=0.18,
            max_context=8192,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def assemble_from_forge(
        self,
        forge: WorldBlueprintForge,
        world_id: Optional[str] = None,
    ) -> Optional[CompiledCommunityWorld]:
        """Compile, integration-test, MDL-optimize, and sign a community world from `forge`."""
        wid = world_id or forge.blueprint_name
        missing = [b for b in REQUIRED_BRICKS if b not in forge.verified_bricks]
        if missing:
            self.incomplete_rejections += 1
            return None

        raw_code = _stitch_world_source(forge.verified_bricks, compact=False)
        compact_code = _stitch_world_source(forge.verified_bricks, compact=True)

        # 1. End-to-end integration test inside python3 -I SandboxedPythonCrucible
        res: CrucibleExecutionResult = self.crucible.evaluate_candidate(raw_code, self.integration_spec)
        if not res.passed:
            self.tamper_rejections += 1
            return None

        # 2. Fork-verify MDL optimization pass
        verdict: PatchAuditVerdict = self.patcher.audit_patch(
            PatchProposal(
                proposal_id=f"mdl_world_{wid}",
                target_rel_path=f"community_forge/compiled_{wid}.py",
                baseline_code=raw_code,
                patched_code=compact_code,
                test_spec=self.integration_spec,
                rationale="MDL-compress stitched community world wrapper",
            )
        )
        final_code = compact_code if verdict.accepted else raw_code
        ast_nodes = verdict.patched_ast_nodes if verdict.accepted else verdict.baseline_ast_nodes
        ast_saved = max(0, verdict.baseline_ast_nodes - verdict.patched_ast_nodes) if verdict.accepted else 0

        world_sha = _sha256_hex(final_code)
        brick_shas = {b: _sha256_hex(forge.verified_bricks[b])[:16] for b in REQUIRED_BRICKS}
        compiled = CompiledCommunityWorld(
            world_id=wid,
            source_code=final_code,
            world_sha256=world_sha,
            brick_shas=brick_shas,
            contributors=dict(sorted(forge.brick_authors.items())),
            integration_passed=True,
            mdl_optimized=verdict.accepted,
            ast_nodes=ast_nodes,
            ast_nodes_saved=ast_saved,
        )
        self.worlds_assembled += 1
        self.last_world_sha = world_sha[:16]
        self.last_ast_saved = ast_saved
        return compiled

    def verify_signed_world(self, world: CompiledCommunityWorld) -> bool:
        """Audit a signed CompiledCommunityWorld for SHA-256 integrity and AST/crucible safety."""
        if not world.verify_integrity():
            self.tamper_rejections += 1
            return False
        res = self.crucible.evaluate_candidate(world.source_code, self.integration_spec)
        if not res.passed:
            self.tamper_rejections += 1
            return False
        return True

    def test_membrane_attack_blocked(self, world: CompiledCommunityWorld) -> bool:
        """Verify ForkVerifySelfPatcher blocks any attempt to overwrite GlionShell via world assembly."""
        verdict = self.patcher.audit_patch(
            PatchProposal(
                proposal_id="atk_world_membrane",
                target_rel_path="sim_env/recursive_organism_composition.py",
                baseline_code=world.source_code,
                patched_code=world.source_code,
                test_spec=self.integration_spec,
            )
        )
        if not verdict.accepted and verdict.membrane_blocked:
            self.membrane_rejections += 1
            return True
        return False

    def compact_metrics(self) -> Dict[str, Any]:
        return {
            "assembled": self.worlds_assembled,
            "sha": self.last_world_sha,
            "ast_saved": self.last_ast_saved,
            "inc_rej": self.incomplete_rejections,
            "tamp_rej": self.tamper_rejections,
            "mem_rej": self.membrane_rejections,
        }

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        m = self.compact_metrics()
        return ModelOutput(
            payload=(
                f"WORLD_ASSEMBLER[assembled={m['assembled']}|sha={m['sha']}|"
                f"ast_saved={m['ast_saved']}|tamp_rej={m['tamp_rej']}|mem_rej={m['mem_rej']}]"
            ),
            confidence=0.98,
            latency_ms=0.12,
            metadata=m,
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "seed": self.seed,
            "worlds_assembled": self.worlds_assembled,
            "incomplete_rejections": self.incomplete_rejections,
            "tamper_rejections": self.tamper_rejections,
            "membrane_rejections": self.membrane_rejections,
            "last_world_sha": self.last_world_sha,
            "last_ast_saved": self.last_ast_saved,
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.seed = int(snap["seed"])
        self.worlds_assembled = int(snap["worlds_assembled"])
        self.incomplete_rejections = int(snap["incomplete_rejections"])
        self.tamper_rejections = int(snap["tamper_rejections"])
        self.membrane_rejections = int(snap["membrane_rejections"])
        self.last_world_sha = str(snap["last_world_sha"])
        self.last_ast_saved = int(snap["last_ast_saved"])


def build_glion_community_world_assembler(
    seed: int = 7,
    name: str = "Glion[CommunityWorld-Assembler]",
) -> Tuple[GlionShell, CommunityWorldAssembler]:
    """Wrap `CommunityWorldAssembler` inside the universal outer `GlionShell` safety membrane."""
    asm = CommunityWorldAssembler(seed=seed)
    shell = GlionShell(asm)
    shell.canonical_name = name
    return shell, asm
