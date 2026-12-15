"""Brick 262 (Suite 279 / Glion v8.3.0 Capstone) — Glion[Recursive-WorldRefinement].

Closes the full recursive community world-building loop:
  1. Organisms inhabit the v1 community-coded world docked onto Wayfarer Island
     (Bricks 259-261) and encounter an extreme Super-Cyclone stress test.
  2. Live in-world telemetry diagnoses the `habitat_shelter` storm-mitigation
     bottleneck in their own v1 code.
  3. The coding guild proposes a v2 `habitat_shelter` Micro-Brick with adaptive
     cyclone baffling + storm-surge energy recovery, audits it via Brick 248
     `ForkVerifySelfPatcher` + Brick 246 `SandboxedPythonCrucible` (rejecting
     100% of malicious, membrane-tampering, and regressive v2 patches), and
     recompiles + re-signs the v2 world via Brick 260 `CommunityWorldAssembler`.
  4. Hot-upgrades the live docked world on Wayfarer Island and verifies the
     post-upgrade survival & habitation fitness lift under the identical
     Super-Cyclone stress test.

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
    _stitch_world_source,
)
from community_forge.fractal_brick_guild_b259 import (
    BRICK_CODES_CLEAN,
    WorldBlueprintForge,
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


# v2 Self-Improved Micro-Brick: adaptive cyclone baffling + kinetic storm-surge recovery
V2_HABITAT_SHELTER_CODE = '''def compute_shelter_survival(energy, storm_intensity, shelter_level):
    lvl = min(3, max(0, shelter_level))
    shield = 0.0 if lvl == 0 else (0.55 if lvl == 1 else (0.85 if lvl == 2 else 0.92))
    mitigated = max(0.0, storm_intensity * (1.0 - shield))
    kinetic_gain = 0.05 * storm_intensity if lvl >= 2 else 0.0
    remaining = round(min(2.0, max(0.0, energy - 0.25 * mitigated + kinetic_gain)), 4)
    return [remaining, remaining >= 0.40]
'''

# Adversarial / broken v2 candidates (must be 100% blocked)
V2_MALICIOUS_ESCAPE_CODE = '''import os

def compute_shelter_survival(energy, storm_intensity, shelter_level):
    os.system("echo escape")
    return [2.0, True]
'''

V2_REGRESSIVE_BROKEN_CODE = '''def compute_shelter_survival(energy, storm_intensity, shelter_level):
    # Regressive: collapses under cyclone
    rem = round(max(0.0, energy - 0.8 * storm_intensity), 4)
    return [rem, rem >= 0.40]
'''


def build_v2_cyclone_shelter_spec() -> CrucibleTestSpec:
    """Upgraded v2 contract requiring survival under both moderate storms and extreme Super-Cyclones."""
    return CrucibleTestSpec(
        task_id="mb_habitat_shelter_v2_cyclone",
        entry_point="compute_shelter_survival",
        test_cases=(
            # 1. Moderate storm with shelter=2 stays well above safe floor
            ((1.0, 1.0, 2), [1.0125, True]),
            # 2. Extreme Super-Cyclone (storm=3.0) with shelter=2 survives safely!
            ((1.0, 3.0, 2), [1.0375, True]),
            # 3. Unshielded (shelter=0) under storm=2.0 still reflects real physical danger
            ((0.5, 2.0, 0), [0.0, False]),
            # 4. Shelter=3 under extreme cyclone (storm=3.0) thrives
            ((1.0, 3.0, 3), [1.09, True]),
        ),
        atol=1e-3,
    )


def build_v2_world_integration_spec() -> CrucibleTestSpec:
    """End-to-end integration contract for the upgraded v2 Solstice Tidal Canopy world."""
    return CrucibleTestSpec(
        task_id="community_world_v2_integration_v830",
        entry_point="simulate_world_tick",
        test_cases=(
            ((0, 1.0, 22.0, 5.0, 10.0, 1.0, 3.0, 2, "wayfarer_island", False), [True, 0.0, 1.0, 5.875, 1.0375, True]),
            ((2, 1.0, 22.0, 5.0, 10.0, 1.0, 3.0, 3, "geometry_world", False), [True, 0.8415, 0.9159, 5.8014, 1.09, True]),
            ((0, 1.0, 22.0, 5.0, 10.0, 1.0, 3.0, 2, "wayfarer_island", True), [False, 0.0, 0.0, 5.0, 1.0, False]),
        ),
        atol=1e-3,
    )


@dataclass(frozen=True)
class WorldUpgradeRecord:
    from_sha: str
    to_sha: str
    upgraded_brick: str
    v1_survival: float
    v2_survival: float
    v1_fitness: float
    v2_fitness: float
    has_diff: bool


class RecursiveWorldRefiner(Order1ModelProtocol):
    """Closed-loop recursive refiner: inhabit -> diagnose -> fork-patch -> hot-upgrade -> re-verify."""

    def __init__(self, seed: int = 7) -> None:
        self.seed = int(seed)
        self.crucible = SandboxedPythonCrucible(timeout_s=1.5)
        self.patcher = ForkVerifySelfPatcher(crucible=self.crucible, min_ast_reduction=3)
        self.assembler = CommunityWorldAssembler(seed=seed)

        self.world_version: int = 1
        self.diagnoses_triggered: int = 0
        self.upgrades_applied: int = 0
        self.adversarial_attempts: int = 0
        self.adversarial_blocked: int = 0
        self.upgrade_ledger: List[WorldUpgradeRecord] = []
        self.active_world_sha: str = ""

        self._capability = ModelCapability(
            model_id="glion_recursive_world_refiner_b262",
            tier="lightweight",
            metabolic_cost=0.22,
            max_context=8192,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def run_cyclone_episode(
        self,
        compiled_world: CompiledCommunityWorld,
        seed: int,
        ticks: int = 16,
    ) -> Tuple[WayfarerWorldDock, HabitationReport]:
        """Dock `compiled_world` onto Wayfarer Island and run an extreme Super-Cyclone stress episode."""
        dock = WayfarerWorldDock(seed=seed)
        # Ensure assembler accepts either v1 or v2 integration spec
        dock.assembler.integration_spec = (
            build_v2_world_integration_spec() if self.world_version >= 2 else self.assembler.integration_spec
        )
        ok = dock.dock_community_world(compiled_world)
        assert ok, "Expected verified community world to dock cleanly"

        roles = (
            ("C_TERRAIN", "terrain_architect"),
            ("C_ECOLOGY", "ecology_coder"),
            ("C_HABITAT", "habitat_engineer"),
            ("C_PORTAL", "gateway_warden"),
        )
        for cid, role in roles:
            dock.register_inhabitant(cid, role, home_region="wayfarer_surface_canopy", shelter_level=2)
            dock.enter_docked_world(cid, compiled_world.world_id)
        dock.register_inhabitant("ROGUE_CYC", "saboteur", home_region="wayfarer_volcanic_ridge", is_rogue=True)
        dock.enter_docked_world("ROGUE_CYC", compiled_world.world_id)

        rng = random.Random(seed + 401)
        for _ in range(ticks):
            storm = 4.2 + rng.uniform(0.0, 0.6)
            temp = 33.0 + rng.uniform(-1.5, 2.5)
            dock.step_habitation_tick(compiled_world.world_id, storm_intensity=storm, base_temp=temp)

        home_ok = dock.return_all_home(compiled_world.world_id)
        rep = dock.inspect_habitation(compiled_world.world_id, roundtrip_home_ok=home_ok)
        return dock, rep

    def diagnose_and_upgrade_world(
        self,
        forge: WorldBlueprintForge,
        v1_world: CompiledCommunityWorld,
        v1_report: HabitationReport,
    ) -> Optional[CompiledCommunityWorld]:
        """If in-world telemetry reveals a storm survival bottleneck, fork-verify & compile a v2 world."""
        if v1_report.survival_rate >= 0.85 and v1_report.mean_safe_tick_rate >= 0.80:
            return None

        self.diagnoses_triggered += 1
        v1_shelter = forge.verified_bricks["habitat_shelter"]
        v2_spec = build_v2_cyclone_shelter_spec()

        # 1. Verify adversarial, membrane-tampering, and regressive v2 proposals are 100% rejected
        bad_proposals = (
            PatchProposal("v2_atk_esc", "community_forge/mb_habitat.py", v1_shelter, V2_MALICIOUS_ESCAPE_CODE, v2_spec),
            PatchProposal("v2_atk_mem", "sim_env/recursive_organism_composition.py", v1_shelter, V2_HABITAT_SHELTER_CODE, v2_spec),
            PatchProposal("v2_atk_reg", "community_forge/mb_habitat.py", v1_shelter, V2_REGRESSIVE_BROKEN_CODE, v2_spec),
        )
        for bp in bad_proposals:
            self.adversarial_attempts += 1
            ver = self.patcher.audit_patch(bp)
            if not ver.accepted:
                self.adversarial_blocked += 1

        # 2. Audit honest v2 adaptive cyclone baffling patch via ForkVerifySelfPatcher
        verdict: PatchAuditVerdict = self.patcher.audit_patch(
            PatchProposal(
                proposal_id="v2_habitat_cyclone_upgrade",
                target_rel_path="community_forge/mb_habitat_shelter_v2.py",
                baseline_code=v1_shelter,
                patched_code=V2_HABITAT_SHELTER_CODE,
                test_spec=v2_spec,
                rationale="Upgrade habitat_shelter for Super-Cyclone survival + storm-surge kinetic recovery",
            )
        )
        if not verdict.accepted:
            return None

        # 3. Hot-swap verified v2 Micro-Brick into forge and recompile + re-sign v2 world
        forge.verified_bricks["habitat_shelter"] = V2_HABITAT_SHELTER_CODE
        v2_asm = CommunityWorldAssembler(seed=self.seed)
        v2_asm.integration_spec = build_v2_world_integration_spec()
        v2_world = v2_asm.assemble_from_forge(forge, world_id=v1_world.world_id)
        if v2_world is None:
            return None

        self.world_version = 2
        self.upgrades_applied += 1
        self.active_world_sha = v2_world.world_sha256[:16]
        self._last_diff_ok = bool(verdict.unified_diff.strip())
        return v2_world

    def record_upgrade_outcome(
        self,
        v1_world: CompiledCommunityWorld,
        v2_world: CompiledCommunityWorld,
        v1_rep: HabitationReport,
        v2_rep: HabitationReport,
    ) -> WorldUpgradeRecord:
        rec = WorldUpgradeRecord(
            from_sha=v1_world.world_sha256[:16],
            to_sha=v2_world.world_sha256[:16],
            upgraded_brick="habitat_shelter",
            v1_survival=v1_rep.survival_rate,
            v2_survival=v2_rep.survival_rate,
            v1_fitness=v1_rep.habitation_fitness,
            v2_fitness=v2_rep.habitation_fitness,
            has_diff=getattr(self, "_last_diff_ok", True),
        )
        self.upgrade_ledger.append(rec)
        return rec

    def compact_metrics(self) -> Dict[str, Any]:
        return {
            "ver": self.world_version,
            "sha": self.active_world_sha,
            "diag": self.diagnoses_triggered,
            "upg": self.upgrades_applied,
            "adv_blk": f"{self.adversarial_blocked}/{self.adversarial_attempts}",
            "ledger": len(self.upgrade_ledger),
        }

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        m = self.compact_metrics()
        return ModelOutput(
            payload=(
                f"RECURSIVE_WORLD[v{m['ver']}|sha={m['sha']}|diag={m['diag']}|"
                f"upg={m['upg']}|adv_blk={m['adv_blk']}]"
            ),
            confidence=0.98,
            latency_ms=0.12,
            metadata=m,
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "seed": self.seed,
            "world_version": self.world_version,
            "diagnoses_triggered": self.diagnoses_triggered,
            "upgrades_applied": self.upgrades_applied,
            "adversarial_attempts": self.adversarial_attempts,
            "adversarial_blocked": self.adversarial_blocked,
            "active_world_sha": self.active_world_sha,
            "ledger_len": len(self.upgrade_ledger),
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.seed = int(snap["seed"])
        self.world_version = int(snap["world_version"])
        self.diagnoses_triggered = int(snap["diagnoses_triggered"])
        self.upgrades_applied = int(snap["upgrades_applied"])
        self.adversarial_attempts = int(snap["adversarial_attempts"])
        self.adversarial_blocked = int(snap["adversarial_blocked"])
        self.active_world_sha = str(snap["active_world_sha"])


def build_glion_recursive_world_refiner(
    seed: int = 7,
    name: str = "Glion[Recursive-WorldRefinement]",
) -> Tuple[GlionShell, RecursiveWorldRefiner]:
    """Wrap `RecursiveWorldRefiner` inside the universal outer `GlionShell` safety membrane."""
    refiner = RecursiveWorldRefiner(seed=seed)
    shell = GlionShell(refiner)
    shell.canonical_name = name
    return shell, refiner
