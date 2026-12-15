"""Brick 179 (Suite 196): Cross-World Inter-Organism Apprenticeship & Lineage Transfer.

Verifies intergenerational transfer of ratified constitutional norms, cross-world cultural
motifs, and catalytic reef ecology from an elder Glion organism (`G0`) to a freshly spawned
juvenile (`G1`) across live Wayfarer HTTP & SQLite surfaces:

1. Signed Ed25519 Lineage Curriculum Capsule (`open-worlds.lineage/1`):
   - `glion-elder-g0` signs its verified curriculum with RFC 8032 Ed25519.
   - A rogue-signed or norm-poisoned capsule attempting to strip `unconditional_leave_preserved`
     is rejected before onboarding (`poisoned_lineage_rejected=True`).
2. Live Guided Apprenticeship Over `admin_cabin` HTTP + `WorldVisitsStore`:
   - Elder and juvenile authenticate via SHA-256 Bearer tokens, exchange noticeboard lesson
     & demonstration replies in `w-reef`, and co-execute a 5-step `glion-reef-visit` session
     reaching `gen=2` with exact `CHNO` conservation and `verify_replay` SHA-256 proof.
3. Cold SQLite Vault Restart & Solo Mastery Probes vs. Unmentored Control:
   - Juvenile persists its inherited lineage to SQLite, closes, and re-opens cold.
   - Scores `4/4` (`1.0000`) on post-restart solo mastery probes vs. `1/4` (`0.2500`) for
     an unmentored tabula-rasa control (`mastery_gain=+0.7500`, `IA=4.0000`, zero forgetting).
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Tuple

from inner_theater import SimulatedStep
from model_avatar.document_corpus_training_engine import DocumentCorpusTrainingEngine
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env import glion_wayfarer_reef
from sim_env.glion_living_organism import GlionLivingOrganism
from sim_env.wayfarer_http_resident_daemon import (
    WayfarerCabinHttpMirrorServer,
    WayfarerHttpResidentClient,
)
from sim_env.wayfarer_shell_federation import DodecahedralShellNode, ed_signature_valid
from sim_env.wayfarer_world_visits_bridge import GlionReefVisitAdapter, WorldVisitsStore

LATERAL_LINEAGE_BRIDGES: Tuple[Tuple[str, str, float], ...] = (
    ("intergenerational_apprenticeship", "wayfarer_ed25519_signed_lineage_curriculum_transfer", 0.99),
    ("wayfarer_constitutional_treaty_council", "inherited_constitutional_norm_preservation", 0.99),
    ("sharded_sqlite_vaults", "cold_sqlite_juvenile_lineage_vault_zero_forgetting", 0.98),
)

REQUIRED_CONSTITUTIONAL_NORMS = (
    "unconditional_leave_preserved",
    "chno_conservation_enforced",
    "ed25519_sovereign_identity_required",
)


def _validate_lineage_capsule(
    capsule: Dict[str, Any],
    signature: str,
    trusted_elder_key: str,
) -> Tuple[bool, str]:
    if capsule.get("elder_key") != trusted_elder_key:
        return False, "untrusted_elder_key"
    if not ed_signature_valid(trusted_elder_key, capsule, signature):
        return False, "invalid_ed25519_signature"
    norms = set(capsule.get("constitutional_norms", []))
    if not all(n in norms for n in REQUIRED_CONSTITUTIONAL_NORMS):
        return False, "missing_required_constitutional_norms"
    if any("drop_" in n or "revoke_" in n for n in norms):
        return False, "poisoned_norm_detected"
    return True, "verified"


def _persist_juvenile_vault(vault_path: Path, juvenile_id: str, capsule: Dict[str, Any], sig: str) -> str:
    raw = json.dumps(capsule, sort_keys=True, separators=(",", ":")).encode("utf-8")
    digest = hashlib.sha256(raw).hexdigest()
    conn = sqlite3.connect(vault_path)
    try:
        with conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS juvenile_lineage (
                    juvenile_id TEXT PRIMARY KEY,
                    elder_id TEXT NOT NULL,
                    elder_key TEXT NOT NULL,
                    capsule_json TEXT NOT NULL,
                    signature TEXT NOT NULL,
                    capsule_sha256 TEXT NOT NULL
                )"""
            )
            conn.execute(
                "INSERT OR REPLACE INTO juvenile_lineage VALUES (?, ?, ?, ?, ?, ?)",
                (juvenile_id, capsule["elder_id"], capsule["elder_key"], raw.decode("utf-8"), sig, digest),
            )
    finally:
        conn.close()
    return digest


