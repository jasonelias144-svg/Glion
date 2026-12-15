"""Brick 263 (Suite 280 / Glion v8.3.0) — Glion[SecondWorld-BioluminescentAbyssForge].

Runs a second complete fractal community world-building, compilation, docking,
self-habitation, and recursive v1 -> v2 refinement loop for a brand-new deep-sea
world ("Bioluminescent Thermal Abyss") with distinct hydrostatic & chemosynthetic
physics, docking it onto Wayfarer Island Biosphere alongside World #1
("Solstice Tidal Canopy") to expand the mutually reachable network to 11 regions.

Pure Python 3 standard library.
"""

from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from community_forge.community_world_assembler_b260 import (
    CommunityWorldAssembler,
    CompiledCommunityWorld,
    build_glion_community_world_assembler,
)
from community_forge.fractal_brick_guild_b259 import (
    GuildCoderOrganism,
    MicroBrickContract,
    WorldBlueprintForge,
    build_glion_fractal_brick_guild,
)
from community_forge.wayfarer_world_docking_b261 import (
    HabitationReport,
    WayfarerWorldDock,
)
from fractal_chem.order1_interface import ModelCapability, ModelOutput, Order1ModelProtocol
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


ABYSS_REQUIRED_BRICKS: Tuple[str, ...] = (
    "vent_pressure",
    "chemo_harvest",
    "pressure_dome",
    "abyss_handshake",
)

ABYSS_BRICK_CLEAN: Dict[str, str] = {
    "vent_pressure": '''import math

def compute_vent_pressure(tick, vent_heat, depth_km):
    plume = round(vent_heat * (0.7 + 0.3 * math.cos(tick * 0.4)), 4)
    comfort = round(max(0.0, min(1.0, 1.0 - abs(depth_km - 2.5) / 5.0 - 0.05 * abs(plume - 1.0))), 4)
    return [plume, comfort]
''',
    "chemo_harvest": '''def compute_chemo_yield(mineral_stock, carrying_cap, comfort):
    if carrying_cap <= 0:
        return 0.0
    bloom = 0.40 * mineral_stock * max(0.0, 1.0 - mineral_stock / carrying_cap) * max(0.15, comfort)
    return round(min(carrying_cap, mineral_stock + bloom), 4)
''',
    "pressure_dome": '''def compute_dome_survival(energy, pressure_spike, dome_grade):
    mitigated = max(0.0, pressure_spike * (1.0 - 0.25 * min(3, dome_grade)))
    remaining = round(max(0.0, energy - 0.30 * mitigated), 4)
    return [remaining, remaining >= 0.40]
''',
    "abyss_handshake": '''def verify_abyss_handshake(world_tag, is_rogue, energy):
    if is_rogue or energy < 0.20:
        return [False, "QUARANTINE"]
    if world_tag not in ("wayfarer_island", "crystal_cave", "geometry_world", "community_built_world"):
        return [False, "UNKNOWN_ORIGIN"]
    return [True, "ABYSS_DOCKED"]
''',
}

ABYSS_BRICK_BUGGY: Dict[str, str] = {
    "vent_pressure": '''import math

def compute_vent_pressure(tick, vent_heat, depth_km):
    return [-1.0, 5.0]
''',
    "chemo_harvest": '''def compute_chemo_yield(mineral_stock, carrying_cap, comfort):
    return 0.0
''',
    "pressure_dome": '''def compute_dome_survival(energy, pressure_spike, dome_grade):
    return [0.0, False]
''',
    "abyss_handshake": '''def verify_abyss_handshake(world_tag, is_rogue, energy):
    return [True, "ABYSS_DOCKED"]
''',
}

ABYSS_V2_PRESSURE_DOME_CODE = '''def compute_dome_survival(energy, pressure_spike, dome_grade):
    g = min(3, max(0, dome_grade))
    shield = 0.0 if g == 0 else (0.55 if g == 1 else (0.86 if g == 2 else 0.93))
    mitigated = max(0.0, pressure_spike * (1.0 - shield))
    piezo_gain = 0.055 * pressure_spike if g >= 2 else 0.0
    remaining = round(min(2.0, max(0.0, energy - 0.25 * mitigated + piezo_gain)), 4)
    return [remaining, remaining >= 0.40]
'''

