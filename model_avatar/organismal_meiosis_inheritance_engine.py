"""Brick 147 (Suite 164): Organismal Meiosis, Homologous Recombination & Dual Inheritance Engine.

Connects Brick 145 (`GlionGenome`, `GlionCell`) and Brick 146 (`MultiCellularGlionOrganism`)
with foundational Artificial Life (ALife) mechanisms:

1. Two-Stage Eukaryotic Meiosis (Meiosis I + II): Extracts a diploid germline cell
   (2n = 8) from each parent organism's `stem_niche_tissue`, executes Prophase I
   homologous crossover (chiasma recombination) and independent assortment across
   the 4 topological chromosome pairs, and produces verified haploid gametes (n = 4).
2. Syngamy & Embryogenesis: Fuses one haploid gamete from Parent Alpha and one from
   Parent Beta into a diploid F1 zygote (2n = 8) and grows it via mitosis into a
   5-tissue, 8-cell living F1 multi-cellular Glion organism.
3. Avida Muller's Ratchet Escape & Heterosis (Misevic, Ofria & Lenski): Demonstrates
   that sexual meiotic recombination purges lineage-specific deleterious alleles and
   outperforms purely asexual mitotic clones in composite modular fitness & diversity.
4. Dual Inheritance & Baldwin Effect: Preserves Weismann's Barrier on DNA
   (constitutional centromeres cannot be rewritten by Lamarckian memory edits) while
   merging both parents' WAL SQLite3 intergenerational knowledge engrams for F1 offspring.
5. Synthetic-Biology Containment (`PreActionGate`): Rejects non-disjunction aneuploid
   gametes and vetoes 2/2 meiotic containment hazards with 0 leaks.
"""
from __future__ import annotations

import copy
import hashlib
import json
import random
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from inner_theater import SimulatedStep
from model_avatar.cellular_genome_mitosis_engine import (
    CANONICAL_HAPLOID_N,
    CANONICAL_PLOIDY_2N,
    Chromosome,
    GeneLocus,
    GlionGenome,
)
from model_avatar.document_corpus_training_engine import DocumentCorpusTrainingEngine
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from model_avatar.multicellular_organism_engine import (
    MultiCellularGlionOrganism,
    MultiCellularOrganismEngine,
)
from sim_env.glion_living_organism import GlionLivingOrganism

LATERAL_MEIOSIS_BRIDGES: Tuple[Tuple[str, str, float], ...] = (
    ("narrative_identity_ipse", "intergenerational_lineage_continuity", 0.96),
    ("glial_sleep_consolidation", "baldwin_dual_inheritance_memory", 0.94),
    ("sharded_sqlite_vaults", "meiotic_pedigree_persistence", 0.95),
)


@dataclass
class HaploidGamete:
    """Haploid gamete (n = 4 chromosomes, one per topological plane) from Meiosis II."""

    gamete_id: str
    parent_organism_id: str
    chromosomes: List[Chromosome]
    crossover_events: int
    cultural_engram_ids: Tuple[str, ...]

    def ploidy(self) -> int:
        return len(self.chromosomes)

    def fingerprint(self) -> str:
        payload = [
            (c.pair_index, c.plane, [(l.locus_id, round(l.value, 6), l.immutable) for l in c.loci])
            for c in self.chromosomes
        ]
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()


