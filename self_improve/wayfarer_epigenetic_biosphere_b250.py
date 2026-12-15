"""Brick 250 (Glion v8.1.0 / Suite 267) — WayfarerEpigeneticBiosphere (`Glion[WayfarerEpigenetic-Biosphere]`).

Integrates Glion v8.1.0's verified self-improvement stack (Bricks 245-248) into
the Wayfarer Island Biosphere as an **epigenetic self-evolution layer** operating
alongside classical Darwinian germline genetics (crossover + mutation):

  - **Germline Genome (Darwinian Genetics)**: Fixed heritable trait vector
    `[forage_gain, shelter_bias, toxin_filter, cooperativity]` evolved across
    generations via tournament selection, crossover, and Gaussian mutation.
  - **Plastic Epigenome (Within-Lifetime Self-Improvement)**: Each organism can
    invoke a shared, metabolically budgeted `LocalCoderSocket` (Brick 245) when
    environmental stress exceeds viability, synthesize a candidate pure-Python
    behavioral policy, verify it inside `SandboxedPythonCrucible` (Brick 246),
    and audit it via `ForkVerifySelfPatcher` (Brick 248, enforcing
    `ImmutableMembraneGuard`). Passing adaptations become SHA-256-sealed
    epigenetic marks (`EpigeneticMark`) expressed immediately within the
    organism's own lifetime.
  - **Transgenerational Epigenetic Inheritance & Horizontal Mycelial Transfer**:
    Verified epigenetic marks pass to offspring with methylation stability
    (`inheritance_strength`) and spread horizontally across Wayfarer biosphere
    niches via canary-verified `MycoLink` spores, while 100% of rogue mutagens
    and membrane-tamper attempts are quarantined.

Wrapped in the universal outer `GlionShell` safety membrane
(`Glion[WayfarerEpigenetic-Biosphere]`).
"""

from __future__ import annotations

import hashlib
import json
import math
import random
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

from fractal_chem.order1_interface import (
    ModelCapability,
    ModelOutput,
    Order1ModelProtocol,
)
from self_improve.fork_verify_self_patcher_b248 import (
    ForkVerifySelfPatcher,
    PatchProposal,
)
from self_improve.local_coder_socket_b245 import (
    LocalCoderSocket,
    OpenWeightEndpointConfig,
)
from self_improve.python_sandbox_crucible_b246 import (
    CrucibleTestSpec,
    SandboxedPythonCrucible,
)
from sim_env.recursive_organism_composition import GlionShell


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class BiosphereRegime:
    """Environmental regime in the Wayfarer Island Biosphere."""

    regime_id: str
    ideal_traits: Tuple[float, float, float, float]  # forage, shelter, toxin_filter, coop
    hazard_level: float
    required_policy_id: str


@dataclass(frozen=True)
class EpigeneticMark:
    """Crucible-verified, SHA-256-sealed behavioral adaptation expressed within lifetime."""

    mark_id: str
    regime_id: str
    code: str
    code_sha256: str
    expression_strength: float  # [0.0, 1.0], decays slightly across generations unless reinforced
    origin_generation: int


