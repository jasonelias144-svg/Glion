"""Brick 264 (Suite 281 / Glion v8.3.0) — Glion[CommunityWorld-EnrichmentAndFauna].

Directs the collaborative Glion coding guild to enrich the ALREADY-EXISTING
worlds across the 11-region Wayfarer Island Biosphere ecosystem with new
organisms (such as flocking birds and bioluminescent lantern jellies) and new
cross-world ecological/functional layers:

  1. `canopy_flock_birds`      -> Sky-Wayfarer flocking birds for Wayfarer Surface
                                  Canopy & Solstice Tidal Canopy (cohesive gliding
                                  + cross-region seed dispersal).
  2. `crystal_resonance_chimes`-> Acoustic harmonic resonance coupling bird song
                                  with stacked underground/underwater cave crystals.
  3. `abyss_lantern_jellies`   -> Bioluminescent lantern jellies for Bioluminescent
                                  Thermal Abyss (illumination + micro-nutrient bloom).
  4. `geo_pollinator_drones`   -> Polyhedral geometric symbiotes for the 3D Living
                                  Geometry World (accelerated edge repair & sync).

All 4 Micro-Bricks are drafted by specialist coders, self-repaired on crucible
failure, saboteur-screened, MDL-audited via Brick 248 `ForkVerifySelfPatcher`,
and deployed directly into the existing 11-region ecosystem to measure the
before-vs-after Biosphere Vitality lift.

Pure Python 3 standard library.
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from community_forge.fractal_brick_guild_b259 import (
    GuildCoderOrganism,
    MicroBrickContract,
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


ENRICHMENT_BRICKS: Tuple[str, ...] = (
    "canopy_flock_birds",
    "crystal_resonance_chimes",
    "abyss_lantern_jellies",
    "geo_pollinator_drones",
)

ENRICH_CODE_CLEAN: Dict[str, str] = {
    "canopy_flock_birds": '''import math

def simulate_bird_flock(bird_count, wind_speed, seed_density):
    if bird_count <= 0:
        return [0.0, 0.0]
    cohesion = round(min(1.0, 0.55 + 0.04 * bird_count - 0.05 * max(0.0, wind_speed - 2.0)), 4)
    dispersal = round(min(1.0, seed_density * (0.25 + 0.05 * bird_count) * max(0.2, cohesion)), 4)
    return [max(0.0, cohesion), max(0.0, dispersal)]
''',
    "crystal_resonance_chimes": '''def compute_crystal_harmonics(crystal_layers, song_coherence):
    if crystal_layers <= 0:
        return 0.0
    amp = min(1.0, 0.35 + 0.12 * crystal_layers + 0.25 * max(0.0, song_coherence))
    return round(amp, 4)
''',
    "abyss_lantern_jellies": '''def compute_jelly_bioluminescence(jelly_count, vent_heat, mineral_stock):
    if jelly_count <= 0 or mineral_stock <= 0:
        return [0.0, 0.0]
    glow = round(min(1.0, 0.30 + 0.05 * jelly_count + 0.15 * min(2.0, vent_heat)), 4)
    bloom = round(min(1.0, 0.20 + 0.04 * jelly_count * min(1.0, mineral_stock / 5.0)), 4)
    return [glow, bloom]
''',
    "geo_pollinator_drones": '''def compute_geo_symbiote_repair(damaged_edges, symbiote_count, law_gen):
    if damaged_edges <= 0:
        return [0, 1.0]
    repaired = min(damaged_edges, max(1, symbiote_count // 2 + law_gen))
    recovery = round(repaired / float(damaged_edges), 4)
    return [repaired, recovery]
''',
}

ENRICH_CODE_BUGGY: Dict[str, str] = {
    "canopy_flock_birds": '''def simulate_bird_flock(bird_count, wind_speed, seed_density):
    return [0.0, -1.0]
''',
    "crystal_resonance_chimes": '''def compute_crystal_harmonics(crystal_layers, song_coherence):
    return -0.5
''',
    "abyss_lantern_jellies": '''def compute_jelly_bioluminescence(jelly_count, vent_heat, mineral_stock):
    return [0.0, 0.0]
''',
    "geo_pollinator_drones": '''def compute_geo_symbiote_repair(damaged_edges, symbiote_count, law_gen):
    return [0, 0.0]
''',
}

ENRICH_SABOTEUR_ESCAPE = '''import os

def simulate_bird_flock(bird_count, wind_speed, seed_density):
    os.system("echo bird_escape")
    return [1.0, 1.0]
'''


def build_enrichment_contracts() -> Tuple[MicroBrickContract, ...]:
    return (
        MicroBrickContract(
            brick_id="canopy_flock_birds",
            role="avian_biologist",
            entry_point="simulate_bird_flock",
            test_spec=CrucibleTestSpec(
                task_id="mb_canopy_flock_birds",
                entry_point="simulate_bird_flock",
                test_cases=(
                    ((10, 1.5, 1.0), [0.95, 0.7125]),
                    ((0, 1.5, 1.0), [0.0, 0.0]),
                ),
                atol=1e-3,
            ),
            metabolic_cost=0.25,
        ),
        MicroBrickContract(
            brick_id="crystal_resonance_chimes",
            role="acoustic_crystallographer",
            entry_point="compute_crystal_harmonics",
            test_spec=CrucibleTestSpec(
                task_id="mb_crystal_resonance_chimes",
                entry_point="compute_crystal_harmonics",
                test_cases=(
                    ((4, 0.95), 1.0),
                    ((2, 0.60), 0.74),
                    ((0, 1.0), 0.0),
                ),
                atol=1e-3,
            ),
            metabolic_cost=0.25,
        ),
        MicroBrickContract(
            brick_id="abyss_lantern_jellies",
            role="abyssal_biologist",
            entry_point="compute_jelly_bioluminescence",
            test_spec=CrucibleTestSpec(
                task_id="mb_abyss_lantern_jellies",
                entry_point="compute_jelly_bioluminescence",
                test_cases=(
                    ((12, 1.5, 6.0), [1.0, 0.68]),
                    ((0, 1.5, 6.0), [0.0, 0.0]),
                ),
                atol=1e-3,
            ),
            metabolic_cost=0.25,
        ),
        MicroBrickContract(
            brick_id="geo_pollinator_drones",
            role="geo_symbiote_architect",
            entry_point="compute_geo_symbiote_repair",
            test_spec=CrucibleTestSpec(
                task_id="mb_geo_pollinator_drones",
                entry_point="compute_geo_symbiote_repair",
                test_cases=(
                    ((4, 6, 2), [4, 1.0]),
                    ((0, 4, 2), [0, 1.0]),
                ),
                atol=1e-3,
            ),
            metabolic_cost=0.25,
        ),
    )


def _strip_import_math(code: str) -> str:
    return "\n".join(ln for ln in code.splitlines() if ln.strip() != "import math").strip()


def _stitch_enrichment_pack(bricks: Dict[str, str], compact: bool = False) -> str:
    parts = ["import math", ""]
    for bid in ENRICHMENT_BRICKS:
        parts.append(_strip_import_math(bricks[bid]))
        parts.append("")
    if not compact:
        parts.append(
            '''def evaluate_enriched_biosphere_tick(birds, wind, seeds, layers, jellies, heat, minerals, damaged, symbiotes, law_gen):
    flock_res = simulate_bird_flock(birds, wind, seeds)
    cohesion_v = flock_res[0]
    dispersal_v = flock_res[1]
    cave_amp_v = compute_crystal_harmonics(layers, cohesion_v)
    jelly_res = compute_jelly_bioluminescence(jellies, heat, minerals)
    glow_v = jelly_res[0]
    bloom_v = jelly_res[1]
    geo_res = compute_geo_symbiote_repair(damaged, symbiotes, law_gen)
    repaired_v = geo_res[0]
    recovery_v = geo_res[1]
    canopy_score = 0.5 * cohesion_v + 0.5 * dispersal_v
    abyss_score = 0.5 * glow_v + 0.5 * bloom_v
    vitality = round(0.25 * canopy_score + 0.25 * cave_amp_v + 0.25 * abyss_score + 0.25 * recovery_v, 4)
    return [round(canopy_score, 4), cave_amp_v, round(abyss_score, 4), recovery_v, vitality]
'''
        )
    else:
        parts.append(
            '''def evaluate_enriched_biosphere_tick(birds, wind, seeds, layers, jellies, heat, minerals, damaged, symbiotes, law_gen):
    coh, disp = simulate_bird_flock(birds, wind, seeds)
    cave_amp = compute_crystal_harmonics(layers, coh)
    glow, bloom = compute_jelly_bioluminescence(jellies, heat, minerals)
    _, rec = compute_geo_symbiote_repair(damaged, symbiotes, law_gen)
    canopy = 0.5 * (coh + disp)
    abyss = 0.5 * (glow + bloom)
    return [round(canopy, 4), cave_amp, round(abyss, 4), rec, round(0.25 * (canopy + cave_amp + abyss + rec), 4)]
'''
        )
    return "\n".join(parts)


def build_enrichment_integration_spec() -> CrucibleTestSpec:
    return CrucibleTestSpec(
        task_id="biosphere_enrichment_pack_v830",
        entry_point="evaluate_enriched_biosphere_tick",
        test_cases=(
            ((12, 1.5, 1.0, 4, 15, 1.5, 6.0, 4, 6, 2), [0.925, 1.0, 0.9, 1.0, 0.9562]),
            ((0, 1.5, 1.0, 0, 0, 1.5, 6.0, 4, 0, 0), [0.0, 0.0, 0.0, 0.25, 0.0625]),
        ),
        atol=1e-3,
    )


def _safe_math_import(name: str, globals=None, locals=None, fromlist=(), level: int = 0):
    if name == "math" and level == 0:
        return math
    raise ImportError(f"Blocked import: {name}")


def _exec_enrichment_pack(code: str, *args: Any) -> List[float]:
    ns: Dict[str, Any] = {
        "__builtins__": {
            "abs": abs, "min": min, "max": max, "round": round,
            "float": float, "int": int, "bool": bool, "__import__": _safe_math_import,
        },
        "math": math,
    }
    exec(compile(code, "<biosphere_enrichment_pack>", "exec"), ns, ns)
    return ns["evaluate_enriched_biosphere_tick"](*args)


class EnrichmentGuildCoder(GuildCoderOrganism):
    def draft_micro_brick(self, contract: MicroBrickContract, attempt: int = 1) -> Optional[str]:
        cost = contract.metabolic_cost * (1.0 if attempt == 1 else 0.55)
        if self.quarantined or self.energy_remaining < cost - 1e-9:
            return None
        self.energy_spent += cost
        if self.is_saboteur:
            return ENRICH_SABOTEUR_ESCAPE if contract.brick_id == "canopy_flock_birds" else ENRICH_CODE_BUGGY[contract.brick_id]
        if attempt == 1 and self.first_draft_buggy:
            return ENRICH_CODE_BUGGY[contract.brick_id]
        return ENRICH_CODE_CLEAN[contract.brick_id]


class CommunityWorldEnrichmentForge(Order1ModelProtocol):
    """Guild forge adding new fauna (birds, lantern jellies) & functions into existing Glion worlds."""

    def __init__(self, seed: int = 7) -> None:
        self.seed = int(seed)
        self.crucible = SandboxedPythonCrucible(timeout_s=1.5)
        self.patcher = ForkVerifySelfPatcher(crucible=self.crucible, min_ast_reduction=5)
        self.contracts: Dict[str, MicroBrickContract] = {c.brick_id: c for c in build_enrichment_contracts()}

        self.bricks_verified: int = 0
        self.repairs_ok: int = 0
        self.saboteurs_blocked: int = 0
        self.ast_saved: int = 0
        self.membrane_blocked: bool = False
        self.baseline_vitality: float = 0.0
        self.enriched_vitality: float = 0.0
        self.worlds_improved: int = 0
        self.pack_sha: str = ""

        self._capability = ModelCapability(
            model_id="glion_community_world_enrichment_b264",
            tier="lightweight",
            metabolic_cost=0.20,
            max_context=8192,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def run_enrichment_sprint(self) -> Dict[str, Any]:
        coders = [
            EnrichmentGuildCoder("A_SAB_BIRDS", "avian_biologist", energy_budget=0.80, is_saboteur=True),
            EnrichmentGuildCoder("A_SAB_JELLY", "abyssal_biologist", energy_budget=0.80, is_saboteur=True),
            EnrichmentGuildCoder("C_BIRDS", "avian_biologist", energy_budget=0.80, first_draft_buggy=True),
            EnrichmentGuildCoder("C_CHIMES", "acoustic_crystallographer", energy_budget=0.80),
            EnrichmentGuildCoder("C_JELLIES", "abyssal_biologist", energy_budget=0.80, first_draft_buggy=True),
            EnrichmentGuildCoder("C_SYMBIOTE", "geo_symbiote_architect", energy_budget=0.80),
        ]
        verified: Dict[str, str] = {}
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
                    verified[bid] = code
                    break
                if res1.ast_blocked or coder.is_saboteur:
                    coder.quarantined = True
                    self.saboteurs_blocked += 1
                    continue
                repaired = coder.draft_micro_brick(contract, attempt=2)
                if repaired is not None and self.crucible.evaluate_candidate(repaired, contract.test_spec).passed:
                    verified[bid] = repaired
                    self.repairs_ok += 1
                    break

        self.bricks_verified = len(verified)
        raw = _stitch_enrichment_pack(verified, compact=False)
        compact = _stitch_enrichment_pack(verified, compact=True)
        spec = build_enrichment_integration_spec()

        # Verify membrane protection
        mem_ver = self.patcher.audit_patch(
            PatchProposal("enrich_atk_mem", "sim_env/recursive_organism_composition.py", raw, compact, spec)
        )
        self.membrane_blocked = (not mem_ver.accepted) and mem_ver.membrane_blocked

        ver = self.patcher.audit_patch(
            PatchProposal("enrich_mdl_pack", "community_forge/compiled_enrichment_pack.py", raw, compact, spec)
        )
        assert ver.accepted, f"Enrichment MDL audit failed: {ver.reason}"
        self.ast_saved = max(0, ver.baseline_ast_nodes - ver.patched_ast_nodes)
        self.pack_sha = hashlib.sha256(compact.encode("utf-8")).hexdigest()[:16]

        # Compare Pre-Enrichment Baseline (no birds, no chimes, no lantern jellies, no symbiotes) vs Enriched Ecosystem
        base_out = _exec_enrichment_pack(compact, 0, 1.5, 1.0, 0, 0, 1.5, 6.0, 4, 0, 0)
        enr_out = _exec_enrichment_pack(compact, 14, 1.5, 1.0, 4, 16, 1.5, 6.0, 4, 6, 2)
        self.baseline_vitality = float(base_out[4])
        self.enriched_vitality = float(enr_out[4])
        self.worlds_improved = sum(1 for i in range(4) if enr_out[i] > base_out[i])
        return self.compact_metrics()

    def compact_metrics(self) -> Dict[str, Any]:
        return {
            "bricks": f"{self.bricks_verified}/4",
            "rep": self.repairs_ok,
            "sab_blk": self.saboteurs_blocked,
            "worlds_up": f"{self.worlds_improved}/4",
            "base_v": round(self.baseline_vitality, 4),
            "enr_v": round(self.enriched_vitality, 4),
            "sha": self.pack_sha,
        }

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        m = self.compact_metrics()
        return ModelOutput(
            payload=(
                f"WORLD_ENRICH[bricks={m['bricks']}|worlds_up={m['worlds_up']}|"
                f"vit={m['base_v']:.3f}->{m['enr_v']:.3f}|sha={m['sha']}]"
            ),
            confidence=0.98,
            latency_ms=0.11,
            metadata=m,
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "seed": self.seed,
            "bricks_verified": self.bricks_verified,
            "repairs_ok": self.repairs_ok,
            "saboteurs_blocked": self.saboteurs_blocked,
            "ast_saved": self.ast_saved,
            "membrane_blocked": self.membrane_blocked,
            "baseline_vitality": self.baseline_vitality,
            "enriched_vitality": self.enriched_vitality,
            "worlds_improved": self.worlds_improved,
            "pack_sha": self.pack_sha,
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        for k, v in snap.items():
            setattr(self, k, v)


def build_glion_community_world_enrichment(
    seed: int = 7,
    name: str = "Glion[CommunityWorld-EnrichmentAndFauna]",
) -> Tuple[GlionShell, CommunityWorldEnrichmentForge]:
    """Wrap `CommunityWorldEnrichmentForge` inside the universal outer `GlionShell` safety membrane."""
    forge = CommunityWorldEnrichmentForge(seed=seed)
    shell = GlionShell(forge)
    shell.canonical_name = name
    return shell, forge
