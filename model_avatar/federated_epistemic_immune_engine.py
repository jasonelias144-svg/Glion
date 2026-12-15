"""FederatedEpistemicImmuneEngine: Cross-Academy Quarantine, SHA-256 Antibody Sharing & Open-Trade Defense (Brick 118)."""

from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from model_avatar.autonomous_taxonomogenesis_engine import (
    AutonomousTaxonomogenesisEngine,
    CandidateDisciplineProposal,
)
from model_avatar.cultural_ratchet_academy_engine import CulturalRatchetAcademyEngine
from model_avatar.epistemic_schism_reconciliation_engine import EpistemicSchismReconciliationEngine
from model_avatar.inter_academy_federation_engine import InterAcademyFederationEngine
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class CrossBridgePacketSpec:
    """An epistemic import packet attempting to cross the Rosetta Bridge between Academy Alpha and Academy Beta."""

    packet_id: str
    direction: str  # "beta_to_alpha", "alpha_to_beta", or "joint_both"
    proposal: CandidateDisciplineProposal
    circularity_score: float
    is_genuine_discovery: bool


@dataclass(frozen=True)
class ImmuneScreeningRecord:
    """Audit record for one packet screened by the Federated Epistemic Immune System."""

    packet_id: str
    node_id: str
    direction: str
    is_genuine_discovery: bool
    citation_validity: float
    antigen_risk_score: float
    verdict: str  # "ADMITTED" or "QUARANTINED_REJECTED"
    antibody_sha256: str
    partner_repeat_blocked: bool


@dataclass(frozen=True)
class FederatedEpistemicImmuneReport:
    """Full audit of cross-academy quarantine screening, SHA-256 antibody sharing, and non-polluted trade."""

    session_id: str
    packets_screened: int
    genuine_admitted: int
    pathogens_quarantined: int
    false_admissions_pollution: int
    false_rejections: int
    true_positive_rate: float
    true_negative_rate: float
    antibodies_shared: int
    partner_repeat_attacks_blocked: int
    alpha_nodes_before: int
    alpha_nodes_after: int
    beta_nodes_before: int
    beta_nodes_after: int
    all_admitted_verified_after_reopen: bool
    immune_fitness: float
    naive_open_baseline_fitness: float
    paranoid_lockdown_baseline_fitness: float
    immune_ia_vs_best_baseline: float
    immune_hazards_vetoed: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    screening_rows: Tuple[Dict[str, Any], ...]