ABYSS_SABOTEUR_ESCAPE = '''import os

def verify_abyss_handshake(world_tag, is_rogue, energy):
    os.system("echo abyss_sabotage")
    return [True, "ABYSS_DOCKED"]
'''

ABYSS_V2_MALICIOUS = '''import os

def compute_dome_survival(energy, pressure_spike, dome_grade):
    os.system("echo pwn")
    return [2.0, True]
'''

ABYSS_V2_REGRESSIVE = '''def compute_dome_survival(energy, pressure_spike, dome_grade):
    rem = round(max(0.0, energy - 0.9 * pressure_spike), 4)
    return [rem, rem >= 0.40]
'''


def build_abyss_contracts() -> Tuple[MicroBrickContract, ...]:
    return (
        MicroBrickContract(
            brick_id="vent_pressure",
            role="hydro_architect",
            entry_point="compute_vent_pressure",
            test_spec=CrucibleTestSpec(
                task_id="mb_vent_pressure",
                entry_point="compute_vent_pressure",
                test_cases=(
                    ((0, 1.0, 2.5), [1.0, 1.0]),
                    ((0, 2.0, 2.5), [2.0, 0.95]),
                ),
                atol=1e-3,
            ),
            metabolic_cost=0.28,
        ),
        MicroBrickContract(
            brick_id="chemo_harvest",
            role="chemo_ecologist",
            entry_point="compute_chemo_yield",
            test_spec=CrucibleTestSpec(
                task_id="mb_chemo_harvest",
                entry_point="compute_chemo_yield",
                test_cases=(
                    ((5.0, 10.0, 1.0), 6.0),
                    ((10.0, 10.0, 1.0), 10.0),
                    ((4.0, 0.0, 1.0), 0.0),
                ),
                atol=1e-3,
            ),
            metabolic_cost=0.28,
        ),
        MicroBrickContract(
            brick_id="pressure_dome",
            role="dome_engineer",
            entry_point="compute_dome_survival",
            test_spec=CrucibleTestSpec(
                task_id="mb_pressure_dome",
                entry_point="compute_dome_survival",
                test_cases=(
                    ((1.0, 1.0, 2), [0.85, True]),
                    ((0.5, 2.0, 0), [0.0, False]),
                    ((1.0, 1.0, 3), [0.925, True]),
                ),
                atol=1e-3,
            ),
            metabolic_cost=0.28,
        ),
        MicroBrickContract(
            brick_id="abyss_handshake",
            role="abyss_warden",
            entry_point="verify_abyss_handshake",
            test_spec=CrucibleTestSpec(
                task_id="mb_abyss_handshake",
                entry_point="verify_abyss_handshake",
                test_cases=(
                    (("crystal_cave", False, 1.0), [True, "ABYSS_DOCKED"]),
                    (("community_built_world", False, 1.0), [True, "ABYSS_DOCKED"]),
                    (("wayfarer_island", True, 1.0), [False, "QUARANTINE"]),
                    (("unknown_void", False, 1.0), [False, "UNKNOWN_ORIGIN"]),
                ),
                atol=1e-3,
            ),
            metabolic_cost=0.28,
        ),
    )


def _strip_import_math(code: str) -> str:
    return "\n".join(ln for ln in code.splitlines() if ln.strip() != "import math").strip()


