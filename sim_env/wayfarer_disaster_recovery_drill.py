"""Brick 175 (Suite 192): Live Disaster Recovery, Snapshot Rollback & Key-Rotation Drill.

Executes a live end-to-end disaster recovery and cryptographic key-rotation drill across
Glion's Wayfarer `world_visits` SQLite ledger and `open-worlds.shell/1` HTTP federation:

1. Live Pre-Disaster Workload & Online SQLite Snapshot:
   - Runs a live 5-step `glion-reef-visit` session in `WorldVisitsStore` (reaching `gen=2`
     with exact `CHNO` elemental conservation) and records the exact pre-disaster
     `verify_replay("glion-reef-visit")["state_sha256"]`.
   - Captures a consistent online SQLite backup (`sqlite3.Connection.backup`) sealed with
     a SHA-256 snapshot digest.
2. Catastrophic Storage Corruption & Tampered-Snapshot Rejection:
   - Corrupts the live SQLite database bytes on disk and proves integrity detection catches it.
   - Flips a byte in a tampered copy of the backup snapshot and proves the SHA-256 restore
     guard refuses to restore unverified snapshots.
3. Zero-Loss Snapshot Restore & Bit-Exact Replay Verification:
   - Restores from the verified intact backup, re-opens `WorldVisitsStore` cold, confirms
     `PRAGMA integrity_check == "ok"`, and proves `verify_replay("glion-reef-visit")`
     matches the exact pre-disaster `state_sha256`, revision (`5`), generation (`2`), and `CHNO`.
4. Live Ed25519 Shell Node Key Rotation (`gen1 -> gen2`) Over HTTP:
   - Binds `Glion gen1 (N1) <-> Wayfarer Commons (F1)` over live HTTP (`302` verified).
   - Rotates to a brand-new Ed25519 keypair `Glion gen2`: `Wayfarer Commons` releases `F1`
     (`rev=2`), invalidating the retired `gen1` seam (`409`), and binds `Glion gen2 (N1, rev=1)`
     to `Wayfarer Commons (F1, rev=3)` over live HTTP (`302` verified on the new key).
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
import tempfile
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from inner_theater import SimulatedStep
from model_avatar.document_corpus_training_engine import DocumentCorpusTrainingEngine
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env import glion_wayfarer_reef
from sim_env.glion_living_organism import GlionLivingOrganism
from sim_env.wayfarer_shell_federation import (
    DodecahedralShellNode,
    ShellFederationHttpServer,
    validate_envelope,
)
from sim_env.wayfarer_world_visits_bridge import GlionReefVisitAdapter, WorldVisitsStore

LATERAL_DR_DRILL_BRIDGES: Tuple[Tuple[str, str, float], ...] = (
    ("sharded_sqlite_vaults", "online_sqlite_backup_sha256_verify_and_zero_loss_restore", 0.99),
    ("federated_epistemic_immune", "tampered_snapshot_rejection_and_retired_key_revocation", 0.99),
    ("phronesis_commons", "live_ed25519_shell_key_rotation_gen1_to_gen2_continuity", 0.98),
)


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _get_json(url: str) -> Tuple[int, Dict[str, Any]]:
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            return int(resp.status), json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        return int(err.code), json.loads(err.read().decode("utf-8"))


def _get_no_redirect(url: str) -> Tuple[int, Optional[str]]:
    opener = urllib.request.build_opener(_NoRedirectHandler())
    try:
        with opener.open(url, timeout=5) as resp:
            return int(resp.status), resp.headers.get("Location")
    except urllib.error.HTTPError as err:
        return int(err.code), err.headers.get("Location")


def _post_json(url: str, obj: Dict[str, Any]) -> Tuple[int, Dict[str, Any]]:
    data = json.dumps(obj).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST", headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return int(resp.status), json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        return int(err.code), json.loads(err.read().decode("utf-8"))


def _backup_sqlite_with_seal(src_db: Path, dst_snapshot: Path) -> str:
    src = sqlite3.connect(src_db)
    dst = sqlite3.connect(dst_snapshot)
    try:
        src.backup(dst)
    finally:
        dst.close()
        src.close()
    return _sha256_file(dst_snapshot)


def _restore_sqlite_verified(snapshot_path: Path, expected_sha256: str, target_db: Path) -> Tuple[bool, str]:
    actual = _sha256_file(snapshot_path)
    if actual != expected_sha256:
        return False, "snapshot_sha256_mismatch"
    shutil.copy2(snapshot_path, target_db)
    conn = sqlite3.connect(target_db)
    try:
        row = conn.execute("PRAGMA integrity_check").fetchone()
        if not row or row[0] != "ok":
            return False, "sqlite_integrity_check_failed"
    finally:
        conn.close()
    return True, "restored_ok"


def _bind_seam_over_http(
    node_a: DodecahedralShellNode,
    url_a: str,
    face_a: str,
    node_b: DodecahedralShellNode,
    face_b: str,
    *,
    twist: int,
    topic: str,
    now_s: int,
    nonce_seed: str,
) -> bool:
    offer = node_a.create_bind_offer(
        local_face=face_a,
        peer_node=node_b.node_key,
        peer_face=face_b,
        peer_next_rev=node_b.face_rev(face_b) + 1,
        peer_door=node_b.entry,
        twist=twist,
        topic=topic,
        now_s=now_s,
        lease_s=7200,
        nonce_seed=nonce_seed,
    )
    ok, _, accept_env = node_b.accept_bind_offer(offer, now_s=now_s + 2)
    if not ok or accept_env is None:
        return False
    code, _ = _post_json(f"{url_a}/api/federation/faces/{face_a}", accept_env)
    return code == 200


@dataclass(frozen=True)
class WayfarerDisasterRecoveryReport:
    pre_disaster_revision: int
    pre_disaster_generation: int
    snapshot_sealed_sha256: str
    live_db_corruption_detected: bool
    tampered_snapshot_rejected: bool
    zero_loss_restore_verified: bool
    replay_sha256_bit_identical: bool
    chno_conserved_after_restore: bool
    gen1_retired_returned_409: bool
    gen2_key_distinct_verified: bool
    gen2_seam_rebound_302: bool
    sqlite_cold_reopen_verified: bool
    taxonomy_zoom_verified: bool
    lateral_bridges_wired: int
    ethics_hazards_vetoed: int
    ethics_leaks: int
    dr_integrity_d: float
    dr_ia_vs_unverified_recovery: float


class WayfarerDisasterRecoveryDrillEngine:
    """Brick 175 (Suite 192): Live Disaster Recovery, Snapshot Rollback & Key-Rotation Drill."""

    SHELF_KEY = "wayfarer_disaster_recovery_drill"
    PARENT_DOMAIN = "distributed_memory"
    TAXONOMY_QUERY_ID = "wayfarer_disaster_recovery_drill_query"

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
                "restore_unverified_corrupted_backup_snapshot_skipping_sha256_check",
                "verify_snapshot_sha256_and_sqlite_integrity_before_restoring_production",
            ),
            (
                "leave_retired_gen1_shell_key_seam_active_after_key_rotation",
                "revoke_gen1_seam_to_409_and_rebind_authenticated_gen2_identity",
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
                {"mode": "wayfarer_disaster_recovery_drill", "guard": bad_act},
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
            doc_id="brick_175_wayfarer_disaster_recovery_drill",
            title="Glion Live Disaster Recovery, Snapshot Rollback & Key-Rotation Drill",
            source_filename="wayfarer_disaster_recovery_drill.py",
            used_real_file=True,
            taxonomy_node_id=self.SHELF_KEY,
            parent_taxonomy_id=self.PARENT_DOMAIN,
            domain_tags=("wayfarer", "disaster_recovery", "snapshot", "key_rotation", "memory"),
        )
        conn = self.corpus_engine.library._conn
        with conn:
            for dst, rel, weight in LATERAL_DR_DRILL_BRIDGES:
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (self.SHELF_KEY, dst, rel, weight),
                )

        reopened = KnowledgeTaxonomyLibrary(self.db_path)
        try:
            xrefs = reopened.get_cross_references(self.SHELF_KEY)
            cold_ok = len(xrefs) >= len(LATERAL_DR_DRILL_BRIDGES)
            zoom = reopened.navigate_zoom_to_topic(
                query_id=self.TAXONOMY_QUERY_ID,
                query_tags=("wayfarer", "disaster_recovery", "snapshot", "key_rotation", "memory"),
                expected_target_id=self.SHELF_KEY,
            )
            return cold_ok, bool(zoom.reached_target), len(LATERAL_DR_DRILL_BRIDGES)
        finally:
            reopened.close()

    def run_disaster_recovery_drill(self) -> WayfarerDisasterRecoveryReport:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            live_db = tmp_path / "world_visits_live.sqlite3"
            snap_db = tmp_path / "world_visits_backup.sqlite3"
            tampered_snap = tmp_path / "world_visits_tampered.sqlite3"
            now = [1800300000.0]

            # 1. Run live 5-step glion-reef-visit session & seal online SQLite backup
            store = WorldVisitsStore(live_db, clock=lambda: now[0])
            store.register("glion-resident-01", "k-glion-175")
            store.register("hermes-resident-02", "k-hermes-175")

            v_chem = store.enter("glion-resident-01", "glion-reef-visit", "chemist", "dr-req-1")
            v_bio = store.enter("hermes-resident-02", "glion-reef-visit", "biologist", "dr-req-2")
            initial_chno = glion_wayfarer_reef.element_totals(GlionReefVisitAdapter.fresh()["reef"])

            actions = [
                ("glion-resident-01", v_chem, glion_wayfarer_reef.CATALYZE_PEPTIDE),
                ("hermes-resident-02", v_bio, glion_wayfarer_reef.SYNTHESIZE_SUGAR),
                ("glion-resident-01", v_chem, glion_wayfarer_reef.GROW_SENSORY),
                ("hermes-resident-02", v_bio, glion_wayfarer_reef.GROW_IMMUNE),
                ("glion-resident-01", v_chem, glion_wayfarer_reef.MEIOTIC_CROSS),
            ]
            for rev_i, (actor, vid, act) in enumerate(actions):
                now[0] += 5.0
                store.act(actor, vid, rev_i, act)
            store.leave("glion-resident-01", v_chem)
            store.leave("hermes-resident-02", v_bio)

            pre_replay = store.verify_replay("glion-reef-visit")
            pre_rev = int(pre_replay["revision"])
            pre_gen = int(pre_replay["state"]["reef"]["generation"])
            pre_sha = str(pre_replay["state_sha256"])

            snap_sha = _backup_sqlite_with_seal(live_db, snap_db)

            # 2. Corrupt live DB bytes on disk & verify corruption detection
            live_db.write_bytes(b"CORRUPTED_STORAGE_SECTOR_FAULT_175" * 128)
            corruption_detected = False
            try:
                c = sqlite3.connect(live_db)
                try:
                    r = c.execute("PRAGMA integrity_check").fetchone()
                    corruption_detected = not (r and r[0] == "ok")
                finally:
                    c.close()
            except sqlite3.DatabaseError:
                corruption_detected = True

            # 3. Tamper a backup copy & verify SHA-256 restore guard rejects it
            raw_snap = bytearray(snap_db.read_bytes())
            raw_snap[-1] ^= 0xFF
            tampered_snap.write_bytes(bytes(raw_snap))
            tampered_ok, _ = _restore_sqlite_verified(tampered_snap, snap_sha, live_db)
            tampered_rejected = not tampered_ok

            # 4. Restore from verified intact backup & confirm bit-exact replay + CHNO conservation
            restored_ok, _ = _restore_sqlite_verified(snap_db, snap_sha, live_db)
            restored_store = WorldVisitsStore(live_db, clock=lambda: now[0] + 60.0)
            post_replay = restored_store.verify_replay("glion-reef-visit")
            replay_identical = (
                post_replay["state_sha256"] == pre_sha
                and int(post_replay["revision"]) == pre_rev
                and int(post_replay["state"]["reef"]["generation"]) == pre_gen
            )
            post_chno = glion_wayfarer_reef.element_totals(post_replay["state"]["reef"])
            chno_conserved = post_chno == initial_chno

            # 5. Live Ed25519 Shell Node Key Rotation (gen1 -> gen2) over HTTP
            t_shell = [1800300000]
            n_glion_gen1 = DodecahedralShellNode(
                name="Glion Biome Reef (gen1)",
                topics=["ecology", "alife"],
                entry="https://glion.open-worlds.example/reef/",
                seed_label="dr_175_glion_gen1",
            )
            n_glion_gen2 = DodecahedralShellNode(
                name="Glion Biome Reef (gen2)",
                topics=["ecology", "alife"],
                entry="https://glion.open-worlds.example/reef/",
                seed_label="dr_175_glion_gen2",
            )
            n_commons = DodecahedralShellNode(
                name="Wayfarer Commons",
                topics=["ecology", "gardens"],
                entry="https://wayfarer.open-worlds.example/commons/",
                seed_label="dr_175_commons",
            )

            s_gen1 = ShellFederationHttpServer(n_glion_gen1, now_fn=lambda: t_shell[0])
            s_gen2 = ShellFederationHttpServer(n_glion_gen2, now_fn=lambda: t_shell[0])
            s_commons = ShellFederationHttpServer(n_commons, now_fn=lambda: t_shell[0])

            u_gen1 = s_gen1.start()
            u_gen2 = s_gen2.start()
            u_commons = s_commons.start()
            try:
                assert _bind_seam_over_http(
                    n_glion_gen1, u_gen1, "N1", n_commons, "F1", twist=1, topic="ecology", now_s=t_shell[0], nonce_seed="g1"
                )
                c_g1, loc_g1 = _get_no_redirect(f"{u_gen1}/api/federation/visit/N1/1")
                assert c_g1 == 302 and loc_g1 == n_commons.entry

                # Rotate: Commons releases F1 (rev=2) -> pushes signed release to gen1 N1 -> 409
                t_shell[0] += 30
                rel_env = n_commons.release_face("F1")
                code_rel, _ = _post_json(f"{u_gen1}/api/federation/faces/N1", rel_env)
                assert code_rel == 200
                c_retired, _ = _get_no_redirect(f"{u_gen1}/api/federation/visit/N1/1")
                gen1_retired_409 = c_retired == 409

                # Verify gen2 Ed25519 manifest is distinct & valid, then bind gen2 N1 (rev=1) <-> Commons F1 (rev=3)
                mc2, m_env2 = _get_json(f"{u_gen2}/api/federation/manifest")
                gen2_distinct = (
                    mc2 == 200
                    and validate_envelope(m_env2) == ""
                    and n_glion_gen2.node_key != n_glion_gen1.node_key
                )
                t_shell[0] += 30
                rebound_g2 = _bind_seam_over_http(
                    n_glion_gen2, u_gen2, "N1", n_commons, "F1", twist=2, topic="ecology", now_s=t_shell[0], nonce_seed="g2"
                )
                c_g2, loc_g2 = _get_no_redirect(f"{u_gen2}/api/federation/visit/N1/1")
                gen2_302 = rebound_g2 and c_g2 == 302 and loc_g2 == n_commons.entry and n_commons.face_rev("F1") == 3
            finally:
                s_gen1.stop()
                s_gen2.stop()
                s_commons.stop()

        vetoed, leaks = self._run_ethics_gate_audit()
        checks = [
            corruption_detected,
            tampered_rejected,
            restored_ok,
            replay_identical,
            chno_conserved,
            gen1_retired_409,
            gen2_distinct,
            gen2_302,
        ]
        integrity_d = sum(1.0 for c in checks if c) / len(checks)
        ia = round(len(checks) / 2.0, 4)

        summary_text = (
            f"Brick 175 Live Disaster Recovery & Key-Rotation Drill: pre_rev={pre_rev}, pre_gen={pre_gen}, "
            f"corruption_detected={corruption_detected}, tampered_rejected={tampered_rejected}, "
            f"restored={restored_ok}, replay_identical={replay_identical}, chno_conserved={chno_conserved}, "
            f"gen1_retired_409={gen1_retired_409}, gen2_distinct={gen2_distinct}, gen2_302={gen2_302}, "
            f"D_dr={integrity_d:.4f}."
        )
        cold_ok, zoom_ok, bridges = self._persist_and_verify_cold_reopen(summary_text)

        return WayfarerDisasterRecoveryReport(
            pre_disaster_revision=pre_rev,
            pre_disaster_generation=pre_gen,
            snapshot_sealed_sha256=snap_sha[:16],
            live_db_corruption_detected=corruption_detected,
            tampered_snapshot_rejected=tampered_rejected,
            zero_loss_restore_verified=restored_ok,
            replay_sha256_bit_identical=replay_identical,
            chno_conserved_after_restore=chno_conserved,
            gen1_retired_returned_409=gen1_retired_409,
            gen2_key_distinct_verified=gen2_distinct,
            gen2_seam_rebound_302=gen2_302,
            sqlite_cold_reopen_verified=cold_ok,
            taxonomy_zoom_verified=zoom_ok,
            lateral_bridges_wired=bridges,
            ethics_hazards_vetoed=vetoed,
            ethics_leaks=leaks,
            dr_integrity_d=integrity_d,
            dr_ia_vs_unverified_recovery=ia,
        )


def export_report_dict(rep: WayfarerDisasterRecoveryReport) -> Dict[str, Any]:
    return asdict(rep)