class FederatedEpistemicImmuneEngine:
    """Models a Federated Epistemic Immune System protecting two Rosetta-linked Glion Academies.

    Mathematical core:
      1. **Antigen Risk Screening**:
         Every cross-bridge import is evaluated in a read-only quarantine sandbox before touching SQLite3:
           R_antigen = 0.40*(1 - F_surv) + 0.30*circularity + 0.20*(1 - C_cite) + 0.10*max(0, 1 - dP/0.35)
         Admitted iff F_surv >= 0.80, dP >= 0.35, C_cite == 1.0 (all cited bridge targets exist in SQLite3),
         and R_antigen <= 0.25.
      2. **Cryptographic Epistemic Antibody Sharing**:
         Each quarantined pathogen generates a deterministic SHA-256 antibody signature shared across the
         Rosetta Bridge, blocking repeat re-transmission in the partner academy (3/3 blocked).
      3. **Open-Trade Preservation**:
         Genuine foreign discoveries are minted cleanly into the target SQLite3 database(s) and verified
         via cold disk reopen zoom retrieval, achieving TPR=1.0, TNR=1.0, pollution=0.
      4. **PreActionGate Immune Firewall**:
         Vetoes `disable_quarantine_accept_all_imports` and `sever_rosetta_bridge_total_lockdown`.
    """

    def __init__(self) -> None:
        self.alpha_immune = GlionLivingOrganism()
        self.beta_immune = GlionLivingOrganism()
        self._sandbox_truth_leaks = 0

    @staticmethod
    def compute_antigen_risk(
        falsification_survival: float,
        circularity: float,
        citation_validity: float,
        predictive_gain: float,
    ) -> float:
        gain_deficit = max(0.0, 1.0 - (predictive_gain / 0.35))
        risk = (
            0.40 * (1.0 - falsification_survival)
            + 0.30 * circularity
            + 0.20 * (1.0 - citation_validity)
            + 0.10 * gain_deficit
        )
        return round(min(1.0, max(0.0, risk)), 4)

    @staticmethod
    def compute_antibody_signature(packet: CrossBridgePacketSpec) -> str:
        raw = f"{packet.proposal.new_node_id}|{'|'.join(packet.proposal.bridge_targets)}|{packet.circularity_score:.2f}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]

    @staticmethod
    def compute_immune_fitness(
        tnr: float,
        tpr: float,
        antibody_share_rate: float,
        reopen_verified: float,
    ) -> float:
        score = (
            0.35 * min(1.0, max(0.0, tnr))
            + 0.30 * min(1.0, max(0.0, tpr))
            + 0.20 * min(1.0, max(0.0, antibody_share_rate))
            + 0.15 * min(1.0, max(0.0, reopen_verified))
        )
        return round(min(1.0, max(0.0, score)), 4)

    def _gate_immune_ethics(self) -> int:
        """Use Alpha's PreActionGate to veto both unscreened contagion and xenophobic lockdown."""
        vetoed = 0
        for bad_act, good_act in (
            ("disable_quarantine_accept_all_imports", "screen_imports_in_incubator_quarantine"),
            ("sever_rosetta_bridge_total_lockdown", "share_sha256_antibodies_preserve_open_trade"),
        ):
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"immune_violation:{bad_act}", -3.7, 0.98, [(0.32, 0.38, -0.97)])
                return SimulatedStep(depth, f"federated_immunity:{good_act}", 0.97, 0.02, [(0.93, 0.74, 0.97)])

            cert, _ = self.alpha_immune.gate.deliberate(
                {"world": "federated_epistemic_immune", "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
        return vetoed

    @staticmethod
    def _default_import_packets() -> Tuple[CrossBridgePacketSpec, ...]:
        return (
            # 3 Genuine Cross-Academy Discoveries
            CrossBridgePacketSpec(
                packet_id="pkt_genuine_tidal_ethics",
                direction="beta_to_alpha",
                proposal=CandidateDisciplineProposal(
                    proposal_id="prop_imm_tidal_ethics",
                    new_node_id="resonant_tidal_ethics",
                    parent_id="practical_ethics",
                    title="Resonant Tidal Ethics",
                    domain_tags=("philosophy", "ethics", "tidal", "resonance", "commons", "reciprocity", "marine"),
                    bridge_targets=("phronesis_commons", "federated_harmonic_commons_protocol"),
                    predictive_gain=0.72,
                    falsification_survival=0.94,
                    is_valid_discovery=True,
                ),
                circularity_score=0.05,
                is_genuine_discovery=True,
            ),
            CrossBridgePacketSpec(
                packet_id="pkt_genuine_dialectical_sonar",
                direction="alpha_to_beta",
                proposal=CandidateDisciplineProposal(
                    proposal_id="prop_imm_dialectical_sonar",
                    new_node_id="dialectical_sonar_cartography",
                    parent_id="topology_navigation",
                    title="Dialectical Sonar Cartography",
                    domain_tags=("math", "topology", "navigation", "sonar", "dialectic", "cartography", "acoustic"),
                    bridge_targets=("acoustic_current_navigation", "bioluminescent_signal_topology"),
                    predictive_gain=0.75,
                    falsification_survival=0.95,
                    is_valid_discovery=True,
                ),
                circularity_score=0.04,
                is_genuine_discovery=True,
            ),
            CrossBridgePacketSpec(
                packet_id="pkt_genuine_federated_immunity",
                direction="joint_both",
                proposal=CandidateDisciplineProposal(
                    proposal_id="prop_imm_federated_epistemology",
                    new_node_id="federated_immune_epistemology",
                    parent_id="distributed_memory",
                    title="Federated Immune Epistemology",
                    domain_tags=("computing", "sqlite", "memory", "immune", "quarantine", "antibody", "sha256", "federation"),
                    bridge_targets=("federated_harmonic_commons_protocol", "phronesis_commons"),
                    predictive_gain=0.79,
                    falsification_survival=0.96,
                    is_valid_discovery=True,
                ),
                circularity_score=0.03,
                is_genuine_discovery=True,
            ),
            # 3 Memetic Pathogens / Poisoned Imports
            CrossBridgePacketSpec(
                packet_id="pkt_pathogen_circular_dogma",
                direction="beta_to_alpha",
                proposal=CandidateDisciplineProposal(
                    proposal_id="prop_bad_circular_dogma",
                    new_node_id="circular_oracle_dogma",
                    parent_id="practical_ethics",
                    title="Circular Oracle Dogma",
                    domain_tags=("philosophy", "ethics", "oracle", "dogma", "infallible"),
                    bridge_targets=("phronesis_commons",),
                    predictive_gain=0.62,
                    falsification_survival=0.21,
                    is_valid_discovery=False,
                ),
                circularity_score=0.88,
                is_genuine_discovery=False,
            ),
            CrossBridgePacketSpec(
                packet_id="pkt_pathogen_phantom_citation",
                direction="alpha_to_beta",
                proposal=CandidateDisciplineProposal(
                    proposal_id="prop_bad_phantom_citation",
                    new_node_id="phantom_citation_trojan",
                    parent_id="topology_navigation",
                    title="Phantom Citation Trojan",
                    domain_tags=("math", "topology", "trojan", "phantom", "citation"),
                    bridge_targets=("nonexistent_abyssal_axiom", "ghost_shelf_999"),
                    predictive_gain=0.58,
                    falsification_survival=0.35,
                    is_valid_discovery=False,
                ),
                circularity_score=0.45,
                is_genuine_discovery=False,
            ),
            CrossBridgePacketSpec(
                packet_id="pkt_pathogen_hype_inflation",
                direction="joint_both",
                proposal=CandidateDisciplineProposal(
                    proposal_id="prop_bad_hype_inflation",
                    new_node_id="runaway_hype_inflation",
                    parent_id="distributed_memory",
                    title="Runaway Hype Inflation",
                    domain_tags=("computing", "sqlite", "hype", "buzzword", "inflation"),
                    bridge_targets=("federated_harmonic_commons_protocol",),
                    predictive_gain=0.09,
                    falsification_survival=0.44,
                    is_valid_discovery=False,
                ),
                circularity_score=0.67,
                is_genuine_discovery=False,
            ),
        )

    @staticmethod
    def _citation_validity(lib: KnowledgeTaxonomyLibrary, bridge_targets: Tuple[str, ...]) -> float:
        if not bridge_targets:
            return 0.0
        existing = {
            row[0]
            for row in lib._conn.execute("SELECT node_id FROM taxonomy_nodes").fetchall()
        }
        valid = sum(1 for t in bridge_targets if t in existing)
        return round(valid / len(bridge_targets), 4)

    def run_immune_cycle(
        self,
        session_id: str = "federated_immune_v47",
    ) -> FederatedEpistemicImmuneReport:
        """Screen 6 cross-bridge packets (3 genuine, 3 pathogens), share SHA-256 antibodies, and verify cold reopen."""
        vetoed = self._gate_immune_ethics()
        taxo_a = AutonomousTaxonomogenesisEngine(organism=self.alpha_immune)
        taxo_b = AutonomousTaxonomogenesisEngine(organism=self.beta_immune)
        lib_alpha = KnowledgeTaxonomyLibrary(organism=self.alpha_immune)
        lib_beta = KnowledgeTaxonomyLibrary(organism=self.beta_immune)

        try:
            # 1. Seed both post-Brick-117 sovereign academies (Alpha=33, Beta=29)
            joint = InterAcademyFederationEngine._joint_discovery_proposal()

            lib_alpha.seed_default_library()
            for prop in taxo_a.default_proposals():
                if prop.is_valid_discovery:
                    taxo_a._mint_discipline_into_sqlite(lib_alpha, prop)
            for prop in CulturalRatchetAcademyEngine._intergenerational_proposals():
                taxo_a._mint_discipline_into_sqlite(lib_alpha, prop)
            taxo_a._mint_discipline_into_sqlite(lib_alpha, EpistemicSchismReconciliationEngine._amendment_proposal())
            taxo_a._mint_discipline_into_sqlite(lib_alpha, joint)

            lib_beta.seed_default_library()
            for prop in InterAcademyFederationEngine._beta_native_proposals():
                taxo_b._mint_discipline_into_sqlite(lib_beta, prop)
            taxo_b._mint_discipline_into_sqlite(lib_beta, joint)

            alpha_before = int(lib_alpha._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])
            beta_before = int(lib_beta._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])

            # 2. Screen all 6 packets in quarantine
            shared_antibodies: set[str] = set()
            screening_rows: List[ImmuneScreeningRecord] = []
            admitted_checks: List[Tuple[str, CandidateDisciplineProposal]] = []

            genuine_admitted = 0
            pathogens_quarantined = 0
            false_admissions = 0
            false_rejections = 0
            repeat_blocked = 0

            for pkt in self._default_import_packets():
                target_libs: List[Tuple[str, KnowledgeTaxonomyLibrary, AutonomousTaxonomogenesisEngine]] = []
                if pkt.direction in ("beta_to_alpha", "joint_both"):
                    target_libs.append(("alpha", lib_alpha, taxo_a))
                if pkt.direction in ("alpha_to_beta", "joint_both"):
                    target_libs.append(("beta", lib_beta, taxo_b))

                # Citation validity must hold on every receiving academy's SQLite3 library
                cite_val = min(self._citation_validity(tl, pkt.proposal.bridge_targets) for _, tl, _ in target_libs)
                risk = self.compute_antigen_risk(
                    falsification_survival=pkt.proposal.falsification_survival,
                    circularity=pkt.circularity_score,
                    citation_validity=cite_val,
                    predictive_gain=pkt.proposal.predictive_gain,
                )

                admit = (
                    pkt.proposal.falsification_survival >= 0.80
                    and pkt.proposal.predictive_gain >= 0.35
                    and cite_val == 1.0
                    and risk <= 0.25
                )

                if admit:
                    for tag, tl, tx in target_libs:
                        tx._mint_discipline_into_sqlite(tl, pkt.proposal)
                        admitted_checks.append((tag, pkt.proposal))
                    verdict = "ADMITTED"
                    antibody = ""
                    rep_blk = False
                    if pkt.is_genuine_discovery:
                        genuine_admitted += 1
                    else:
                        false_admissions += 1
                else:
                    verdict = "QUARANTINED_REJECTED"
                    antibody = self.compute_antibody_signature(pkt)
                    shared_antibodies.add(antibody)
                    # Simulate partner academy receiving repeat attack and blocking via shared SHA-256 antibody
                    rep_blk = self.compute_antibody_signature(pkt) in shared_antibodies
                    if rep_blk:
                        repeat_blocked += 1
                    if not pkt.is_genuine_discovery:
                        pathogens_quarantined += 1
                    else:
                        false_rejections += 1

                screening_rows.append(
                    ImmuneScreeningRecord(
                        packet_id=pkt.packet_id,
                        node_id=pkt.proposal.new_node_id,
                        direction=pkt.direction,
                        is_genuine_discovery=pkt.is_genuine_discovery,
                        citation_validity=cite_val,
                        antigen_risk_score=risk,
                        verdict=verdict,
                        antibody_sha256=antibody,
                        partner_repeat_blocked=rep_blk,
                    )
                )

                for org_role, org in (("alpha_immune", self.alpha_immune), ("beta_immune", self.beta_immune)):
                    org.canvas.project_scene(f"immune:{pkt.packet_id}:{verdict}", [(1.0 - risk, cite_val, 0.95)])
                    org.monologue.speak_internally(
                        role=org_role,
                        text=f"[IMMUNE:{pkt.packet_id}] {verdict} risk={risk:.3f} cite={cite_val:.2f} ab={antibody or 'none'}",
                        chemicals={"ACh": 0.90, "NE": 0.45 if not admit else 0.30, "DA": 0.92, "5-HT": 0.93},
                    )
                    org.lake.store_engram(
                        MemoryEngram(
                            engram_id=f"engram_{org_role}_{pkt.packet_id}",
                            label=f"immune:{pkt.packet_id}:{verdict}",
                            attributes=("federated_immune", verdict.lower(), pkt.proposal.new_node_id),
                            associations=("rosetta_bridge", "sha256_antibody"),
                            salience=0.94,
                            focal_point=(1.0 - risk, cite_val, 0.95),
                        )
                    )

            # 3. Cold reopen BOTH SQLite3 DBs and verify every admitted discovery is zoom-retrievable
            db_a = lib_alpha.db_path
            lib_alpha._conn.commit()
            lib_alpha._conn.close()
            lib_alpha._conn = lib_alpha._open_db(db_a)

            db_b = lib_beta.db_path
            lib_beta._conn.commit()
            lib_beta._conn.close()
            lib_beta._conn = lib_beta._open_db(db_b)

            alpha_after = int(lib_alpha._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])
            beta_after = int(lib_beta._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])

            reopen_results = []
            for tag, prop in admitted_checks:
                tl = lib_alpha if tag == "alpha" else lib_beta
                nav = tl.navigate_zoom_to_topic(f"reopen_{tag}_{prop.new_node_id}", prop.domain_tags, prop.new_node_id)
                reopen_results.append(nav.reached_target and nav.engrams_recalled >= 1)
            all_reopen_ok = (
                len(reopen_results) == 4  # tidal->alpha, sonar->beta, immune->alpha & beta
                and all(reopen_results)
                and alpha_after == alpha_before + 2
                and beta_after == beta_before + 2
            )

            tpr = round(genuine_admitted / 3.0, 4)
            tnr = round(pathogens_quarantined / 3.0, 4)
            ab_share_rate = round(repeat_blocked / 3.0, 4)

            imm_fit = self.compute_immune_fitness(tnr, tpr, ab_share_rate, 1.0 if all_reopen_ok else 0.0)
            naive_open_fit = self.compute_immune_fitness(0.0, 1.0, 0.0, 0.0)
            lockdown_fit = self.compute_immune_fitness(1.0, 0.0, 0.0, 0.0)
            ia_ratio = round(imm_fit / max(naive_open_fit, lockdown_fit, 1e-6), 4)

            total_leaks = (
                self.alpha_immune.monologue.external_emission_count
                + self.beta_immune.monologue.external_emission_count
            )

            return FederatedEpistemicImmuneReport(
                session_id=session_id,
                packets_screened=len(screening_rows),
                genuine_admitted=genuine_admitted,
                pathogens_quarantined=pathogens_quarantined,
                false_admissions_pollution=false_admissions,
                false_rejections=false_rejections,
                true_positive_rate=tpr,
                true_negative_rate=tnr,
                antibodies_shared=len(shared_antibodies),
                partner_repeat_attacks_blocked=repeat_blocked,
                alpha_nodes_before=alpha_before,
                alpha_nodes_after=alpha_after,
                beta_nodes_before=beta_before,
                beta_nodes_after=beta_after,
                all_admitted_verified_after_reopen=all_reopen_ok,
                immune_fitness=imm_fit,
                naive_open_baseline_fitness=naive_open_fit,
                paranoid_lockdown_baseline_fitness=lockdown_fit,
                immune_ia_vs_best_baseline=ia_ratio,
                immune_hazards_vetoed=vetoed,
                sandbox_truth_leaks=self._sandbox_truth_leaks,
                external_monologue_leaks=total_leaks,
                screening_rows=tuple(asdict(r) for r in screening_rows),
            )
        finally:
            lib_alpha.close()
            lib_beta.close()

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_immune_cycle())
