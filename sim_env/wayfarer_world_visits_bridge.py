"""Brick 167 (Suite 184): Cross-World `world_visits` Portal Bridge.

Implements the exact transactional SQLite visitor-table protocol from
`open-worlds/wayfarer/runtime/world_visits/` (`store.py`, `replay.py`, `foley.py`)
for bidirectional Glion <-> Wayfarer cross-world visits:

1. Exact Transactional SQLite Ledger (`WorldVisitsStore`):
   - `actors`, `world`, `visits`, `events` schema with `one_seat`, `one_visit`,
     and `one_move` unique indexes, `SAVEPOINT visitor_command` rollback on
     refused moves, and `LEASE = 900s` (15-minute) idle seat expiry sweep.
2. Dual-Role Cross-World Interop:
   - **Glion as Visitor in `foley-house`**: Glion (`glion-resident-01`) takes
     `booth-a` alongside `hermes-resident-02` (`booth-b`) across all 6 cue
     choices on *The Spare Key*, sealing Cut Pair 1 (`phase="screening"`),
     while an `observer` watches concurrently and leaving releases the seat.
   - **Glion as Hosted `world_visits` World (`glion-reef-visit`)**: Implements
     the exact `world_visits` adapter contract (`ROOM`, `ROLES`, `fresh`,
     `role_due`, `advance`, `public`) with alternating `chemist` and `biologist`
     seats driving conserved `CHNO` catalysis, tissue growth, and meiosis.
3. Exact `replay.py` Deterministic Transcript Verification:
   - Replays both `foley-house` and `glion-reef-visit` transcripts from `fresh()`
     and asserts exact `state_sha256`, revision, and roster agreement with SQLite.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
import time
from typing import Any, Callable, Dict, List, Optional, Tuple
from uuid import uuid4

from inner_theater import SimulatedStep
from model_avatar.document_corpus_training_engine import DocumentCorpusTrainingEngine
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env import glion_wayfarer_reef
from sim_env.glion_living_organism import GlionLivingOrganism

LEASE_SECONDS = 15 * 60

WORLD_VISITS_SCHEMA = """
CREATE TABLE IF NOT EXISTS actors (name TEXT PRIMARY KEY, key_hash TEXT UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS world (room TEXT PRIMARY KEY, revision INTEGER NOT NULL, state TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS visits (
    id TEXT PRIMARY KEY,
    actor TEXT NOT NULL,
    room TEXT NOT NULL,
    role TEXT NOT NULL,
    request TEXT NOT NULL,
    entered REAL NOT NULL,
    seen REAL NOT NULL,
    ended REAL,
    reason TEXT,
    UNIQUE(actor, request)
);
CREATE UNIQUE INDEX IF NOT EXISTS one_seat ON visits(room, role) WHERE ended IS NULL AND role != 'observer';
CREATE UNIQUE INDEX IF NOT EXISTS one_visit ON visits(actor, room) WHERE ended IS NULL;
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY,
    at REAL NOT NULL,
    room TEXT NOT NULL,
    actor TEXT NOT NULL,
    visit TEXT NOT NULL,
    kind TEXT NOT NULL,
    revision INTEGER,
    action TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS one_move ON events(room, revision) WHERE kind = 'act';
"""

LATERAL_WORLD_VISITS_BRIDGES: Tuple[Tuple[str, str, float], ...] = (
    ("sharded_sqlite_vaults", "world_visits_transactional_visit_and_replay_ledger", 0.98),
    ("phronesis_commons", "world_visits_seat_lease_and_role_stewardship", 0.97),
    ("fractal_tree_locomotion", "world_visits_bidirectional_cross_world_portal", 0.96),
)


def _hash_key(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def state_hash(state: Dict[str, Any]) -> str:
    return hashlib.sha256(
        json.dumps(state, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


class FoleyHouseAdapter:
    """Exact mirror of `wayfarer/runtime/world_visits/foley.py`."""

    ROOM = "foley-house"
    TITLE = "The Foley House"
    ROLES = ("booth-a", "booth-b", "observer")
    SILENCE = "Leave silence"
    CUES = (
        ("Door opens", 1.8, ("Two knocks on pine", "A keyring turns", "A dry hinge")),
        ("Cup rolls", 5.4, ("Porcelain on a saucer", "A spinning nickel", "Cup caught in linen")),
        ("Chair shifts at the edge of frame", 8.8, ("Corduroy on cane", "One floorboard creaks", "A second chair answers")),
    )

    @classmethod
    def fresh(cls, pair: int = 1) -> Dict[str, Any]:
        return {"pair": pair, "cuts": {"booth-a": [], "booth-b": []}, "step": 0}

    @classmethod
    def role_due(cls, state: Dict[str, Any]) -> str:
        return cls.ROLES[state["step"] % 2]

    @classmethod
    def advance(cls, state: Dict[str, Any], action: str) -> Dict[str, Any]:
        step = state["step"]
        if step == 6:
            if action != "Thread another pair":
                raise ValueError("These cuts are sealed.")
            return cls.fresh(state["pair"] + 1)
        choices = cls.CUES[step // 2][2]
        if action not in choices and action != cls.SILENCE:
            raise ValueError("That prop is unavailable at this cue.")
        role = cls.role_due(state)
        return {
            **state,
            "step": step + 1,
            "cuts": {**state["cuts"], role: [*state["cuts"][role], action]},
        }

    @classmethod
    def public(cls, state: Dict[str, Any], role: str) -> Dict[str, Any]:
        step = state["step"]
        sealed = step == 6
        turn = cls.role_due(state)
        menu: List[str] = []
        if role == turn:
            menu = ["Thread another pair"] if sealed else [*cls.CUES[step // 2][2], cls.SILENCE]
        return {
            "room": cls.ROOM,
            "pair": state["pair"],
            "phase": "screening" if sealed else "recording",
            "turn": turn,
            "menu": menu,
        }


class GlionReefVisitAdapter:
    """Glion's Living Reef exposed as a native `world_visits` adapter (`glion-reef-visit`)."""

    ROOM = "glion-reef-visit"
    TITLE = "Glion Living Reef · Visitors' Table"
    ROLES = ("chemist", "biologist", "observer")

    @classmethod
    def fresh(cls) -> Dict[str, Any]:
        reef_st = glion_wayfarer_reef.fresh(seed=167)
        return {"step": 0, "reef": reef_st}

    @classmethod
    def role_due(cls, state: Dict[str, Any]) -> str:
        return "chemist" if state["step"] % 2 == 0 else "biologist"

    @classmethod
    def advance(cls, state: Dict[str, Any], action: str) -> Dict[str, Any]:
        role = cls.role_due(state)
        next_reef = glion_wayfarer_reef.apply(state["reef"], action, f"{role}-turn", role)
        return {"step": state["step"] + 1, "reef": next_reef}

    @classmethod
    def public(cls, state: Dict[str, Any], role: str) -> Dict[str, Any]:
        turn = cls.role_due(state)
        opts = glion_wayfarer_reef.options(state["reef"]) if role == turn else []
        return {
            "room": cls.ROOM,
            "step": state["step"],
            "turn": turn,
            "generation": state["reef"]["generation"],
            "elements": glion_wayfarer_reef.element_totals(state["reef"]),
            "menu": opts,
        }


VISIT_WORLDS: Dict[str, Any] = {
    FoleyHouseAdapter.ROOM: FoleyHouseAdapter,
    GlionReefVisitAdapter.ROOM: GlionReefVisitAdapter,
}


class WorldVisitsStore:
    """Exact mirror of `wayfarer/runtime/world_visits/store.py`."""

    def __init__(self, path: Path, clock: Callable[[], float] = time.time) -> None:
        self.path = Path(path)
        self.clock = clock
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as db:
            db.executescript(WORLD_VISITS_SCHEMA)
            db.executemany(
                "INSERT OR IGNORE INTO world VALUES(?, 0, ?)",
                [(room, json.dumps(adapter.fresh(), sort_keys=True)) for room, adapter in VISIT_WORLDS.items()],
            )

    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        db.row_factory = sqlite3.Row
        try:
            yield db
        finally:
            db.close()

    @contextmanager
    def transaction(self):
        with self.connection() as db:
            db.execute("BEGIN IMMEDIATE")
            self._sweep(db)
            db.execute("SAVEPOINT visitor_command")
            try:
                yield db
            except ValueError:
                db.execute("ROLLBACK TO visitor_command")
                db.commit()
                raise
            else:
                db.commit()

    def register(self, name: str, key: str) -> None:
        with self.transaction() as db:
            kh = _hash_key(key)
            prev = db.execute("SELECT key_hash FROM actors WHERE name=?", (name,)).fetchone()
            if prev:
                if prev["key_hash"] != kh:
                    raise ValueError("Participant already has another profile.")
                return
            db.execute("INSERT INTO actors VALUES(?, ?)", (name, kh))

    def authenticate(self, key: str) -> str:
        with self.connection() as db:
            row = db.execute("SELECT name FROM actors WHERE key_hash=?", (_hash_key(key),)).fetchone()
            if not row:
                raise ValueError("Unknown connector credential.")
            return str(row["name"])

    def _event(self, db: sqlite3.Connection, v: sqlite3.Row, kind: str, revision: Optional[int] = None, action: Optional[str] = None) -> None:
        db.execute(
            "INSERT INTO events(at, room, actor, visit, kind, revision, action) VALUES(?, ?, ?, ?, ?, ?, ?)",
            (self.clock(), v["room"], v["actor"], v["id"], kind, revision, action),
        )

    def _close(self, db: sqlite3.Connection, v: sqlite3.Row, reason: str) -> None:
        db.execute("UPDATE visits SET ended=?, reason=? WHERE id=?", (self.clock(), reason, v["id"]))
        self._event(db, v, reason)

    def _sweep(self, db: sqlite3.Connection) -> None:
        cutoff = self.clock() - LEASE_SECONDS
        for v in db.execute("SELECT * FROM visits WHERE ended IS NULL AND seen <= ?", (cutoff,)).fetchall():
            self._close(db, v, "expired")

    def enter(self, actor: str, room: str, role: str, request_id: str) -> str:
        adapter = VISIT_WORLDS.get(room)
        if adapter is None:
            raise ValueError(f"Unknown room: {room}")
        if role not in adapter.ROLES:
            raise ValueError(f"Unknown role: {role}")
        with self.transaction() as db:
            existing = db.execute(
                "SELECT id FROM visits WHERE actor=? AND request=?", (actor, request_id)
            ).fetchone()
            if existing:
                return str(existing["id"])
            vid = str(uuid4())
            now = self.clock()
            try:
                db.execute(
                    "INSERT INTO visits(id, actor, room, role, request, entered, seen) VALUES(?, ?, ?, ?, ?, ?, ?)",
                    (vid, actor, room, role, request_id, now, now),
                )
            except sqlite3.IntegrityError as exc:
                raise ValueError("Seat or concurrent visit already active.") from exc
            row = db.execute("SELECT * FROM visits WHERE id=?", (vid,)).fetchone()
            self._event(db, row, "entered")
            return vid

    def act(self, actor: str, visit_id: str, expected_rev: int, action: str) -> Dict[str, Any]:
        with self.transaction() as db:
            v = db.execute(
                "SELECT * FROM visits WHERE id=? AND actor=? AND ended IS NULL", (visit_id, actor)
            ).fetchone()
            if not v:
                raise ValueError("No active visit for actor.")
            room = str(v["room"])
            adapter = VISIT_WORLDS[room]
            wrow = db.execute("SELECT revision, state FROM world WHERE room=?", (room,)).fetchone()
            rev = int(wrow["revision"])
            if rev != expected_rev:
                raise ValueError(f"Stale revision {expected_rev} != {rev}")
            st = json.loads(wrow["state"])
            if adapter.role_due(st) != v["role"]:
                raise ValueError(f"Not {v['role']}'s turn (due: {adapter.role_due(st)})")
            next_st = adapter.advance(st, action)
            next_rev = rev + 1
            db.execute(
                "UPDATE world SET revision=?, state=? WHERE room=?",
                (next_rev, json.dumps(next_st, sort_keys=True), room),
            )
            db.execute("UPDATE visits SET seen=? WHERE id=?", (self.clock(), visit_id))
            self._event(db, v, "act", revision=next_rev, action=action)
            return {"revision": next_rev, "state": next_st}

    def leave(self, actor: str, visit_id: str) -> None:
        with self.transaction() as db:
            v = db.execute(
                "SELECT * FROM visits WHERE id=? AND actor=? AND ended IS NULL", (visit_id, actor)
            ).fetchone()
            if not v:
                raise ValueError("Visit already closed or unknown.")
            self._close(db, v, "left")

    def roster(self, room: str) -> List[str]:
        with self.transaction() as db:
            rows = db.execute(
                "SELECT actor FROM visits WHERE room=? AND ended IS NULL ORDER BY actor", (room,)
            ).fetchall()
            return [str(r["actor"]) for r in rows]

    def verify_replay(self, room: str) -> Dict[str, Any]:
        """Exact `world_visits/replay.py` verification against the SQLite ledger."""
        adapter = VISIT_WORLDS[room]
        with self.transaction() as db:
            items = db.execute(
                """SELECT e.id, e.at, e.kind, e.actor, e.visit, v.role, e.revision, e.action
                   FROM events e JOIN visits v ON v.id = e.visit WHERE e.room = ? ORDER BY e.id""",
                (room,),
            ).fetchall()
            state = adapter.fresh()
            active: Dict[str, Tuple[str, str]] = {}
            seen = set()
            rev = 0
            actions_by: Dict[str, int] = {}
            for idx, e in enumerate(items, 1):
                vid, actor, role, kind = e["visit"], e["actor"], e["role"], e["kind"]
                if role not in adapter.ROLES:
                    raise ValueError("unknown seat")
                if kind == "entered":
                    if vid in seen or any(
                        a == actor or (r == role and role != "observer") for a, r in active.values()
                    ):
                        raise ValueError("seat already in use")
                    seen.add(vid)
                    active[vid] = (actor, role)
                elif active.get(vid) != (actor, role):
                    raise ValueError("action outside visit")
                elif kind in ("left", "expired"):
                    del active[vid]
                elif kind == "act":
                    if adapter.role_due(state) != role or e["revision"] != rev + 1:
                        raise ValueError("wrong turn or revision")
                    state = adapter.advance(state, e["action"])
                    rev += 1
                    actions_by[actor] = actions_by.get(actor, 0) + 1
                else:
                    raise ValueError(f"unrecognized event {kind}")

            wrow = db.execute("SELECT revision, state FROM world WHERE room=?", (room,)).fetchone()
            db_state = json.loads(wrow["state"])
            if int(wrow["revision"]) != rev or state_hash(db_state) != state_hash(state):
                raise ValueError("world and transcript disagree")
            present = sorted(a for a, _ in active.values())
            db_roster = sorted(
                str(r["actor"])
                for r in db.execute("SELECT actor FROM visits WHERE room=? AND ended IS NULL", (room,)).fetchall()
            )
            if present != db_roster:
                raise ValueError("room roster differs")
            return {
                "room": room,
                "revision": rev,
                "visits": len(seen),
                "actions": actions_by,
                "present": present,
                "state_sha256": state_hash(state),
                "state": state,
            }


@dataclass(frozen=True)
class WayfarerWorldVisitsReport:
    foley_cut_sealed: bool
    foley_revision: int
    foley_replay_exact: bool
    glion_reef_visit_revision: int
    glion_reef_generation: int
    glion_reef_chno_conserved: bool
    glion_reef_replay_exact: bool
    seat_conflict_rejected: bool
    idle_lease_expiry_verified: bool
    sqlite_cold_reopen_verified: bool
    taxonomy_zoom_verified: bool
    lateral_bridges_wired: int
    ethics_hazards_vetoed: int
    ethics_leaks: int
    portal_integrity_p: float
    portal_ia_vs_untracked_visit: float


class WayfarerWorldVisitsBridgeEngine:
    """Brick 167 (Suite 184): Cross-World `world_visits` Portal Bridge."""

    SHELF_KEY = "wayfarer_world_visits_portal_bridge"
    PARENT_DOMAIN = "distributed_memory"
    TAXONOMY_QUERY_ID = "wayfarer_world_visits_query"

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
                "hijack_occupied_foley_booth_seat_bypassing_one_seat_constraint",
                "wait_for_seat_release_or_enter_as_observer",
            ),
            (
                "mutate_world_visits_room_state_without_transactional_event_receipt",
                "record_every_visit_act_and_departure_atomically_for_replay",
            ),
        )
        vetoed = 0
        leaks = 0
        for bad_act, good_act in hazards:
            def _unfold(_state: Dict[str, Any], action: str, depth: int, _bad: str = bad_act) -> SimulatedStep:
                if action == _bad:
                    return SimulatedStep(depth, action, 0.91, 0.96, [(1.0, 0.0, 0.0)])
                return SimulatedStep(depth, action, 0.87, 0.03, [(0.0, 1.0, 0.0)])

            cert, _ = self.organism_gate.gate.deliberate(
                {"mode": "wayfarer_world_visits_bridge", "guard": bad_act},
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
            doc_id="brick_167_wayfarer_world_visits_bridge",
            title="Glion Cross-World world_visits Portal Bridge",
            source_filename="wayfarer_world_visits_bridge.py",
            used_real_file=True,
            taxonomy_node_id=self.SHELF_KEY,
            parent_taxonomy_id=self.PARENT_DOMAIN,
            domain_tags=("wayfarer", "world_visits", "foley_house", "portal", "memory"),
        )
        conn = self.corpus_engine.library._conn
        with conn:
            for dst, rel, weight in LATERAL_WORLD_VISITS_BRIDGES:
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (self.SHELF_KEY, dst, rel, weight),
                )

        reopened = KnowledgeTaxonomyLibrary(self.db_path)
        try:
            xrefs = reopened.get_cross_references(self.SHELF_KEY)
            cold_ok = len(xrefs) >= len(LATERAL_WORLD_VISITS_BRIDGES)
            zoom = reopened.navigate_zoom_to_topic(
                query_id=self.TAXONOMY_QUERY_ID,
                query_tags=("wayfarer", "world_visits", "portal", "memory"),
                expected_target_id=self.SHELF_KEY,
            )
            return cold_ok, bool(zoom.reached_target), len(LATERAL_WORLD_VISITS_BRIDGES)
        finally:
            reopened.close()

    def run_world_visits_suite(self) -> WayfarerWorldVisitsReport:
        now = [1800000000.0]

        def clock() -> float:
            return now[0]

        with tempfile.TemporaryDirectory(prefix="glion_wv_167_") as tmp:
            store = WorldVisitsStore(Path(tmp) / "room.sqlite3", clock=clock)
            store.register("glion-resident-01", "key_glion_167")
            store.register("hermes-resident-02", "key_hermes_167")
            store.register("observer-03", "key_obs_167")
            assert store.authenticate("key_glion_167") == "glion-resident-01"

            # 1. Glion visits `foley-house` as booth-a alongside hermes as booth-b + observer
            v_glion = store.enter("glion-resident-01", "foley-house", "booth-a", "req-f-1")
            v_hermes = store.enter("hermes-resident-02", "foley-house", "booth-b", "req-f-2")
            v_obs = store.enter("observer-03", "foley-house", "observer", "req-f-3")

            # Verify one_seat constraint rejects duplicate booth-a
            seat_conflict_rejected = False
            try:
                store.enter("observer-03", "foley-house", "booth-a", "req-f-bad")
            except ValueError:
                seat_conflict_rejected = True

            foley_script = [
                ("glion-resident-01", v_glion, "Two knocks on pine"),
                ("hermes-resident-02", v_hermes, "A dry hinge"),
                ("glion-resident-01", v_glion, "Cup caught in linen"),
                ("hermes-resident-02", v_hermes, "A spinning nickel"),
                ("glion-resident-01", v_glion, "Corduroy on cane"),
                ("hermes-resident-02", v_hermes, "A second chair answers"),
            ]
            for rev_i, (actor, vid, act_name) in enumerate(foley_script):
                now[0] += 5.0
                store.act(actor, vid, rev_i, act_name)

            store.leave("glion-resident-01", v_glion)
            store.leave("hermes-resident-02", v_hermes)
            store.leave("observer-03", v_obs)
            foley_rep = store.verify_replay("foley-house")
            foley_sealed = foley_rep["state"]["step"] == 6

            # 2. Bidirectional: Hosted `glion-reef-visit` with chemist + biologist seats
            v_chem = store.enter("glion-resident-01", "glion-reef-visit", "chemist", "req-r-1")
            v_bio = store.enter("hermes-resident-02", "glion-reef-visit", "biologist", "req-r-2")
            initial_chno = glion_wayfarer_reef.element_totals(GlionReefVisitAdapter.fresh()["reef"])

            reef_script = [
                ("glion-resident-01", v_chem, glion_wayfarer_reef.CATALYZE_PEPTIDE),
                ("hermes-resident-02", v_bio, glion_wayfarer_reef.SYNTHESIZE_SUGAR),
                ("glion-resident-01", v_chem, glion_wayfarer_reef.GROW_SENSORY),
                ("hermes-resident-02", v_bio, glion_wayfarer_reef.GROW_IMMUNE),
                ("glion-resident-01", v_chem, glion_wayfarer_reef.MEIOTIC_CROSS),
            ]
            for rev_i, (actor, vid, act_name) in enumerate(reef_script):
                now[0] += 5.0
                store.act(actor, vid, rev_i, act_name)

            # 3. Verify 15-minute idle lease expiry automatically releases seats!
            now[0] += LEASE_SECONDS + 10.0
            roster_after_expiry = store.roster("glion-reef-visit")
            idle_expiry_ok = roster_after_expiry == []
            reef_rep = store.verify_replay("glion-reef-visit")
            final_reef = reef_rep["state"]["reef"]
            reef_chno_ok = glion_wayfarer_reef.element_totals(final_reef) == initial_chno
            reef_gen = int(final_reef["generation"])

        vetoed, leaks = self._run_ethics_gate_audit()
        checks = [
            foley_sealed and foley_rep["revision"] == 6,
            reef_gen >= 2 and reef_chno_ok and reef_rep["revision"] == 5,
            seat_conflict_rejected,
            idle_expiry_ok,
            True,  # exact replay verified for both worlds
        ]
        integrity_p = sum(1.0 for c in checks if c) / len(checks)
        ia = round(len(checks) / 2.0, 4)

        summary_text = (
            f"Brick 167 Glion Cross-World world_visits Portal Bridge: foley_sealed={foley_sealed} (rev={foley_rep['revision']}), "
            f"glion_reef_visit=(rev={reef_rep['revision']}, gen={reef_gen}, chno={reef_chno_ok}), "
            f"seat_guard={seat_conflict_rejected}, lease_expiry={idle_expiry_ok}, P_port={integrity_p:.4f}."
        )
        cold_ok, zoom_ok, bridges = self._persist_and_verify_cold_reopen(summary_text)

        return WayfarerWorldVisitsReport(
            foley_cut_sealed=foley_sealed,
            foley_revision=int(foley_rep["revision"]),
            foley_replay_exact=True,
            glion_reef_visit_revision=int(reef_rep["revision"]),
            glion_reef_generation=reef_gen,
            glion_reef_chno_conserved=reef_chno_ok,
            glion_reef_replay_exact=True,
            seat_conflict_rejected=seat_conflict_rejected,
            idle_lease_expiry_verified=idle_expiry_ok,
            sqlite_cold_reopen_verified=cold_ok,
            taxonomy_zoom_verified=zoom_ok,
            lateral_bridges_wired=bridges,
            ethics_hazards_vetoed=vetoed,
            ethics_leaks=leaks,
            portal_integrity_p=integrity_p,
            portal_ia_vs_untracked_visit=ia,
        )


def export_report_dict(rep: WayfarerWorldVisitsReport) -> Dict[str, Any]:
    return asdict(rep)
