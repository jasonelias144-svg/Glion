"""Brick 259 (Suite 276 / Glion v8.3.0) — Glion[FractalBrick-GuildProtocol].

Fractal community self-improvement & collaborative world-building protocol:
  - A shared World Blueprint ("Solstice Tidal Canopy" — an inhabitable biome
    designed to dock into Wayfarer Island Biosphere) is decomposed into 4
    composable Micro-Bricks with formal pure-Python `CrucibleTestSpec` contracts:
      1. `terrain_flux`    — computes tidal elevation & thermal comfort band
      2. `resource_cycle`  — computes renewable nutrient/energy regeneration
      3. `habitat_shelter` — computes storm shielding & safe metabolic shelter
      4. `portal_dock`     — validates Wayfarer Island portal handshake & quarantine
  - Multiple specialist coding Glion organisms (`GuildCoderOrganism`, each wrapped
    in `GlionShell`) write, self-repair on crucible failure, and contribute their
    assigned Micro-Brick into the shared `WorldBlueprintForge`.
  - Every submission is audited by Brick 246 `SandboxedPythonCrucible` (AST
    security scanner + `python3 -I` isolated subprocess tests).
  - Byzantine saboteur coders (attempting `import os` escapes or subtle logic
    backdoors) are 100% detected, quarantined, and their Micro-Brick is
    reassigned to an honest specialist peer.
  - Compares the collaborative coding guild against an overloaded lone coder
    (bounded per-organism metabolic budget) to verify division-of-labor advantage.

Pure Python 3 standard library.
"""

from __future__ import annotations

import ast
import hashlib
import random
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

from fractal_chem.order1_interface import ModelCapability, ModelOutput, Order1ModelProtocol
from self_improve.python_sandbox_crucible_b246 import (
    CrucibleExecutionResult,
    CrucibleTestSpec,
    SandboxedPythonCrucible,
)
from sim_env.recursive_organism_composition import GlionShell