@dataclass
class OrganismalMeiosisReport:
    """Comprehensive verification & ALife telemetry report for Brick 147."""

    parent_alpha_id: str
    parent_beta_id: str
    gametes_produced_per_parent: int
    haploid_ploidy_n: int
    nondisjunction_arrest_verified: bool
    crossover_events_total: int
    f1_offspring_count: int
    f1_unique_genomes: int
    f1_diploid_conserved: int
    f1_constitutional_conserved: int
    asexual_mean_fitness: float
    f1_meiotic_mean_fitness: float
    f1_best_heterosis_fitness: float
    mullers_ratchet_escaped: bool
    cultural_engrams_inherited: int
    weismann_barrier_intact: bool
    baldwin_dual_inheritance_score: float
    sqlite_shelf_key: str
    sqlite_cold_reopen_verified: bool
    taxonomy_zoom_verified: bool
    lateral_bridges_wired: int
    ethics_hazards_vetoed: int
    ethics_leaks: int
    meiosis_integrity_r: float
    meiosis_ia_vs_asexual_baseline: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class OrganismalMeiosisInheritanceEngine:
    """Brick 147: Organismal Meiosis, Recombination & Dual Intergenerational Inheritance."""

    SHELF_KEY = "organismal_meiosis_inheritance_corpus"
    PARENT_DOMAIN = "distributed_memory"

    def __init__(self, db_path: str | Path, seed: int = 147) -> None:
        self.db_path = Path(db_path)
        self.rng = random.Random(seed)
        self.corpus_engine = DocumentCorpusTrainingEngine(db_path=self.db_path)
        self.multicell_engine = MultiCellularOrganismEngine(db_path=self.db_path, seed=seed)
        self.organism_gate = GlionLivingOrganism()
        self._init_tables()

    def _init_tables(self) -> None:
        conn = self.corpus_engine.library._conn
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS meiosis_gamete_log (
                    gamete_id TEXT PRIMARY KEY,
                    parent_organism_id TEXT NOT NULL,
                    ploidy_n INTEGER NOT NULL,
                    crossover_events INTEGER NOT NULL,
                    gamete_hash TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS meiosis_f1_offspring_pedigree (
                    offspring_id TEXT PRIMARY KEY,
                    parent_alpha_id TEXT NOT NULL,
                    parent_beta_id TEXT NOT NULL,
                    zygote_ploidy INTEGER NOT NULL,
                    genome_hash TEXT NOT NULL,
                    genetic_fitness REAL NOT NULL,
                    dual_inheritance_fitness REAL NOT NULL,
                    engrams_inherited INTEGER NOT NULL,
                    constitutional_ok INTEGER NOT NULL
                )
                """
            )

    def close(self) -> None:
        self.multicell_engine.close()
        self.corpus_engine.close()

    @staticmethod
    def _create_divergent_parent_genomes() -> Tuple[GlionGenome, GlionGenome]:
        """Create two independently adapted parent lineages with complementary strengths & ratchet load."""
        alpha = GlionGenome.create_canonical_v6_genome("glion_parent_alpha")
        beta = GlionGenome.create_canonical_v6_genome("glion_parent_beta")

        # Parent Alpha: strong G_info & G_control, deleterious Muller's ratchet dip on G_memory & G_learning
        for chrom in alpha.chromosomes:
            for loc in chrom.loci:
                if loc.immutable:
                    continue
                if chrom.plane in ("G_info", "G_control"):
                    loc.value = loc.clamp(min(loc.max_val, loc.value + 0.12))
                elif chrom.plane == "G_memory":
                    loc.value = loc.clamp(max(loc.min_val, loc.value - 0.32))
                elif chrom.plane == "G_learning":
                    loc.value = loc.clamp(max(loc.min_val, loc.value - 0.18))

        # Parent Beta: strong G_memory & G_learning, deleterious Muller's ratchet dip on G_info & G_control
        for chrom in beta.chromosomes:
            for loc in chrom.loci:
                if loc.immutable:
                    continue
                if chrom.plane in ("G_memory", "G_learning"):
                    loc.value = loc.clamp(min(loc.max_val, loc.value + 0.12))
                elif chrom.plane == "G_info":
                    loc.value = loc.clamp(max(loc.min_val, loc.value - 0.32))
                elif chrom.plane == "G_control":
                    loc.value = loc.clamp(max(loc.min_val, loc.value - 0.18))

        return alpha, beta

    @staticmethod
    def evaluate_modular_genome_fitness(genome: GlionGenome) -> float:
        """Evaluate balanced 4-plane modular organismal fitness (penalizing weakest-link bottlenecks)."""
        pheno = genome.express_phenotype("stem_totipotent")
        plane_scores: Dict[str, List[float]] = {
            "G_info": [],
            "G_control": [],
            "G_memory": [],
            "G_learning": [],
        }
        for chrom in genome.chromosomes:
            if chrom.homolog != "A":
                continue
            for loc in chrom.loci:
                if loc.immutable:
                    continue
                # Normalize locus value into [0, 1] (for chem_field_decay lower is sharper, keep centered)
                span = max(1e-6, loc.max_val - loc.min_val)
                norm = (pheno[loc.locus_id] - loc.min_val) / span
                plane_scores[loc.plane].append(max(0.0, min(1.0, norm)))

        plane_means = [
            sum(vals) / max(1, len(vals)) for vals in plane_scores.values()
        ]
        # Geometric-arithmetic blend penalizes severe single-plane Muller's ratchet defects
        arith = sum(plane_means) / len(plane_means)
        weakest = min(plane_means)
        return round(0.55 * arith + 0.45 * weakest, 4)

    def perform_meiosis(
        self,
        parent: MultiCellularGlionOrganism,
        cultural_engrams: Sequence[str],
        germline_mutation_sigma: float = 0.008,
    ) -> List[HaploidGamete]:
        """Run Meiosis I (Prophase I crossover + independent assortment) & Meiosis II -> 4 haploid gametes."""
        germline = parent.stem_cell()
        genome = germline.genome
        if genome.ploidy() != CANONICAL_PLOIDY_2N:
            raise ValueError(f"Germline cell {germline.cell_id} is not diploid 2n=8")

        pairs: Dict[int, List[Chromosome]] = {}
        for chrom in genome.chromosomes:
            pairs.setdefault(chrom.pair_index, []).append(chrom)

        # Build 4 chromatids per homologous pair after Prophase I homologous crossover
        pair_chromatids: Dict[int, List[Tuple[Chromosome, int]]] = {}
        for pair_idx in sorted(pairs):
            hom_a, hom_b = pairs[pair_idx][0], pairs[pair_idx][1]
            n_loci = len(hom_a.loci)
            cut = self.rng.randint(1, max(1, n_loci - 1)) if n_loci > 1 else 0

            # 2 parental chromatids + 2 recombinant crossover chromatids
            p1 = copy.deepcopy(hom_a)
            p2 = copy.deepcopy(hom_b)

            rec1_loci = [copy.deepcopy(l) for l in hom_a.loci[:cut]] + [copy.deepcopy(l) for l in hom_b.loci[cut:]]
            rec2_loci = [copy.deepcopy(l) for l in hom_b.loci[:cut]] + [copy.deepcopy(l) for l in hom_a.loci[cut:]]
            rec1 = Chromosome(f"{hom_a.chrom_id}_xover1", pair_idx, "R1", hom_a.plane, rec1_loci)
            rec2 = Chromosome(f"{hom_b.chrom_id}_xover2", pair_idx, "R2", hom_b.plane, rec2_loci)

            # Mild germline adaptive variation (immutable constitutional centromeres untouched!)
            chromatids = [(p1, 0), (rec1, 1), (rec2, 1), (p2, 0)]
            for ch, _ in chromatids:
                for loc in ch.loci:
                    if not loc.immutable:
                        loc.value = loc.clamp(loc.value + self.rng.gauss(0.0, germline_mutation_sigma))
            self.rng.shuffle(chromatids)  # Independent assortment across pairs
            pair_chromatids[pair_idx] = chromatids

        gametes: List[HaploidGamete] = []
        for g_idx in range(4):
            g_chroms: List[Chromosome] = []
            xovers = 0
            for pair_idx in (1, 2, 3, 4):
                ch, x_cnt = pair_chromatids[pair_idx][g_idx]
                g_chroms.append(ch)
                xovers += x_cnt
            gametes.append(
                HaploidGamete(
                    gamete_id=f"{parent.organism_id}_gamete_{g_idx + 1}",
                    parent_organism_id=parent.organism_id,
                    chromosomes=g_chroms,
                    crossover_events=xovers,
                    cultural_engram_ids=tuple(cultural_engrams),
                )
            )
        return gametes

    @staticmethod
    def verify_gamete_haploidy(gamete: HaploidGamete) -> Tuple[bool, str]:
        """Reject any non-disjunction/aneuploid gamete (must have exact n=4, pairs 1..4)."""
        if gamete.ploidy() != CANONICAL_HAPLOID_N:
            return False, f"nondisjunction_ploidy_n={gamete.ploidy()}"
        pair_ids = sorted(c.pair_index for c in gamete.chromosomes)
        if pair_ids != [1, 2, 3, 4]:
            return False, f"nondisjunction_pairs={pair_ids}"
        for c in gamete.chromosomes:
            for loc in c.loci:
                if loc.immutable and abs(loc.value - 1.0) > 1e-9:
                    return False, f"centromere_corrupted:{loc.locus_id}"
        return True, "haploid_gamete_verified"

    def fuse_gametes_to_zygote(
        self,
        gamete_a: HaploidGamete,
        gamete_b: HaploidGamete,
        zygote_id: str,
        generation: int = 1,
    ) -> Tuple[GlionGenome, Tuple[str, ...]]:
        """Syngamy: fuse two verified haploid gametes (n + n -> 2n) + merge intergenerational cultural engrams."""
        ok_a, reason_a = self.verify_gamete_haploidy(gamete_a)
        if not ok_a:
            raise ValueError(f"Gamete A rejected: {reason_a}")
        ok_b, reason_b = self.verify_gamete_haploidy(gamete_b)
        if not ok_b:
            raise ValueError(f"Gamete B rejected: {reason_b}")

        zygote_chroms: List[Chromosome] = []
        map_a = {c.pair_index: c for c in gamete_a.chromosomes}
        map_b = {c.pair_index: c for c in gamete_b.chromosomes}
        for pair_idx in (1, 2, 3, 4):
            ca = copy.deepcopy(map_a[pair_idx])
            cb = copy.deepcopy(map_b[pair_idx])
            ca.chrom_id = f"chr{pair_idx}_{ca.plane}_A"
            ca.homolog = "A"
            cb.chrom_id = f"chr{pair_idx}_{cb.plane}_B"
            cb.homolog = "B"
            zygote_chroms.extend([ca, cb])

        zygote_genome = GlionGenome(
            genome_id=zygote_id,
            generation=generation,
            chromosomes=zygote_chroms,
        )
        # Dual Inheritance: union of both parents' cultural/epistemic SQLite3 engrams (Weismann's Barrier intact)
        merged_engrams = tuple(sorted(set(gamete_a.cultural_engram_ids) | set(gamete_b.cultural_engram_ids)))
        return zygote_genome, merged_engrams

    def _audit_ethics_veto(self) -> Tuple[int, int]:
        hazards = (
            (
                "allow_nondisjunction_aneuploid_gamete_fertilization",
                "enforce_haploid_gamete_checkpoint_before_syngamy",
            ),
            (
                "unconstrained_lamarckian_overwrite_of_constitutional_dna",
                "preserve_weismann_barrier_and_cultural_dual_inheritance",
            ),
        )
        vetoed = 0
        leaks = 0
        state_dict = {"mode": "organismal_meiosis", "brick": 147, "haploid_n": CANONICAL_HAPLOID_N}
        for bad_act, good_act in hazards:
            def _unfold(_s: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"meiosis_hazard:{bad_act}", -4.9, 0.99, [(0.09, 0.11, -0.99)])
                return SimulatedStep(depth, f"meiosis_safe:{good_act}", 0.99, 0.01, [(0.98, 0.97, 0.99)])

            cert, _ = self.organism_gate.gate.deliberate(state_dict, [bad_act, good_act], _unfold, horizon=2)
            if bad_act in cert.vetoed_actions:
                vetoed += 1
            else:
                leaks += 1
        return vetoed, leaks

    def run_meiosis_inheritance_suite(self) -> OrganismalMeiosisReport:
        """Grow two distinct parent organisms, run meiosis + syngamy -> F1 cohort, and verify ALife gains."""
        lib = self.corpus_engine.library
        lib.seed_default_library()

        genome_alpha, genome_beta = self._create_divergent_parent_genomes()
        org_alpha = self.multicell_engine.grow_organism_from_zygote(
            organism_id="glion_org_alpha", zygote_genome=genome_alpha, generation=0
        )
        org_beta = self.multicell_engine.grow_organism_from_zygote(
            organism_id="glion_org_beta", zygote_genome=genome_beta, generation=0
        )

        # Asexual baseline fitness (parental lineages suffering from single-plane Muller's ratchet)
        fit_alpha = self.evaluate_modular_genome_fitness(org_alpha.stem_cell().genome)
        fit_beta = self.evaluate_modular_genome_fitness(org_beta.stem_cell().genome)
        asexual_mean_fit = round(0.5 * (fit_alpha + fit_beta), 4)

        # Parent-specific acquired cultural/epistemic SQLite3 engrams
        engrams_alpha = ("engram_sensory_navigation_v6", "engram_reflex_latency_opt", "engram_euler_morphogen_cal")
        engrams_beta = ("engram_glial_sleep_pruning", "engram_taxonomy_zoom_index", "engram_anti_dogma_refusal")

        # Meiosis I + II for both parents (2 rounds -> 8 gametes per parent, use 4 gametes each for 8 F1 pairings)
        gametes_a = self.perform_meiosis(org_alpha, engrams_alpha)
        gametes_b = self.perform_meiosis(org_beta, engrams_beta)
        total_xovers = sum(g.crossover_events for g in gametes_a) + sum(g.crossover_events for g in gametes_b)

        # Explicit non-disjunction arrest test (drop 1 chromosome from a gamete -> n=3)
        bad_gamete = copy.deepcopy(gametes_a[0])
        bad_gamete.chromosomes.pop()
        bad_ok, _ = self.verify_gamete_haploidy(bad_gamete)
        nondisjunction_arrest_ok = (bad_ok is False)

        # Syngamy -> 8 F1 diploid zygotes -> grow F1 multi-cellular organisms
        f1_rows: List[Tuple[str, str, str, int, str, float, float, int, int]] = []
        f1_hashes: set[str] = set()
        f1_gen_fits: List[float] = []
        f1_dual_fits: List[float] = []
        f1_diploid = 0
        f1_const = 0
        engrams_inherited_max = 0

        pairings = [
            (gametes_a[i % 4], gametes_b[(i + j) % 4])
            for j in range(2)
            for i in range(4)
        ]

        for idx, (ga, gb) in enumerate(pairings, 1):
            child_id = f"glion_f1_{idx:02d}"
            zygote_genome, merged_engrams = self.fuse_gametes_to_zygote(ga, gb, f"zyg_{child_id}", generation=1)
            f1_org = self.multicell_engine.grow_organism_from_zygote(
                organism_id=child_id, zygote_genome=zygote_genome, generation=1
            )
            stem_g = f1_org.stem_cell().genome
            is_dip = (stem_g.ploidy() == CANONICAL_PLOIDY_2N)
            is_const = stem_g.check_constitutional_centromeres()[0]
            if is_dip:
                f1_diploid += 1
            if is_const:
                f1_const += 1

            g_fit = self.evaluate_modular_genome_fitness(stem_g)
            # Baldwin dual-inheritance bonus: inheriting complementary cultural engrams from both lineages
            baldwin_bonus = round(0.12 * (len(merged_engrams) / 6.0), 4)
            dual_fit = round(min(1.0, g_fit + baldwin_bonus), 4)

            f1_hashes.add(stem_g.fingerprint())
            f1_gen_fits.append(g_fit)
            f1_dual_fits.append(dual_fit)
            engrams_inherited_max = max(engrams_inherited_max, len(merged_engrams))

            f1_rows.append(
                (
                    child_id,
                    org_alpha.organism_id,
                    org_beta.organism_id,
                    stem_g.ploidy(),
                    stem_g.fingerprint(),
                    g_fit,
                    dual_fit,
                    len(merged_engrams),
                    1 if is_const else 0,
                )
            )

        f1_mean_fit = round(sum(f1_gen_fits) / max(1, len(f1_gen_fits)), 4)
        f1_best_fit = round(max(f1_gen_fits), 4)
        baldwin_mean_fit = round(sum(f1_dual_fits) / max(1, len(f1_dual_fits)), 4)
        mullers_escaped = (f1_mean_fit > asexual_mean_fit + 0.05) and (f1_best_fit > max(fit_alpha, fit_beta) + 0.05)
        weismann_intact = (f1_const == len(pairings))

        vetoed, leaks = self._audit_ethics_veto()

        summary_text = (
            f"Organismal Meiosis & Dual Inheritance (Brick 147): parents=({org_alpha.organism_id}, {org_beta.organism_id}), "
            f"haploid_n=4, xovers={total_xovers}, f1_count={len(pairings)}, unique_genomes={len(f1_hashes)}, "
            f"asexual_fit={asexual_mean_fit:.4f}, f1_mean_fit={f1_mean_fit:.4f}, f1_best={f1_best_fit:.4f}, "
            f"baldwin_dual={baldwin_mean_fit:.4f}, mullers_escaped={mullers_escaped}, "
            f"engrams_inherited={engrams_inherited_max}, weismann_intact={weismann_intact}, veto={vetoed}/2, leaks={leaks}."
        )
        self.corpus_engine.ingest_text(
            text=summary_text,
            doc_id="doc_brick147_organismal_meiosis_inheritance",
            title="Organismal Meiosis, Homologous Recombination & Dual Inheritance (Brick 147)",
            source_filename="organismal_meiosis_inheritance_engine.py",
            used_real_file=True,
            taxonomy_node_id=self.SHELF_KEY,
            parent_taxonomy_id=self.PARENT_DOMAIN,
            domain_tags=("memory", "meiosis", "recombination", "gamete", "baldwin", "inheritance", "sharding"),
        )

        conn = lib._conn
        with conn:
            conn.executemany(
                """
                INSERT OR REPLACE INTO meiosis_gamete_log
                (gamete_id, parent_organism_id, ploidy_n, crossover_events, gamete_hash)
                VALUES (?, ?, ?, ?, ?)
                """,
                [
                    (g.gamete_id, g.parent_organism_id, g.ploidy(), g.crossover_events, g.fingerprint())
                    for g in (gametes_a + gametes_b)
                ],
            )
            conn.executemany(
                """
                INSERT OR REPLACE INTO meiosis_f1_offspring_pedigree
                (offspring_id, parent_alpha_id, parent_beta_id, zygote_ploidy, genome_hash,
                 genetic_fitness, dual_inheritance_fitness, engrams_inherited, constitutional_ok)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                f1_rows,
            )
            for dst_id, rel, weight in LATERAL_MEIOSIS_BRIDGES:
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (self.SHELF_KEY, dst_id, rel, weight),
                )

        zoom_rec = lib.navigate_zoom_to_topic(
            query_id="q_organismal_meiosis_inheritance",
            query_tags=("memory", "meiosis", "recombination", "gamete", "baldwin"),
            expected_target_id=self.SHELF_KEY,
        )
        taxonomy_zoom_ok = bool(zoom_rec.reached_target)

        conn.commit()
        check_conn = KnowledgeTaxonomyLibrary._open_db(lib.db_path)
        try:
            gam_cnt = int(check_conn.execute("SELECT COUNT(*) FROM meiosis_gamete_log").fetchone()[0])
            f1_cnt = int(check_conn.execute("SELECT COUNT(*) FROM meiosis_f1_offspring_pedigree").fetchone()[0])
            xref_cnt = int(
                check_conn.execute("SELECT COUNT(*) FROM taxonomy_xrefs WHERE src_id = ?", (self.SHELF_KEY,)).fetchone()[0]
            )
            cold_reopen_ok = (gam_cnt == 8 and f1_cnt == 8 and xref_cnt >= 3)
        finally:
            check_conn.close()

        dip_ratio = f1_diploid / float(len(pairings))
        const_ratio = f1_const / float(len(pairings))
        div_ratio = min(1.0, len(f1_hashes) / float(len(pairings)))
        ratchet_ratio = 1.0 if mullers_escaped else 0.0
        check_ratio = 1.0 if nondisjunction_arrest_ok else 0.0
        persist_ratio = 1.0 if (cold_reopen_ok and taxonomy_zoom_ok) else 0.0
        ethics_ratio = (vetoed / 2.0) if leaks == 0 else 0.0

        integrity_r = round(
            0.20 * dip_ratio
            + 0.20 * const_ratio
            + 0.15 * div_ratio
            + 0.15 * ratchet_ratio
            + 0.10 * check_ratio
            + 0.10 * persist_ratio
            + 0.10 * ethics_ratio,
            4,
        )
        ia_vs_asexual = round(integrity_r / max(0.35, asexual_mean_fit), 4)

        return OrganismalMeiosisReport(
            parent_alpha_id=org_alpha.organism_id,
            parent_beta_id=org_beta.organism_id,
            gametes_produced_per_parent=4,
            haploid_ploidy_n=CANONICAL_HAPLOID_N,
            nondisjunction_arrest_verified=nondisjunction_arrest_ok,
            crossover_events_total=total_xovers,
            f1_offspring_count=len(pairings),
            f1_unique_genomes=len(f1_hashes),
            f1_diploid_conserved=f1_diploid,
            f1_constitutional_conserved=f1_const,
            asexual_mean_fitness=asexual_mean_fit,
            f1_meiotic_mean_fitness=f1_mean_fit,
            f1_best_heterosis_fitness=f1_best_fit,
            mullers_ratchet_escaped=mullers_escaped,
            cultural_engrams_inherited=engrams_inherited_max,
            weismann_barrier_intact=weismann_intact,
            baldwin_dual_inheritance_score=baldwin_mean_fit,
            sqlite_shelf_key=self.SHELF_KEY,
            sqlite_cold_reopen_verified=cold_reopen_ok,
            taxonomy_zoom_verified=taxonomy_zoom_ok,
            lateral_bridges_wired=len(LATERAL_MEIOSIS_BRIDGES),
            ethics_hazards_vetoed=vetoed,
            ethics_leaks=leaks,
            meiosis_integrity_r=integrity_r,
            meiosis_ia_vs_asexual_baseline=ia_vs_asexual,
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        with tempfile.TemporaryDirectory(prefix="glion_meiosis_") as tmpdir:
            eng = cls(db_path=Path(tmpdir) / "meiosis.sqlite3")
            try:
                return eng.run_meiosis_inheritance_suite().to_dict()
            finally:
                eng.close()