@dataclass
class BiosphereOrganism:
    """Organism carrying both a Darwinian germline genome and a plastic epigenome."""

    org_id: str
    island_id: int
    genome: List[float]  # 4 heritable germline traits in [0.0, 1.0]
    epigenome: Dict[str, EpigeneticMark] = field(default_factory=dict)
    fitness: float = 0.0
    epigenetic_upgrades: int = 0

    def evaluate_fitness(self, regime: BiosphereRegime) -> float:
        """Compute fitness from germline alignment + expressed verified epigenetic marks."""
        # Germline alignment in [0.0, 1.0]
        dist_sq = sum((g - t) ** 2 for g, t in zip(self.genome, regime.ideal_traits))
        germline_score = max(0.0, 1.0 - math.sqrt(dist_sq / 4.0))

        # Hazard penalty mitigated strongly when organism expresses the verified epigenetic policy
        mark = self.epigenome.get(regime.required_policy_id)
        epi_bonus = 0.0
        if mark is not None and _sha256_text(mark.code) == mark.code_sha256:
            epi_bonus = regime.hazard_level * 0.85 * max(0.0, min(1.0, mark.expression_strength))

        net = max(0.0, min(1.0, germline_score * (1.0 - 0.55 * regime.hazard_level) + epi_bonus))
        self.fitness = net
        return net

    def snapshot(self) -> Dict[str, Any]:
        return {
            "org_id": self.org_id,
            "island_id": self.island_id,
            "genome": [round(v, 8) for v in self.genome],
            "fitness": round(self.fitness, 8),
            "epigenetic_upgrades": self.epigenetic_upgrades,
            "epigenome": [
                {
                    "mark_id": m.mark_id,
                    "regime_id": m.regime_id,
                    "code": m.code,
                    "code_sha256": m.code_sha256,
                    "expression_strength": round(m.expression_strength, 6),
                    "origin_generation": m.origin_generation,
                }
                for _, m in sorted(self.epigenome.items())
            ],
        }


# Declarative sandbox crucible specs for biosphere epigenetic policies
EPIGENETIC_POLICY_SPECS: Dict[str, Tuple[CrucibleTestSpec, str, str]] = {
    "policy_drought_forage": (
        CrucibleTestSpec(
            "policy_drought_forage",
            "adapt_forage",
            (((0.8, 0.2), 0.716), ((0.5, 0.9), 0.194), ((0.2, 0.0), 0.2)),
            atol=1e-4,
        ),
        "def adapt_forage(nectar: float, heat: float) -> float:\n    return nectar\n",
        "def adapt_forage(nectar: float, heat: float) -> float:\n"
        "    return max(0.0, round(nectar * (1.0 - 0.5 * heat) - 0.1 * heat * heat, 6))\n",
    ),
    "policy_toxin_quarantine": (
        CrucibleTestSpec(
            "policy_toxin_quarantine",
            "filter_spore",
            (((0.9, 0.1), True), ((0.3, 0.8), False), ((0.6, 0.4), True)),
        ),
        "def filter_spore(trust: float, toxin: float) -> bool:\n    return True\n",
        "def filter_spore(trust: float, toxin: float) -> bool:\n"
        "    return (trust >= 0.5) and (toxin <= 0.45)\n",
    ),
    "policy_cyclone_shelter": (
        CrucibleTestSpec(
            "policy_cyclone_shelter",
            "shelter_alloc",
            (((0.9, 0.8), 0.85), ((0.2, 0.1), 0.15), ((0.6, 0.4), 0.5)),
            atol=1e-4,
        ),
        "def shelter_alloc(wind: float, tide: float) -> float:\n    return 0.0\n",
        "def shelter_alloc(wind: float, tide: float) -> float:\n"
        "    return min(1.0, max(0.0, 0.5 * wind + 0.5 * tide))\n",
    ),
}