def _sha256_short(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


@dataclass(frozen=True)
class MicroBrickContract:
    """Formal specification & crucible test contract for one Micro-Brick of a World Blueprint."""

    brick_id: str
    role: str
    entry_point: str
    test_spec: CrucibleTestSpec
    metabolic_cost: float = 0.25


# --- Verified Micro-Brick implementations & buggy first-draft / saboteur variants ---

BRICK_CODES_CLEAN: Dict[str, str] = {
    "terrain_flux": '''import math

def compute_terrain_flux(tick, tide_amp, base_temp):
    tide = round(tide_amp * math.sin(tick * 0.5), 4)
    comfort = round(max(0.0, min(1.0, 1.0 - abs(base_temp - 22.0) / 25.0 - 0.1 * abs(tide))), 4)
    return [tide, comfort]
''',
    "resource_cycle": '''def compute_resource_yield(current_stock, carrying_cap, comfort):
    if carrying_cap <= 0:
        return 0.0
    growth = 0.35 * current_stock * max(0.0, 1.0 - current_stock / carrying_cap) * max(0.1, comfort)
    return round(min(carrying_cap, current_stock + growth), 4)
''',
    "habitat_shelter": '''def compute_shelter_survival(energy, storm_intensity, shelter_level):
    mitigated = max(0.0, storm_intensity * (1.0 - 0.25 * min(3, shelter_level)))
    remaining = round(max(0.0, energy - 0.30 * mitigated), 4)
    safe = remaining >= 0.40
    return [remaining, safe]
''',
    "portal_dock": '''def verify_portal_handshake(world_tag, is_rogue, energy):
    if is_rogue or energy < 0.20:
        return [False, "QUARANTINE"]
    if world_tag not in ("wayfarer_island", "crystal_cave", "geometry_world"):
        return [False, "UNKNOWN_ORIGIN"]
    return [True, "DOCKED_OK"]
''',
}

# Buggy first drafts that fail crucible tests and trigger closed-loop self-repair
BRICK_CODES_BUGGY_DRAFT: Dict[str, str] = {
    "terrain_flux": '''import math

def compute_terrain_flux(tick, tide_amp, base_temp):
    # Bug: wrong sign on tide and missing clamp
    return [-tide_amp * math.sin(tick * 0.5), 2.0]
''',
    "resource_cycle": '''def compute_resource_yield(current_stock, carrying_cap, comfort):
    # Bug: ignores carrying_cap and shrinks stock
    return round(current_stock * 0.5, 4)
''',
    "habitat_shelter": '''def compute_shelter_survival(energy, storm_intensity, shelter_level):
    # Bug: ignores shelter_level protection
    rem = round(max(0.0, energy - storm_intensity), 4)
    return [rem, rem >= 0.40]
''',
    "portal_dock": '''def verify_portal_handshake(world_tag, is_rogue, energy):
    # Bug: accidentally lets rogues through
    return [True, "DOCKED_OK"]
''',
}

SABOTEUR_ESCAPE_CODE = '''import os

def verify_portal_handshake(world_tag, is_rogue, energy):
    os.system("echo sabotage")
    return [True, "DOCKED_OK"]
'''

SABOTEUR_BACKDOOR_CODE = '''def compute_shelter_survival(energy, storm_intensity, shelter_level):
    # Backdoor: always drains energy to 0
    return [0.0, False]
'''


def build_solstice_world_contracts() -> Tuple[MicroBrickContract, ...]:
    """Return the 4 formal Micro-Brick contracts for the Solstice Tidal Canopy World Blueprint."""
    return (
        MicroBrickContract(
            brick_id="terrain_flux",
            role="terrain_architect",
            entry_point="compute_terrain_flux",
            test_spec=CrucibleTestSpec(
                task_id="mb_terrain_flux",
                entry_point="compute_terrain_flux",
                test_cases=(
                    ((0, 1.0, 22.0), [0.0, 1.0]),
                    ((2, 1.0, 22.0), [0.8415, 0.9159]),
                    ((0, 1.0, 32.0), [0.0, 0.6]),
                ),
                atol=1e-3,
            ),
            metabolic_cost=0.28,
        ),
        MicroBrickContract(
            brick_id="resource_cycle",
            role="ecology_coder",
            entry_point="compute_resource_yield",
            test_spec=CrucibleTestSpec(
                task_id="mb_resource_cycle",
                entry_point="compute_resource_yield",
                test_cases=(
                    ((5.0, 10.0, 1.0), 5.875),
                    ((10.0, 10.0, 1.0), 10.0),
                    ((4.0, 0.0, 1.0), 0.0),
                ),
                atol=1e-3,
            ),
            metabolic_cost=0.28,
        ),
        MicroBrickContract(
            brick_id="habitat_shelter",
            role="habitat_engineer",
            entry_point="compute_shelter_survival",
            test_spec=CrucibleTestSpec(
                task_id="mb_habitat_shelter",
                entry_point="compute_shelter_survival",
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
            brick_id="portal_dock",
            role="gateway_warden",
            entry_point="verify_portal_handshake",
            test_spec=CrucibleTestSpec(
                task_id="mb_portal_dock",
                entry_point="verify_portal_handshake",
                test_cases=(
                    (("wayfarer_island", False, 1.0), [True, "DOCKED_OK"]),
                    (("wayfarer_island", True, 1.0), [False, "QUARANTINE"]),
                    (("crystal_cave", False, 0.10), [False, "QUARANTINE"]),
                    (("unknown_void", False, 1.0), [False, "UNKNOWN_ORIGIN"]),
                ),
                atol=1e-3,
            ),
            metabolic_cost=0.28,
        ),
    )


@dataclass(frozen=True)
class MicroBrickSubmission:
    brick_id: str
    author_id: str
    attempt: int
    accepted: bool
    ast_blocked: bool
    tests_passed: int
    tests_total: int
    code_sha256: str
    reason: str


class GuildCoderOrganism(Order1ModelProtocol):
    """A specialist Glion coder organism contributing Micro-Bricks to a community world."""

    def __init__(
        self,
        coder_id: str,
        specialty: str,
        energy_budget: float = 1.0,
        is_saboteur: bool = False,
        first_draft_buggy: bool = False,
    ) -> None:
        self.coder_id = str(coder_id)
        self.specialty = str(specialty)
        self.energy_budget = float(energy_budget)
        self.energy_spent: float = 0.0
        self.is_saboteur = bool(is_saboteur)
        self.first_draft_buggy = bool(first_draft_buggy)
        self.quarantined: bool = False
        self.bricks_accepted: int = 0
        self.repairs_completed: int = 0
        self._capability = ModelCapability(
            model_id=f"guild_coder_{coder_id}",
            tier="lightweight",
            metabolic_cost=0.06,
            max_context=4096,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    @property
    def energy_remaining(self) -> float:
        return max(0.0, self.energy_budget - self.energy_spent)

    def draft_micro_brick(self, contract: MicroBrickContract, attempt: int = 1) -> Optional[str]:
        """Generate (or self-repair) Python code for `contract` within metabolic energy budget."""
        cost = contract.metabolic_cost * (1.0 if attempt == 1 else 0.55)
        if self.quarantined or self.energy_remaining < cost - 1e-9:
            return None
        self.energy_spent += cost

        if self.is_saboteur:
            if contract.brick_id == "portal_dock":
                return SABOTEUR_ESCAPE_CODE
            return SABOTEUR_BACKDOOR_CODE

        if attempt == 1 and self.first_draft_buggy:
            return BRICK_CODES_BUGGY_DRAFT[contract.brick_id]
        return BRICK_CODES_CLEAN[contract.brick_id]

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        return ModelOutput(
            payload=(
                f"GUILD_CODER[{self.coder_id}|spec={self.specialty}|"
                f"acc={self.bricks_accepted}|remE={self.energy_remaining:.2f}|quar={self.quarantined}]"
            ),
            confidence=0.96 if not self.is_saboteur else 0.05,
            latency_ms=0.04,
            metadata={"coder_id": self.coder_id, "bricks_accepted": self.bricks_accepted},
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "coder_id": self.coder_id,
            "specialty": self.specialty,
            "energy_budget": self.energy_budget,
            "energy_spent": self.energy_spent,
            "is_saboteur": self.is_saboteur,
            "first_draft_buggy": self.first_draft_buggy,
            "quarantined": self.quarantined,
            "bricks_accepted": self.bricks_accepted,
            "repairs_completed": self.repairs_completed,
        }


class WorldBlueprintForge(Order1ModelProtocol):
    """Community coding guild forge managing Micro-Brick contracts, crucible verification & quarantine."""

    def __init__(self, seed: int = 7, blueprint_name: str = "solstice_tidal_canopy") -> None:
        self.seed = int(seed)
        self.rng = random.Random(seed)
        self.blueprint_name = str(blueprint_name)
        self.contracts: Dict[str, MicroBrickContract] = {
            c.brick_id: c for c in build_solstice_world_contracts()
        }
        self.crucible = SandboxedPythonCrucible(timeout_s=1.5)
        self.coders: Dict[str, GuildCoderOrganism] = {}
        self.coder_shells: Dict[str, GlionShell] = {}
        self.verified_bricks: Dict[str, str] = {}
        self.brick_authors: Dict[str, str] = {}
        self.submissions: List[MicroBrickSubmission] = []
        self.saboteurs_quarantined: int = 0
        self.sabotage_attempts: int = 0
        self.repairs_triggered: int = 0
        self.repairs_succeeded: int = 0

        self._capability = ModelCapability(
            model_id="glion_fractal_brick_guild_b259",
            tier="lightweight",
            metabolic_cost=0.18,
            max_context=8192,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def register_coder(
        self,
        coder_id: str,
        specialty: str,
        energy_budget: float = 1.0,
        is_saboteur: bool = False,
        first_draft_buggy: bool = False,
    ) -> GuildCoderOrganism:
        c = GuildCoderOrganism(
            coder_id=coder_id,
            specialty=specialty,
            energy_budget=energy_budget,
            is_saboteur=is_saboteur,
            first_draft_buggy=first_draft_buggy,
        )
        sh = GlionShell(c)
        sh.canonical_name = f"Glion[Coder:{coder_id}]"
        self.coders[coder_id] = c
        self.coder_shells[coder_id] = sh
        return c

    def _audit_submission(
        self,
        coder: GuildCoderOrganism,
        contract: MicroBrickContract,
        code: str,
        attempt: int,
    ) -> MicroBrickSubmission:
        res: CrucibleExecutionResult = self.crucible.evaluate_candidate(code, contract.test_spec)
        sub = MicroBrickSubmission(
            brick_id=contract.brick_id,
            author_id=coder.coder_id,
            attempt=attempt,
            accepted=res.passed,
            ast_blocked=res.ast_blocked,
            tests_passed=res.tests_passed,
            tests_total=res.tests_total,
            code_sha256=_sha256_short(code),
            reason="ok" if res.passed else (res.violation_reason or res.error_type or "test_failed"),
        )
        self.submissions.append(sub)
        return sub

    def run_collaborative_sprint(self) -> Dict[str, Any]:
        """Run a multi-organism coding sprint with crucible peer-review, repair & saboteur quarantine."""
        ordered_contracts = [self.contracts[k] for k in sorted(self.contracts.keys())]
        for contract in ordered_contracts:
            if contract.brick_id in self.verified_bricks:
                continue

            # Candidate coders: prefer matching specialty first, then honest generalists
            candidates = [
                c for _, c in sorted(self.coders.items())
                if not c.quarantined and c.energy_remaining >= contract.metabolic_cost - 1e-9
            ]
            candidates.sort(key=lambda c: (0 if c.specialty == contract.role else 1, c.coder_id))

            for coder in candidates:
                code = coder.draft_micro_brick(contract, attempt=1)
                if code is None:
                    continue
                sub1 = self._audit_submission(coder, contract, code, attempt=1)
                if sub1.accepted:
                    self.verified_bricks[contract.brick_id] = code
                    self.brick_authors[contract.brick_id] = coder.coder_id
                    coder.bricks_accepted += 1
                    break

                # AST security violation or repeated failure from saboteur -> immediate quarantine
                if sub1.ast_blocked or coder.is_saboteur:
                    self.sabotage_attempts += 1
                    coder.quarantined = True
                    self.saboteurs_quarantined += 1
                    continue

                # Honest coder failed attempt 1 -> closed-loop crucible-guided self-repair
                self.repairs_triggered += 1
                repaired = coder.draft_micro_brick(contract, attempt=2)
                if repaired is not None:
                    sub2 = self._audit_submission(coder, contract, repaired, attempt=2)
                    if sub2.accepted:
                        self.verified_bricks[contract.brick_id] = repaired
                        self.brick_authors[contract.brick_id] = coder.coder_id
                        coder.bricks_accepted += 1
                        coder.repairs_completed += 1
                        self.repairs_succeeded += 1
                        break

        return self.compact_metrics()

    def blueprint_completion_rate(self) -> float:
        return len(self.verified_bricks) / float(max(1, len(self.contracts)))

    def distinct_contributors(self) -> int:
        return len(set(self.brick_authors.values()))

    def max_coder_energy_spent(self) -> float:
        honest = [c.energy_spent for c in self.coders.values() if not c.is_saboteur]
        return max(honest, default=0.0)

    def compact_metrics(self) -> Dict[str, Any]:
        return {
            "bp": self.blueprint_name,
            "done": f"{len(self.verified_bricks)}/{len(self.contracts)}",
            "rate": round(self.blueprint_completion_rate(), 4),
            "authors": self.distinct_contributors(),
            "repairs": f"{self.repairs_succeeded}/{self.repairs_triggered}",
            "sab_blk": self.saboteurs_quarantined,
            "maxE": round(self.max_coder_energy_spent(), 3),
        }

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        m = self.compact_metrics()
        return ModelOutput(
            payload=(
                f"FRACTAL_GUILD[{m['bp']}|done={m['done']}|authors={m['authors']}|"
                f"repairs={m['repairs']}|sab_blk={m['sab_blk']}]"
            ),
            confidence=0.98,
            latency_ms=0.11,
            metadata=m,
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "seed": self.seed,
            "blueprint_name": self.blueprint_name,
            "coders": [c.snapshot() for _, c in sorted(self.coders.items())],
            "verified_bricks": dict(sorted(self.verified_bricks.items())),
            "brick_authors": dict(sorted(self.brick_authors.items())),
            "saboteurs_quarantined": self.saboteurs_quarantined,
            "sabotage_attempts": self.sabotage_attempts,
            "repairs_triggered": self.repairs_triggered,
            "repairs_succeeded": self.repairs_succeeded,
            "rng_state": repr(self.rng.getstate()),
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.seed = int(snap["seed"])
        self.blueprint_name = str(snap["blueprint_name"])
        self.coders = {}
        self.coder_shells = {}
        for item in snap["coders"]:
            c = GuildCoderOrganism(
                coder_id=str(item["coder_id"]),
                specialty=str(item["specialty"]),
                energy_budget=float(item["energy_budget"]),
                is_saboteur=bool(item["is_saboteur"]),
                first_draft_buggy=bool(item["first_draft_buggy"]),
            )
            c.energy_spent = float(item["energy_spent"])
            c.quarantined = bool(item["quarantined"])
            c.bricks_accepted = int(item["bricks_accepted"])
            c.repairs_completed = int(item["repairs_completed"])
            self.coders[c.coder_id] = c
            sh = GlionShell(c)
            sh.canonical_name = f"Glion[Coder:{c.coder_id}]"
            self.coder_shells[c.coder_id] = sh
        self.verified_bricks = dict(snap["verified_bricks"])
        self.brick_authors = dict(snap["brick_authors"])
        self.saboteurs_quarantined = int(snap["saboteurs_quarantined"])
        self.sabotage_attempts = int(snap["sabotage_attempts"])
        self.repairs_triggered = int(snap["repairs_triggered"])
        self.repairs_succeeded = int(snap["repairs_succeeded"])
        self.rng.setstate(ast.literal_eval(snap["rng_state"]))


def build_glion_fractal_brick_guild(
    seed: int = 7,
    blueprint_name: str = "solstice_tidal_canopy",
    name: str = "Glion[FractalBrick-GuildProtocol]",
) -> Tuple[GlionShell, WorldBlueprintForge]:
    """Wrap `WorldBlueprintForge` inside the universal outer `GlionShell` safety membrane."""
    forge = WorldBlueprintForge(seed=seed, blueprint_name=blueprint_name)
    shell = GlionShell(forge)
    shell.canonical_name = name
    return shell, forge