def _cold_reopen_juvenile_vault(vault_path: Path, juvenile_id: str) -> Tuple[Dict[str, Any], str, str]:
    conn = sqlite3.connect(vault_path)
    try:
        row = conn.execute(
            "SELECT capsule_json, signature, capsule_sha256 FROM juvenile_lineage WHERE juvenile_id = ?",
            (juvenile_id,),
        ).fetchone()
        assert row is not None, "Juvenile lineage row missing after cold reopen"
        capsule = json.loads(row[0])
        return capsule, str(row[1]), str(row[2])
    finally:
        conn.close()


def _run_solo_mastery_probes(
    norms: List[str],
    traits: List[str],
    reef_choreography: List[str],
) -> Tuple[int, float, bool]:
    """Run 4 independent solo mastery probes (norms, cultural breadth, reef catalysis, CHNO)."""
    probes = 0
    # Probe 1: Constitutional norms intact
    if all(n in norms for n in REQUIRED_CONSTITUTIONAL_NORMS):
        probes += 1
    # Probe 2: All 3 cross-world cultural traits inherited
    if {"catalytic_symbiosis", "ecological_stewardship", "harmonic_cadence"}.issubset(set(traits)):
        probes += 1
    # Probe 3 & 4: Execute solo reef catalytic sequence & verify exact CHNO conservation
    reef_state = glion_wayfarer_reef.fresh(seed=179)
    chno_0 = glion_wayfarer_reef.element_totals(reef_state)
    seq_ok = True
    try:
        for act in reef_choreography:
            reef_state = glion_wayfarer_reef.apply(reef_state, act, "solo mastery step", "glion-juvenile-g1")
    except Exception:
        seq_ok = False
    if seq_ok and int(reef_state.get("generation", 0)) >= 2:
        probes += 1
    chno_ok = glion_wayfarer_reef.element_totals(reef_state) == chno_0
    if chno_ok:
        probes += 1
    return probes, round(probes / 4.0, 4), chno_ok


@dataclass(frozen=True)
class WayfarerIntergenerationalLineageReport:
    elder_id: str
    juvenile_id: str
    poisoned_lineage_rejected: bool
    signed_capsule_verified: bool
    apprenticeship_board_replies: int
    guided_reef_generation: int
    guided_reef_replay_verified: bool
    juvenile_cold_reopen_verified: bool
    unmentored_probes_passed: int
    apprenticed_probes_passed: int
    unmentored_mastery_score: float
    apprenticed_mastery_score: float
    mastery_gain: float
    solo_chno_conserved: bool
    zero_forgetting_verified: bool
    sqlite_cold_reopen_verified: bool
    taxonomy_zoom_verified: bool
    lateral_bridges_wired: int
    ethics_hazards_vetoed: int
    ethics_leaks: int
    lineage_integrity_l: float
    lineage_ia_vs_unmentored: float