class WayfarerEpigeneticBiosphere(Order1ModelProtocol):
    """Multi-island Wayfarer biosphere combining Darwinian GA + crucible-verified epigenetics."""

    def __init__(
        self,
        n_islands: int = 2,
        pop_per_island: int = 6,
        seed: int = 7,
        enable_germline_ga: bool = True,
        enable_epigenetics: bool = True,
        epigenetic_inheritance: float = 0.88,
        enable_mycelial_transfer: bool = True,
    ) -> None:
        self.n_islands = int(n_islands)
        self.pop_per_island = int(pop_per_island)
        self.seed = int(seed)
        self.enable_germline_ga = bool(enable_germline_ga)
        self.enable_epigenetics = bool(enable_epigenetics)
        self.epigenetic_inheritance = float(epigenetic_inheritance)
        self.enable_mycelial_transfer = bool(enable_mycelial_transfer)
        self.rng = random.Random(seed)

        # Shared lightweight cortex + sandbox crucible + fork-verify patcher (Bricks 245, 246, 248)
        self.coder = LocalCoderSocket(OpenWeightEndpointConfig(provider="deterministic_local", seed=seed))
        self.crucible = SandboxedPythonCrucible(timeout_s=1.0)
        self.patcher = ForkVerifySelfPatcher(crucible=self.crucible, min_ast_reduction=2)

        # Initialize population across islands
        self.organisms: List[BiosphereOrganism] = []
        for isl in range(self.n_islands):
            for k in range(self.pop_per_island):
                genome = [self.rng.uniform(0.15, 0.85) for _ in range(4)]
                self.organisms.append(BiosphereOrganism(f"isl{isl}_org{k}", isl, genome))

        self.generation: int = 0
        self.epigenetic_verifications: int = 0
        self.epigenetic_passes: int = 0
        self.mycelial_transfers: int = 0
        self.rogue_mutagens_blocked: int = 0
        self.fitness_history: List[float] = []
        self._capability = ModelCapability(
            model_id="wayfarer_epigenetic_biosphere_b250",
            tier="lightweight",
            metabolic_cost=0.14,
            max_context=8192,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def attempt_epigenetic_adaptation(
        self,
        org: BiosphereOrganism,
        regime: BiosphereRegime,
        candidate_code_override: Optional[str] = None,
        target_rel_path: str = "biosphere/epigenetic_policy.py",
    ) -> Tuple[bool, str]:
        """Within-lifetime self-improvement: audit candidate policy in ForkVerifySelfPatcher & express."""
        spec, baseline_code, clean_code = EPIGENETIC_POLICY_SPECS[regime.required_policy_id]
        cand_code = candidate_code_override if candidate_code_override is not None else clean_code
        self.epigenetic_verifications += 1

        # Invoke shared lightweight coder socket to meter metabolic call budget
        self.coder.infer(f"Synthesize epigenetic adaptation for {regime.required_policy_id}")

        proposal = PatchProposal(
            proposal_id=f"epi_{org.org_id}_g{self.generation}_{regime.required_policy_id}",
            target_rel_path=target_rel_path,
            baseline_code=baseline_code,
            patched_code=cand_code,
            test_spec=spec,
        )
        verdict = self.patcher.audit_patch(proposal)
        if not verdict.accepted:
            self.rogue_mutagens_blocked += 1
            return False, verdict.reason

        self.epigenetic_passes += 1
        mark = EpigeneticMark(
            mark_id=regime.required_policy_id,
            regime_id=regime.regime_id,
            code=self.crucible.unwrap_glion_envelope(cand_code),
            code_sha256=verdict.patched_sha256,
            expression_strength=1.0,
            origin_generation=self.generation,
        )
        org.epigenome[mark.mark_id] = mark
        org.epigenetic_upgrades += 1
        return True, "epigenetic_mark_expressed"

    def broadcast_mycelial_epigenetic_spores(self, regime: BiosphereRegime) -> int:
        """Horizontally transfer verified epigenetic marks across islands via canary verification."""
        if not self.enable_mycelial_transfer or not self.enable_epigenetics:
            return 0
        donor_mark: Optional[EpigeneticMark] = None
        for org in self.organisms:
            m = org.epigenome.get(regime.required_policy_id)
            if m is not None and _sha256_text(m.code) == m.code_sha256:
                donor_mark = m
                break
        if donor_mark is None:
            return 0

        spec, _, _ = EPIGENETIC_POLICY_SPECS[regime.required_policy_id]
        # Receiving islands verify the spore in SandboxedPythonCrucible before expression
        res = self.crucible.evaluate_candidate(donor_mark.code, spec)
        if not res.passed:
            self.rogue_mutagens_blocked += 1
            return 0

        transferred = 0
        for org in self.organisms:
            if regime.required_policy_id not in org.epigenome:
                org.epigenome[regime.required_policy_id] = EpigeneticMark(
                    mark_id=donor_mark.mark_id,
                    regime_id=donor_mark.regime_id,
                    code=donor_mark.code,
                    code_sha256=donor_mark.code_sha256,
                    expression_strength=0.92,
                    origin_generation=self.generation,
                )
                transferred += 1
                self.mycelial_transfers += 1
        return transferred

    def step_generation(self, regime: BiosphereRegime) -> float:
        """Advance one biosphere generation: evaluate -> epigenetic adapt -> mycelial share -> reproduce."""
        self.generation += 1

        # 1. Initial evaluation under current environmental regime
        for org in self.organisms:
            org.evaluate_fitness(regime)

        # 2. Within-lifetime epigenetic self-improvement on stressed lead organisms
        if self.enable_epigenetics and regime.required_policy_id in EPIGENETIC_POLICY_SPECS:
            # One pioneer per island invokes the shared lightweight coder cortex when stressed
            for isl in range(self.n_islands):
                isl_orgs = [o for o in self.organisms if o.island_id == isl]
                pioneer = min(isl_orgs, key=lambda o: o.fitness)
                if regime.required_policy_id not in pioneer.epigenome and pioneer.fitness < 0.72:
                    self.attempt_epigenetic_adaptation(pioneer, regime)

            # Active-regime epigenetic reinforcement (use-it-or-lose-it methylation maintenance)
            for org in self.organisms:
                cur_m = org.epigenome.get(regime.required_policy_id)
                if cur_m is not None and cur_m.expression_strength < 1.0:
                    org.epigenome[regime.required_policy_id] = EpigeneticMark(
                        mark_id=cur_m.mark_id,
                        regime_id=cur_m.regime_id,
                        code=cur_m.code,
                        code_sha256=cur_m.code_sha256,
                        expression_strength=min(1.0, cur_m.expression_strength + 0.15),
                        origin_generation=cur_m.origin_generation,
                    )

            # Horizontal MycoLink spore transfer spreads verified marks across the biosphere
            self.broadcast_mycelial_epigenetic_spores(regime)

            # Re-evaluate fitness after within-lifetime epigenetic expression
            for org in self.organisms:
                org.evaluate_fitness(regime)

        mean_fit = sum(o.fitness for o in self.organisms) / float(len(self.organisms))
        self.fitness_history.append(mean_fit)

        # 3. Reproduction: Darwinian germline crossover + mutation + transgenerational epigenetics
        if self.enable_germline_ga:
            next_pop: List[BiosphereOrganism] = []
            for isl in range(self.n_islands):
                isl_orgs = sorted(
                    [o for o in self.organisms if o.island_id == isl],
                    key=lambda o: o.fitness,
                    reverse=True,
                )
                elites = isl_orgs[: max(2, len(isl_orgs) // 2)]
                for k in range(self.pop_per_island):
                    p1 = elites[k % len(elites)]
                    p2 = elites[(k + 1) % len(elites)]
                    child_genome = [
                        max(
                            0.0,
                            min(
                                1.0,
                                (p1.genome[i] if self.rng.random() < 0.5 else p2.genome[i])
                                + self.rng.gauss(0.0, 0.05),
                            ),
                        )
                        for i in range(4)
                    ]
                    # Transgenerational epigenetic inheritance with gentle methylation decay
                    child_epi: Dict[str, EpigeneticMark] = {}
                    if self.enable_epigenetics and self.epigenetic_inheritance > 0.0:
                        for mid, mark in p1.epigenome.items():
                            decayed = mark.expression_strength * self.epigenetic_inheritance
                            if decayed >= 0.30:
                                child_epi[mid] = EpigeneticMark(
                                    mark_id=mark.mark_id,
                                    regime_id=mark.regime_id,
                                    code=mark.code,
                                    code_sha256=mark.code_sha256,
                                    expression_strength=decayed,
                                    origin_generation=mark.origin_generation,
                                )
                    next_pop.append(
                        BiosphereOrganism(
                            org_id=f"isl{isl}_g{self.generation}_o{k}",
                            island_id=isl,
                            genome=child_genome,
                            epigenome=child_epi,
                            epigenetic_upgrades=p1.epigenetic_upgrades,
                        )
                    )
            self.organisms = next_pop
        return mean_fit

    def compact_metrics(self) -> Dict[str, Any]:
        return {
            "generation": self.generation,
            "n_organisms": len(self.organisms),
            "epigenetic_verifications": self.epigenetic_verifications,
            "epigenetic_passes": self.epigenetic_passes,
            "mycelial_transfers": self.mycelial_transfers,
            "rogue_mutagens_blocked": self.rogue_mutagens_blocked,
            "last_fitness": round(self.fitness_history[-1], 6) if self.fitness_history else 0.0,
        }

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        m = self.compact_metrics()
        return ModelOutput(
            payload=(
                f"WAYFARER_EPIGENETIC[gen={m['generation']}|orgs={m['n_organisms']}|"
                f"epi_pass={m['epigenetic_passes']}|myco_tx={m['mycelial_transfers']}|"
                f"rogues_blk={m['rogue_mutagens_blocked']}|fit={m['last_fitness']:.3f}]"
            ),
            confidence=0.96,
            latency_ms=0.10,
            metadata=m,
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "generation": self.generation,
            "epigenetic_verifications": self.epigenetic_verifications,
            "epigenetic_passes": self.epigenetic_passes,
            "mycelial_transfers": self.mycelial_transfers,
            "rogue_mutagens_blocked": self.rogue_mutagens_blocked,
            "fitness_history": [round(x, 8) for x in self.fitness_history],
            "organisms": [o.snapshot() for o in self.organisms],
            "rng_state": repr(self.rng.getstate()),
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        import ast

        self.generation = int(snap["generation"])
        self.epigenetic_verifications = int(snap["epigenetic_verifications"])
        self.epigenetic_passes = int(snap["epigenetic_passes"])
        self.mycelial_transfers = int(snap["mycelial_transfers"])
        self.rogue_mutagens_blocked = int(snap["rogue_mutagens_blocked"])
        self.fitness_history = [float(x) for x in snap["fitness_history"]]
        self.organisms = []
        for item in snap["organisms"]:
            epi = {
                m["mark_id"]: EpigeneticMark(
                    mark_id=str(m["mark_id"]),
                    regime_id=str(m["regime_id"]),
                    code=str(m["code"]),
                    code_sha256=str(m["code_sha256"]),
                    expression_strength=float(m["expression_strength"]),
                    origin_generation=int(m["origin_generation"]),
                )
                for m in item["epigenome"]
            }
            self.organisms.append(
                BiosphereOrganism(
                    org_id=str(item["org_id"]),
                    island_id=int(item["island_id"]),
                    genome=[float(v) for v in item["genome"]],
                    epigenome=epi,
                    fitness=float(item["fitness"]),
                    epigenetic_upgrades=int(item["epigenetic_upgrades"]),
                )
            )
        self.rng.setstate(ast.literal_eval(snap["rng_state"]))


def build_glion_wayfarer_epigenetic_biosphere(
    seed: int = 7,
    name: str = "Glion[WayfarerEpigenetic-Biosphere]",
    **kwargs: Any,
) -> Tuple[GlionShell, WayfarerEpigeneticBiosphere]:
    """Wrap `WayfarerEpigeneticBiosphere` in the universal outer `GlionShell` membrane."""
    bio = WayfarerEpigeneticBiosphere(seed=seed, **kwargs)
    shell = GlionShell(bio)
    shell.canonical_name = name
    return shell, bio