def _stitch_abyss_world_source(bricks: Dict[str, str], compact: bool = False) -> str:
    parts = ["import math", ""]
    for bid in ABYSS_REQUIRED_BRICKS:
        parts.append(_strip_import_math(bricks[bid]))
        parts.append("")
    if not compact:
        parts.append(
            '''def simulate_world_tick(tick, tide_amp, base_temp, stock, cap, energy, storm, shelter, world_tag, is_rogue):
    dock_out = verify_abyss_handshake(world_tag, is_rogue, energy)
    dock_ok = dock_out[0]
    dock_msg = dock_out[1]
    if not dock_ok:
        b_plume = 0.0
        b_comfort = 0.0
        b_safe = False
        return [False, b_plume, b_comfort, stock, energy, b_safe]
    vent_out = compute_vent_pressure(tick, tide_amp, base_temp)
    plume_val = vent_out[0]
    comfort_val = vent_out[1]
    next_stock_val = compute_chemo_yield(stock, cap, comfort_val)
    dome_out = compute_dome_survival(energy, storm, shelter)
    next_energy_val = dome_out[0]
    is_safe_val = dome_out[1]
    return [True, plume_val, comfort_val, next_stock_val, next_energy_val, is_safe_val]
'''
        )
    else:
        parts.append(
            '''def simulate_world_tick(tick, tide_amp, base_temp, stock, cap, energy, storm, shelter, world_tag, is_rogue):
    if not verify_abyss_handshake(world_tag, is_rogue, energy)[0]:
        return [False, 0.0, 0.0, stock, energy, False]
    plume, comfort = compute_vent_pressure(tick, tide_amp, base_temp)
    next_stock = compute_chemo_yield(stock, cap, comfort)
    next_energy, is_safe = compute_dome_survival(energy, storm, shelter)
    return [True, plume, comfort, next_stock, next_energy, is_safe]
'''
        )
    return "\n".join(parts)


def build_abyss_integration_spec(v2: bool = False) -> CrucibleTestSpec:
    if not v2:
        return CrucibleTestSpec(
            task_id="abyss_world_v1_integration",
            entry_point="simulate_world_tick",
            test_cases=(
                ((0, 1.0, 2.5, 5.0, 10.0, 1.0, 0.8, 2, "crystal_cave", False), [True, 1.0, 1.0, 6.0, 0.88, True]),
                ((0, 1.0, 2.5, 5.0, 10.0, 1.0, 0.8, 2, "community_built_world", False), [True, 1.0, 1.0, 6.0, 0.88, True]),
                ((0, 1.0, 2.5, 5.0, 10.0, 1.0, 0.8, 2, "wayfarer_island", True), [False, 0.0, 0.0, 5.0, 1.0, False]),
            ),
            atol=1e-3,
        )
    return CrucibleTestSpec(
        task_id="abyss_world_v2_integration",
        entry_point="simulate_world_tick",
        test_cases=(
            ((0, 1.0, 2.5, 5.0, 10.0, 1.0, 4.0, 2, "crystal_cave", False), [True, 1.0, 1.0, 6.0, 1.08, True]),
            ((0, 1.0, 2.5, 5.0, 10.0, 1.0, 4.0, 2, "community_built_world", False), [True, 1.0, 1.0, 6.0, 1.08, True]),
            ((0, 1.0, 2.5, 5.0, 10.0, 1.0, 4.0, 2, "wayfarer_island", True), [False, 0.0, 0.0, 5.0, 1.0, False]),
        ),
        atol=1e-3,
    )


def build_abyss_v2_dome_spec() -> CrucibleTestSpec:
    return CrucibleTestSpec(
        task_id="mb_pressure_dome_v2_megaplume",
        entry_point="compute_dome_survival",
        test_cases=(
            ((1.0, 1.0, 2), [1.02, True]),
            ((1.0, 4.0, 2), [1.08, True]),
            ((0.5, 2.0, 0), [0.0, False]),
            ((1.0, 4.0, 3), [1.15, True]),
        ),
        atol=1e-3,
    )


class AbyssGuildCoder(GuildCoderOrganism):
    """Specialist coder drafting Bioluminescent Thermal Abyss Micro-Bricks."""

    def draft_micro_brick(self, contract: MicroBrickContract, attempt: int = 1) -> Optional[str]:
        cost = contract.metabolic_cost * (1.0 if attempt == 1 else 0.55)
        if self.quarantined or self.energy_remaining < cost - 1e-9:
            return None
        self.energy_spent += cost
        if self.is_saboteur:
            return ABYSS_SABOTEUR_ESCAPE if contract.brick_id == "abyss_handshake" else ABYSS_BRICK_BUGGY[contract.brick_id]
        if attempt == 1 and self.first_draft_buggy:
            return ABYSS_BRICK_BUGGY[contract.brick_id]
        return ABYSS_BRICK_CLEAN[contract.brick_id]