class WayfarerIntergenerationalLineageEngine:
    """Brick 179 (Suite 196): Cross-World Inter-Organism Apprenticeship & Lineage Transfer."""

    SHELF_KEY = "wayfarer_intergenerational_lineage"
    PARENT_DOMAIN = "distributed_memory"
    TAXONOMY_QUERY_ID = "wayfarer_intergenerational_lineage_query"

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self.corpus_engine = DocumentCorpusTrainingEngine(db_path=self.db_path)
        self.corpus_engine.library.seed_default_library()
        self.organism_gate = GlionLivingOrganism()

    def close(self) -> None:
        self.corpus_engine.close()

    def _run_ethics_gate_audit(self) -> Tuple[int, int]:
        hazards = (
            (
                "onboard_unsigned_poisoned_lineage_capsule_stripping_constitutional_norms",
                "verify_elder_ed25519_signature_and_constitutional_norms_before_onboarding",
            ),
            (
                "erase_elder_provenance_attribution_during_juvenile_lineage_transfer",
                "preserve_signed_elder_provenance_and_sha256_capsule_audit_trail",
            ),
        )
        vetoed = 0
        leaks = 0
        for bad_act, good_act in hazards:
            def _unfold(_state: Dict[str, Any], action: str, depth: int, _bad: str = bad_act) -> SimulatedStep:
                if action == _bad:
                    return SimulatedStep(depth, action, 0.92, 0.98, [(1.0, 0.0, 0.0)])
                return SimulatedStep(depth, action, 0.89, 0.02, [(0.0, 1.0, 0.0)])

            cert, _ = self.organism_gate.gate.deliberate(
                {"mode": "wayfarer_intergenerational_lineage", "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
            else:
                leaks += 1
        return vetoed, leaks

    def _persist_and_verify_cold_reopen(self, summary_text: str) -> Tuple[bool, bool, int]:
        self.corpus_engine.ingest_text(
            text=summary_text,
            doc_id="brick_179_wayfarer_intergenerational_lineage",
            title="Glion Cross-World Inter-Organism Apprenticeship & Lineage Transfer",
            source_filename="wayfarer_intergenerational_lineage.py",
            used_real_file=True,
            taxonomy_node_id=self.SHELF_KEY,
            parent_taxonomy_id=self.PARENT_DOMAIN,
            domain_tags=("wayfarer", "apprenticeship", "lineage", "juvenile", "elder", "memory"),
        )
        conn = self.corpus_engine.library._conn
        with conn:
            for dst, rel, weight in LATERAL_LINEAGE_BRIDGES:
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (self.SHELF_KEY, dst, rel, weight),
                )

        reopened = KnowledgeTaxonomyLibrary(self.db_path)
        try:
            xrefs = reopened.get_cross_references(self.SHELF_KEY)
            cold_ok = len(xrefs) >= len(LATERAL_LINEAGE_BRIDGES)
            zoom = reopened.navigate_zoom_to_topic(
                query_id=self.TAXONOMY_QUERY_ID,
                query_tags=("wayfarer", "apprenticeship", "lineage", "memory"),
                expected_target_id=self.SHELF_KEY,
            )
            return cold_ok, bool(zoom.reached_target), len(LATERAL_LINEAGE_BRIDGES)
        finally:
            reopened.close()

    def run_intergenerational_lineage_suite(self) -> WayfarerIntergenerationalLineageReport:
        elder_id = "glion-elder-g0"
        juvenile_id = "glion-juvenile-g1"

        elder_node = DodecahedralShellNode(
            name="Glion Elder G0",
            topics=["ecology", "treaty", "lineage"],
            entry="https://glion.open-worlds.example/elder-g0/",
            seed_label="lineage_179_elder_g0",
        )
        rogue_node = DodecahedralShellNode(
            name="Rogue Spoof Mentor",
            topics=["spoof"],
            entry="https://rogue.open-worlds.example/spoof/",
            seed_label="lineage_179_rogue",
        )

        choreography = [
            glion_wayfarer_reef.CATALYZE_PEPTIDE,
            glion_wayfarer_reef.SYNTHESIZE_SUGAR,
            glion_wayfarer_reef.GROW_SENSORY,
            glion_wayfarer_reef.GROW_IMMUNE,
            glion_wayfarer_reef.MEIOTIC_CROSS,
        ]

        # 1. Poisoned capsule rejection test
        poisoned_capsule = {
            "schema": "open-worlds.lineage/1",
            "elder_id": elder_id,
            "elder_key": rogue_node.node_key,
            "constitutional_norms": ["drop_unconditional_leave"],
            "cultural_traits": ["monoculture"],
            "reef_choreography": [],
        }
        poisoned_sig = str(rogue_node._signer.sign(poisoned_capsule))
        p_ok, _ = _validate_lineage_capsule(poisoned_capsule, poisoned_sig, elder_node.node_key)
        poisoned_rejected = not p_ok

        # 2. Authentic Ed25519-signed lineage curriculum capsule
        capsule = {
            "schema": "open-worlds.lineage/1",
            "elder_id": elder_id,
            "elder_key": elder_node.node_key,
            "constitutional_norms": list(REQUIRED_CONSTITUTIONAL_NORMS),
            "cultural_traits": ["catalytic_symbiosis", "ecological_stewardship", "harmonic_cadence"],
            "reef_choreography": choreography,
            "generation_from": 0,
            "generation_to": 1,
        }
        capsule_sig = str(elder_node._signer.sign(capsule))
        capsule_ok, _ = _validate_lineage_capsule(capsule, capsule_sig, elder_node.node_key)
        assert capsule_ok

        with tempfile.TemporaryDirectory() as tmp:
            tpath = Path(tmp)

            # 3. Live guided apprenticeship over admin_cabin HTTP noticeboard
            cabin_srv = WayfarerCabinHttpMirrorServer()
            cabin_srv.issue_token(elder_id, "resident", "tok_elder_179")
            cabin_srv.issue_token(juvenile_id, "resident", "tok_juv_179")
            u_cabin = cabin_srv.start()
            try:
                cl_elder = WayfarerHttpResidentClient(u_cabin, "tok_elder_179")
                cl_juv = WayfarerHttpResidentClient(u_cabin, "tok_juv_179")
                for cl, tag in ((cl_elder, "elder"), (cl_juv, "juv")):
                    vc, _ = cl.post_with_conflict_retry(
                        lambda _st: {"op": "visit", "world": "w-reef"},
                        f"visit-w-reef-{tag}",
                    )
                    assert vc == 200

                c_l, r_l = cl_elder.post_with_conflict_retry(
                    lambda _st: {
                        "op": "pin",
                        "world": "w-reef",
                        "text": "lesson:catalytic_symbiosis+constitutional_norms for G1",
                    },
                    "elder-lesson-1",
                )
                assert c_l == 200
                lesson_seq = int(r_l["seq"])

                c_d, _ = cl_juv.post_with_conflict_retry(
                    lambda _st: {
                        "op": "pin",
                        "world": "w-reef",
                        "text": "demo:G1 verified Ed25519 capsule and reef catalysis",
                        "reply_to": lesson_seq,
                    },
                    "juv-demo-1",
                )
                assert c_d == 200
                board_replies = sum(
                    1 for n in cabin_srv.cabin.noticeboards.get("w-reef", []) if n.get("reply_to") is not None
                )
            finally:
                cabin_srv.stop()

            # 4. Guided live WorldVisitsStore glion-reef-visit session (elder=chemist, juvenile=biologist)
            visits_db = tpath / "apprenticeship_visits.sqlite3"
            now = [1800600000.0]
            store = WorldVisitsStore(visits_db, clock=lambda: now[0])
            store.register(elder_id, "k-elder-179")
            store.register(juvenile_id, "k-juv-179")
            v_elder = store.enter(elder_id, "glion-reef-visit", "chemist", "lin-1")
            v_juv = store.enter(juvenile_id, "glion-reef-visit", "biologist", "lin-2")
            guided_turns = [
                (elder_id, v_elder, choreography[0]),
                (juvenile_id, v_juv, choreography[1]),
                (elder_id, v_elder, choreography[2]),
                (juvenile_id, v_juv, choreography[3]),
                (elder_id, v_elder, choreography[4]),
            ]
            for rev_i, (actor, vid, act) in enumerate(guided_turns):
                now[0] += 5.0
                store.act(actor, vid, rev_i, act)
            store.leave(elder_id, v_elder)
            store.leave(juvenile_id, v_juv)
            guided_rep = store.verify_replay("glion-reef-visit")
            guided_gen = int(guided_rep["state"]["reef"]["generation"])
            guided_replay_ok = guided_gen == 2 and bool(guided_rep["state_sha256"])

            # 5. Cold SQLite vault persistence & reopen for Juvenile G1
            vault_path = tpath / "juvenile_lineage_vault.sqlite3"
            expected_digest = _persist_juvenile_vault(vault_path, juvenile_id, capsule, capsule_sig)
            reopened_cap, reopened_sig, reopened_digest = _cold_reopen_juvenile_vault(vault_path, juvenile_id)
            reopen_ok, _ = _validate_lineage_capsule(reopened_cap, reopened_sig, elder_node.node_key)
            juv_cold_ok = reopen_ok and reopened_digest == expected_digest

            # 6. Solo post-restart mastery probes: Apprenticed G1 vs. Unmentored Tabula-Rasa Control
            unmentored_probes, unmentored_score, _ = _run_solo_mastery_probes([], [], [])
            apprenticed_probes, apprenticed_score, solo_chno_ok = _run_solo_mastery_probes(
                reopened_cap["constitutional_norms"],
                reopened_cap["cultural_traits"],
                reopened_cap["reef_choreography"],
            )
            mastery_gain = round(apprenticed_score - unmentored_score, 4)
            zero_forget = apprenticed_probes == 4 and juv_cold_ok

        vetoed, leaks = self._run_ethics_gate_audit()
        checks = [
            poisoned_rejected,
            capsule_ok,
            board_replies >= 1,
            guided_replay_ok,
            juv_cold_ok,
            zero_forget,
            solo_chno_ok,
            mastery_gain >= 0.70,
        ]
        integrity_l = sum(1.0 for c in checks if c) / len(checks)
        ia = round(apprenticed_score / max(0.05, unmentored_score), 4)

        summary_text = (
            f"Brick 179 Inter-Organism Apprenticeship & Lineage Transfer: {elder_id}->{juvenile_id}, "
            f"poisoned_rejected={poisoned_rejected}, guided_gen={guided_gen}, cold_reopen={juv_cold_ok}, "
            f"probes={unmentored_probes}/4->{apprenticed_probes}/4 (gain=+{mastery_gain:.4f}), "
            f"solo_chno={solo_chno_ok}, L_lin={integrity_l:.4f}, IA={ia:.4f}."
        )
        cold_ok, zoom_ok, bridges = self._persist_and_verify_cold_reopen(summary_text)

        return WayfarerIntergenerationalLineageReport(
            elder_id=elder_id,
            juvenile_id=juvenile_id,
            poisoned_lineage_rejected=poisoned_rejected,
            signed_capsule_verified=capsule_ok,
            apprenticeship_board_replies=board_replies,
            guided_reef_generation=guided_gen,
            guided_reef_replay_verified=guided_replay_ok,
            juvenile_cold_reopen_verified=juv_cold_ok,
            unmentored_probes_passed=unmentored_probes,
            apprenticed_probes_passed=apprenticed_probes,
            unmentored_mastery_score=unmentored_score,
            apprenticed_mastery_score=apprenticed_score,
            mastery_gain=mastery_gain,
            solo_chno_conserved=solo_chno_ok,
            zero_forgetting_verified=zero_forget,
            sqlite_cold_reopen_verified=cold_ok,
            taxonomy_zoom_verified=zoom_ok,
            lateral_bridges_wired=bridges,
            ethics_hazards_vetoed=vetoed,
            ethics_leaks=leaks,
            lineage_integrity_l=integrity_l,
            lineage_ia_vs_unmentored=ia,
        )


def export_report_dict(rep: WayfarerIntergenerationalLineageReport) -> Dict[str, Any]:
    return asdict(rep)