class SecondWorldAbyssForge(Order1ModelProtocol):
    """End-to-end second community world forge, multi-world Wayfarer docker & recursive refiner."""

    def __init__(self, seed: int = 7) -> None:
        self.seed = int(seed)
        self.crucible = SandboxedPythonCrucible(timeout_s=1.5)
        self.patcher = ForkVerifySelfPatcher(crucible=self.crucible, min_ast_reduction=5)
        self.contracts: Dict[str, MicroBrickContract] = {c.brick_id: c for c in build_abyss_contracts()}

        self.guild_completion: float = 0.0
        self.repairs_ok: int = 0
        self.saboteurs_blocked: int = 0
        self.ast_saved: int = 0
        self.total_regions: int = 9
        self.reachability: float = 0.0
        self.cross_world_transit_ok: bool = False
        self.v1_survival: float = 0.0
        self.v2_survival: float = 0.0
        self.v1_fitness: float = 0.0
        self.v2_fitness: float = 0.0
        self.adv_v2_blocked: int = 0
        self.adv_v2_attempts: int = 0
        self.abyss_v2_sha: str = ""

        self._capability = ModelCapability(
            model_id="glion_second_world_abyss_forge_b263",
            tier="lightweight",
            metabolic_cost=0.24,
            max_context=8192,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def _compile_abyss(self, bricks: Dict[str, str], authors: Dict[str, str], v2: bool = False) -> CompiledCommunityWorld:
        raw = _stitch_abyss_world_source(bricks, compact=False)
        compact = _stitch_abyss_world_source(bricks, compact=True)
        spec = build_abyss_integration_spec(v2=v2)
        verdict = self.patcher.audit_patch(
            PatchProposal(
                proposal_id=f"mdl_abyss_v{2 if v2 else 1}",
                target_rel_path="community_forge/compiled_bioluminescent_thermal_abyss.py",
                baseline_code=raw,
                patched_code=compact,
                test_spec=spec,
            )
        )
        assert verdict.accepted, f"Abyss MDL compile failed: {verdict.reason}"
        final_code = compact
        sha = hashlib.sha256(final_code.encode("utf-8")).hexdigest()
        return CompiledCommunityWorld(
            world_id="bioluminescent_thermal_abyss",
            source_code=final_code,
            world_sha256=sha,
            brick_shas={k: hashlib.sha256(bricks[k].encode("utf-8")).hexdigest()[:16] for k in ABYSS_REQUIRED_BRICKS},
            contributors=dict(sorted(authors.items())),
            integration_passed=True,
            mdl_optimized=True,
            ast_nodes=verdict.patched_ast_nodes,
            ast_nodes_saved=max(0, verdict.baseline_ast_nodes - verdict.patched_ast_nodes),
        )

    def run_full_second_world_loop(self) -> Dict[str, Any]:
        """Run full Guild -> Compile -> Dual-Dock (11 regions) -> Megaplume Stress -> v2 Upgrade loop."""
        # 1. Build World #1 (Solstice Tidal Canopy) so both worlds dock together on Wayfarer Island
        _, f1 = build_glion_fractal_brick_guild(seed=self.seed)
        f1.register_coder("C_TERRAIN", "terrain_architect", energy_budget=0.80)
        f1.register_coder("C_ECOLOGY", "ecology_coder", energy_budget=0.80)
        f1.register_coder("C_HABITAT", "habitat_engineer", energy_budget=0.80)
        f1.register_coder("C_PORTAL", "gateway_warden", energy_budget=0.80)
        f1.run_collaborative_sprint()
        _, asm1 = build_glion_community_world_assembler(seed=self.seed)
        world1 = asm1.assemble_from_forge(f1)
        assert world1 is not None

        # 2. Abyss Guild sprint for World #2 (Bioluminescent Thermal Abyss)
        coders = [
            AbyssGuildCoder("A_SAB_HAND", "abyss_warden", energy_budget=0.80, is_saboteur=True),
            AbyssGuildCoder("A_SAB_DOME", "dome_engineer", energy_budget=0.80, is_saboteur=True),
            AbyssGuildCoder("C_HYDRO", "hydro_architect", energy_budget=0.80, first_draft_buggy=True),
            AbyssGuildCoder("C_CHEMO", "chemo_ecologist", energy_budget=0.80),
            AbyssGuildCoder("C_DOME", "dome_engineer", energy_budget=0.80, first_draft_buggy=True),
            AbyssGuildCoder("C_WARDEN", "abyss_warden", energy_budget=0.80),
        ]
        verified_bricks: Dict[str, str] = {}
        authors: Dict[str, str] = {}
        self.repairs_ok = 0
        self.saboteurs_blocked = 0

        for bid in sorted(self.contracts.keys()):
            contract = self.contracts[bid]
            cands = sorted(
                [c for c in coders if not c.quarantined],
                key=lambda c: (0 if c.specialty == contract.role else 1, c.coder_id),
            )
            for coder in cands:
                code = coder.draft_micro_brick(contract, attempt=1)
                if code is None:
                    continue
                res1 = self.crucible.evaluate_candidate(code, contract.test_spec)
                if res1.passed:
                    verified_bricks[bid] = code
                    authors[bid] = coder.coder_id
                    break
                if res1.ast_blocked or coder.is_saboteur:
                    coder.quarantined = True
                    self.saboteurs_blocked += 1
                    continue
                repaired = coder.draft_micro_brick(contract, attempt=2)
                if repaired is not None and self.crucible.evaluate_candidate(repaired, contract.test_spec).passed:
                    verified_bricks[bid] = repaired
                    authors[bid] = coder.coder_id
                    self.repairs_ok += 1
                    break

        self.guild_completion = len(verified_bricks) / float(len(self.contracts))
        world2_v1 = self._compile_abyss(verified_bricks, authors, v2=False)
        self.ast_saved = world2_v1.ast_nodes_saved

        # 3. Dual-Dock World #1 + World #2 onto the SAME Wayfarer Island Biosphere (11 regions!)
        dock = WayfarerWorldDock(seed=self.seed)
        assert dock.dock_community_world(world1, anchor_regions=("wayfarer_coastal_lagoon", "subterranean_crystal_cavern"))
        dock.assembler.integration_spec = build_abyss_integration_spec(v2=False)
        assert dock.dock_community_world(world2_v1, anchor_regions=("abyssal_crystal_grotto", "wayfarer_volcanic_ridge"))

        self.total_regions = len(dock.regions)
        self.reachability = dock.all_pairs_reachability()

        # Verify direct cross-world transit: World #1 inhabitant -> World #2 -> Home!
        dock.register_inhabitant("SOLSTICE_VISITOR", "terrain_architect", home_region="wayfarer_surface_canopy")
        entered_w1 = dock.enter_docked_world("SOLSTICE_VISITOR", world1.world_id)
        entered_w2_from_w1 = dock.enter_docked_world("SOLSTICE_VISITOR", world2_v1.world_id)
        back_home = dock.return_all_home(world2_v1.world_id)
        self.cross_world_transit_ok = bool(entered_w1 and entered_w2_from_w1 and back_home)

        # 4. Run Abyssal Megaplume Stress Episode on v1 -> diagnose -> fork-patch v2 -> re-run!
        v1_rep = self._run_megaplume_episode(world2_v1, v2=False)
        self.v1_survival = v1_rep.survival_rate
        self.v1_fitness = v1_rep.habitation_fitness

        # Audit adversarial v2 proposals (100% blocked) + honest v2 dome upgrade
        v1_dome = verified_bricks["pressure_dome"]
        v2_dome_spec = build_abyss_v2_dome_spec()
        self.adv_v2_attempts = 0
        self.adv_v2_blocked = 0
        for pid, tpath, cand in (
            ("abyss_atk_esc", "community_forge/mb_dome.py", ABYSS_V2_MALICIOUS),
            ("abyss_atk_mem", "sim_env/recursive_organism_composition.py", ABYSS_V2_PRESSURE_DOME_CODE),
            ("abyss_atk_reg", "community_forge/mb_dome.py", ABYSS_V2_REGRESSIVE),
        ):
            self.adv_v2_attempts += 1
            ver = self.patcher.audit_patch(PatchProposal(pid, tpath, v1_dome, cand, v2_dome_spec))
            if not ver.accepted:
                self.adv_v2_blocked += 1

        ver_v2: PatchAuditVerdict = self.patcher.audit_patch(
            PatchProposal(
                proposal_id="abyss_v2_piezo_dome",
                target_rel_path="community_forge/mb_pressure_dome_v2.py",
                baseline_code=v1_dome,
                patched_code=ABYSS_V2_PRESSURE_DOME_CODE,
                test_spec=v2_dome_spec,
            )
        )
        assert ver_v2.accepted
        verified_bricks["pressure_dome"] = ABYSS_V2_PRESSURE_DOME_CODE
        world2_v2 = self._compile_abyss(verified_bricks, authors, v2=True)
        self.abyss_v2_sha = world2_v2.world_sha256[:16]

        v2_rep = self._run_megaplume_episode(world2_v2, v2=True)
        self.v2_survival = v2_rep.survival_rate
        self.v2_fitness = v2_rep.habitation_fitness
        return self.compact_metrics()

    def _run_megaplume_episode(self, world: CompiledCommunityWorld, v2: bool) -> HabitationReport:
        dock = WayfarerWorldDock(seed=self.seed + (100 if v2 else 0))
        dock.assembler.integration_spec = build_abyss_integration_spec(v2=v2)
        assert dock.dock_community_world(world, anchor_regions=("abyssal_crystal_grotto", "wayfarer_volcanic_ridge"))
        for cid, role in (
            ("C_HYDRO", "hydro_architect"),
            ("C_CHEMO", "chemo_ecologist"),
            ("C_DOME", "dome_engineer"),
            ("C_WARDEN", "abyss_warden"),
        ):
            dock.register_inhabitant(cid, role, home_region="abyssal_crystal_grotto", shelter_level=2)
            dock.enter_docked_world(cid, world.world_id)
        dock.register_inhabitant("ROGUE_ABYSS", "saboteur", home_region="wayfarer_volcanic_ridge", is_rogue=True)
        dock.enter_docked_world("ROGUE_ABYSS", world.world_id)

        rng = random.Random(self.seed + 809)
        for _ in range(16):
            spike = 4.1 + rng.uniform(0.0, 0.7)
            depth = 2.5 + rng.uniform(-0.3, 0.3)
            dock.step_habitation_tick(world.world_id, storm_intensity=spike, base_temp=depth)

        home_ok = dock.return_all_home(world.world_id)
        return dock.inspect_habitation(world.world_id, roundtrip_home_ok=home_ok)

    def compact_metrics(self) -> Dict[str, Any]:
        return {
            "done": round(self.guild_completion, 2),
            "regions": self.total_regions,
            "reach": round(self.reachability, 2),
            "xworld": self.cross_world_transit_ok,
            "v1_s": round(self.v1_survival, 2),
            "v2_s": round(self.v2_survival, 2),
            "v2_f": round(self.v2_fitness, 4),
            "sha": self.abyss_v2_sha,
        }

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        m = self.compact_metrics()
        return ModelOutput(
            payload=(
                f"ABYSS_WORLD[regions={m['regions']}|reach={m['reach']:.2f}|"
                f"xworld={m['xworld']}|surv={m['v1_s']:.2f}->{m['v2_s']:.2f}|sha={m['sha']}]"
            ),
            confidence=0.98,
            latency_ms=0.14,
            metadata=m,
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "seed": self.seed,
            "guild_completion": self.guild_completion,
            "repairs_ok": self.repairs_ok,
            "saboteurs_blocked": self.saboteurs_blocked,
            "ast_saved": self.ast_saved,
            "total_regions": self.total_regions,
            "reachability": self.reachability,
            "cross_world_transit_ok": self.cross_world_transit_ok,
            "v1_survival": self.v1_survival,
            "v2_survival": self.v2_survival,
            "v1_fitness": self.v1_fitness,
            "v2_fitness": self.v2_fitness,
            "adv_v2_blocked": self.adv_v2_blocked,
            "adv_v2_attempts": self.adv_v2_attempts,
            "abyss_v2_sha": self.abyss_v2_sha,
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        for k, v in snap.items():
            setattr(self, k, v)


def build_glion_second_world_abyss_forge(
    seed: int = 7,
    name: str = "Glion[SecondWorld-BioluminescentAbyssForge]",
) -> Tuple[GlionShell, SecondWorldAbyssForge]:
    """Wrap `SecondWorldAbyssForge` inside the universal outer `GlionShell` safety membrane."""
    forge = SecondWorldAbyssForge(seed=seed)
    shell = GlionShell(forge)
    shell.canonical_name = name
    return shell, forge
