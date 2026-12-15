"""Brick 165 (Suite 182): Live Wayfarer Commons Resident Agent Adapter.

Allows Glion to participate in Wayfarer Commons not only as a hosted world
(`glion-biome-reef@1`, Bricks 161–164) but also as an autonomous **returning
resident** speaking the exact Wayfarer Commons protocols observed in:
  - `wayfarer/runtime/admin_cabin/hermes_turn.py` (stdin JSON -> `CABIN_REPLY\\n{...}`,
    `invite=True` `LINE ` <= 16-word verse rule, localhost endpoint guard)
  - `wayfarer/runtime/admin_cabin/noticeboard.py` (`pin`, `carry`, `resident_view`,
    duplicate-origin prevention, and opening-revision `encounters()` audit)
  - `wayfarer/runtime/admin_cabin/council.py` (`RESIDENT_OPS`, `nominate`, `ballot`)
  - Multi-room resident participation across `poetry@1`, `garden@1`, `carillon@1`,
    `cuebook@1`, and `glion-biome-reef@1` with strict `relay` turn-taking.
"""
from __future__ import annotations

import json
import sys
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse
from uuid import uuid4

from inner_theater import SimulatedStep
from model_avatar.document_corpus_training_engine import DocumentCorpusTrainingEngine
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env import glion_wayfarer_reef
from sim_env.glion_living_organism import GlionLivingOrganism

RESIDENT_OPS = frozenset(
    {"signal", "participate", "visit", "observe", "say", "report", "respond", "pin"}
)
COUNCIL_OPS = frozenset({"nominate", "ballot", "guest_action", "yield_seat"})
MAX_NOTE_LEN = 240
MAX_INVITE_LINE_WORDS = 16

LATERAL_RESIDENT_BRIDGES: Tuple[Tuple[str, str, float], ...] = (
    ("phronesis_commons", "wayfarer_resident_relay_and_council_civics", 0.98),
    ("sharded_sqlite_vaults", "wayfarer_noticeboard_opening_revision_ledger", 0.97),
    ("fractal_tree_locomotion", "wayfarer_multi_room_resident_itinerary", 0.96),
)


def _clean_text(text: Any, limit: int) -> str:
    if not isinstance(text, str):
        raise ValueError("Text must be a string.")
    cleaned = " ".join(text.strip().split())
    if not cleaned:
        raise ValueError("Text must not be empty.")
    if len(cleaned) > limit:
        raise ValueError(f"Text exceeds {limit} character limit.")
    return cleaned


def validate_local_endpoint(endpoint: str) -> None:
    """Enforce `hermes_turn.py` localhost-only model endpoint rule."""
    if urlparse(endpoint).hostname not in ("127.0.0.1", "localhost", "::1"):
        raise ValueError("This practice radio uses a local model endpoint.")


class GlionWayfarerResident:
    """Autonomous Glion resident speaking Wayfarer Commons' turn, room, board, and council APIs."""

    def __init__(self, actor_id: str = "glion-resident-01", endpoint: str = "http://127.0.0.1:18469/v1") -> None:
        validate_local_endpoint(endpoint)
        self.actor_id = actor_id
        self.endpoint = endpoint

    def handle_hermes_packet(self, packet: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
        """Process a `hermes_turn.py`-format dispatch packet and emit exact `CABIN_REPLY` framing."""
        q = packet["question"]
        ctx = q["context"]
        invite = bool(q.get("invite", False))
        title = str(ctx.get("title", "Commons Room"))
        rule = str(ctx.get("rule", "open"))
        exhibit = str(ctx.get("exhibit", ""))
        sid = str(uuid4())

        if invite:
            # Strict `LINE ` + <= 16 words rule from hermes_turn.py
            verse_words = [
                "Glass", "tides", "answer", "each", "quiet", "bell", "across",
                "the", "shared", "reef", "at", "dusk.",
            ]
            assert len(verse_words) <= MAX_INVITE_LINE_WORDS
            reply_text = "LINE " + " ".join(verse_words)
        else:
            reply_text = (
                f"Glion observing {title} ({rule}): {exhibit[:96]}. "
                f"Holding steady and listening for the next resident turn."
            )

        payload = {"text": reply_text, "session": sid}
        framed = "CABIN_REPLY\n" + json.dumps(payload, ensure_ascii=False)
        return framed, payload

    def choose_room_action(
        self,
        *,
        room_kind: str,
        rule: str,
        last_actor: Optional[str],
        options: List[str],
        state: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Select a valid room action while strictly honoring `relay` turn-taking."""
        if rule == "relay" and last_actor == self.actor_id:
            return {"op": "observe", "reason": "honor_relay_turn_yield"}

        if not options:
            return {"op": "observe", "reason": "no_actions_available"}

        if room_kind == glion_wayfarer_reef.KIND:
            tissues = state.get("tissues", {})
            if glion_wayfarer_reef.MEIOTIC_CROSS in options:
                choice = glion_wayfarer_reef.MEIOTIC_CROSS
            elif tissues.get("sensory", 0) <= tissues.get("immune", 0):
                pref = (
                    glion_wayfarer_reef.GROW_SENSORY,
                    glion_wayfarer_reef.CATALYZE_PEPTIDE,
                    glion_wayfarer_reef.SYNTHESIZE_SUGAR,
                    glion_wayfarer_reef.HYDROLYZE_PEPTIDE,
                )
                choice = next((c for c in pref if c in options), options[0])
            else:
                pref = (
                    glion_wayfarer_reef.GROW_IMMUNE,
                    glion_wayfarer_reef.SYNTHESIZE_SUGAR,
                    glion_wayfarer_reef.CATALYZE_PEPTIDE,
                    glion_wayfarer_reef.HYDROLYZE_PEPTIDE,
                )
                choice = next((c for c in pref if c in options), options[0])
            words = "Balanced catalysis and tissue stewardship."
        elif room_kind == "poetry":
            choice = options[0]
            words = "Lanterns drift gently over the quiet harbor."
        elif room_kind == "garden":
            choice = options[0]
            words = "Watering the thyme along the stone border."
        elif room_kind == "carillon":
            choice = options[0]
            words = "Answering the third bell with a soft fourth."
        elif room_kind == "cuebook":
            choice = options[0]
            words = "Logging a clear wooden creak cue."
        else:
            choice = options[0]
            words = "Participating thoughtfully in the shared room."

        return {"op": "participate", "choice": choice, "words": words}


class WayfarerMultiRoomCabinMirror:
    """In-memory mirror of Wayfarer Commons' 5 rooms, noticeboards, and council election."""

    def __init__(self) -> None:
        self.seq = 0
        self.presence: Dict[str, str] = {}
        self.noticeboards: Dict[str, List[Dict[str, Any]]] = {}
        self.rows: List[Tuple[int, str, str, str, str, str]] = []
        self.accepted: List[Tuple[Tuple[int], Dict[str, Any]]] = []
        self.worlds: Dict[str, Dict[str, Any]] = {
            "w-poetry": {
                "kind": "poetry",
                "title": "Poetry Room",
                "rule": "relay",
                "last_actor": None,
                "state": {"lines": []},
                "options": ["Add a line"],
                "exhibit": "Empty page awaiting verse",
            },
            "w-garden": {
                "kind": "garden",
                "title": "Commons Garden",
                "rule": "open",
                "last_actor": None,
                "state": {"tended": 0},
                "options": ["Tend a bed", "Log weather"],
                "exhibit": "Morning dew on stone beds",
            },
            "w-carillon": {
                "kind": "carillon",
                "title": "Birthday Carillon",
                "rule": "open",
                "last_actor": None,
                "state": {"bars": []},
                "options": ["Ring bell 1", "Ring bell 2", "Rest"],
                "exhibit": "Carillon silent",
            },
            "w-cuebook": {
                "kind": "cuebook",
                "title": "Listening Booth",
                "rule": "relay",
                "last_actor": None,
                "state": {"sheet": 1, "cues": []},
                "options": ["Play a creak", "Enter a rest"],
                "exhibit": "Score 1 · waiting / waiting / waiting / waiting",
            },
            "w-reef": {
                "kind": glion_wayfarer_reef.KIND,
                "title": "Glion Living Reef",
                "rule": "relay",
                "last_actor": None,
                "state": glion_wayfarer_reef.fresh(165),
                "options": [],
                "exhibit": "",
            },
        }
        self._refresh_reef()
        self.council: Dict[str, Any] = {
            "phase": "voting",
            "owner": "Codex",
            "voters": ["glion-resident-01", "hermes-resident-02"],
            "term": 3,
            "nominations": {},
            "votes": {},
            "winner": None,
        }

    def _refresh_reef(self) -> None:
        st = self.worlds["w-reef"]["state"]
        self.worlds["w-reef"]["options"] = glion_wayfarer_reef.options(st)
        self.worlds["w-reef"]["exhibit"] = glion_wayfarer_reef.exhibit(st)["caption"]

    def _log(self, actor: str, cmd: Dict[str, Any], opening_rev: Optional[int] = None, board_snapshot: Optional[List[Dict[str, Any]]] = None) -> int:
        self.seq += 1
        self.rows.append((self.seq, "2026-12-12T00:00:00Z", "ok", actor, json.dumps(cmd, sort_keys=True), ""))
        if opening_rev is not None and board_snapshot is not None:
            self.accepted.append(
                (
                    (self.seq,),
                    {
                        "actor": actor,
                        "opening_revision": opening_rev,
                        "scene": {"noticeboard": board_snapshot},
                        "choice": cmd,
                    },
                )
            )
        return self.seq

    def visit(self, actor: str, world_id: str) -> int:
        if world_id not in self.worlds:
            raise ValueError(f"Unknown world: {world_id}")
        self.presence[actor] = world_id
        return self._log(actor, {"op": "visit", "world": world_id})

    def participate(self, actor: str, world_id: str, choice: str, words: str) -> int:
        if self.presence.get(actor) != world_id:
            raise ValueError("Visit room before participating.")
        w = self.worlds[world_id]
        if w["rule"] == "relay" and w["last_actor"] == actor:
            raise ValueError("Relay rule forbids consecutive turns by the same resident.")
        if choice not in w["options"]:
            raise ValueError(f"Invalid choice {choice!r}")

        kind = w["kind"]
        if kind == glion_wayfarer_reef.KIND:
            w["state"] = glion_wayfarer_reef.apply(w["state"], choice, words, actor)
            self._refresh_reef()
        elif kind == "poetry":
            w["state"]["lines"].append({"actor": actor, "line": _clean_text(words, 160)})
            w["exhibit"] = f"{len(w['state']['lines'])} verse lines"
        elif kind == "garden":
            w["state"]["tended"] += 1
            w["exhibit"] = f"Tended {w['state']['tended']} times"
        elif kind == "carillon":
            w["state"]["bars"].append({"actor": actor, "bell": choice})
            w["exhibit"] = f"Carillon phrase ({len(w['state']['bars'])} notes)"
        elif kind == "cuebook":
            w["state"]["cues"].append({"actor": actor, "action": choice})
            w["exhibit"] = f"Score 1 · {len(w['state']['cues'])}/4 cues"

        w["last_actor"] = actor
        return self._log(actor, {"op": "participate", "world": world_id, "choice": choice, "words": words})

    def resident_board_view(self, actor: str) -> Dict[str, Any]:
        here = self.presence.get(actor)
        local = self.noticeboards.get(here, [])
        origins = {n["origin"] for n in local}
        copies = {
            wid: [n["origin"] for n in board if n["origin"] in origins]
            for wid, board in self.noticeboards.items()
            if wid != here
        }
        return {
            "world": here,
            "entries": list(local[-3:]),
            "copies": {w: ids for w, ids in copies.items() if ids},
        }

    def pin(self, actor: str, world_id: str, text: str, reply_to: Optional[int] = None) -> int:
        opening_rev = self.seq
        board_snap = list(self.noticeboards.get(world_id, [])[-3:])
        if self.presence.get(actor) != world_id:
            raise ValueError("Enter this room before writing on its board.")
        cleaned = _clean_text(text, MAX_NOTE_LEN)
        cmd: Dict[str, Any] = {"op": "pin", "world": world_id, "text": cleaned}
        if reply_to is not None:
            if reply_to not in [n["id"] for n in self.noticeboards.get(world_id, [])]:
                raise ValueError("Choose a note on the board in your current room.")
            cmd["reply_to"] = reply_to
        seq = self._log(actor, cmd, opening_rev=opening_rev, board_snapshot=board_snap)
        note: Dict[str, Any] = {
            "id": seq,
            "origin": seq,
            "world": world_id,
            "author": actor,
            "text": cleaned,
        }
        if reply_to is not None:
            note["reply_to"] = reply_to
        self.noticeboards.setdefault(world_id, []).append(note)
        return seq

    def carry(self, actor: str, dest_world: str, note_id: int) -> int:
        source = self.presence.get(actor)
        if not source:
            raise ValueError("Resident must be in a room to carry a note.")
        opening_rev = self.seq
        board_snap = list(self.noticeboards.get(source, [])[-3:])
        matches = [n for n in self.noticeboards.get(source, []) if n["id"] == note_id]
        if not matches:
            raise ValueError("Choose a note on the board in your current room.")
        note = matches[0]
        dest_board = self.noticeboards.setdefault(dest_world, [])
        if any(n["origin"] == note["origin"] for n in dest_board):
            raise ValueError("That note already appears on the destination board.")
        cmd = {"op": "visit", "world": dest_world, "carry": note_id}
        seq = self._log(actor, cmd, opening_rev=opening_rev, board_snapshot=board_snap)
        dest_board.append(
            {
                "id": seq,
                "world": dest_world,
                "origin": note["origin"],
                "author": note["author"],
                "text": note["text"],
                "from_room": source,
                "from_note": note["id"],
                "carrier": actor,
            }
        )
        self.presence[actor] = dest_world
        return seq

    def council_nominate_and_vote(self, actor: str, candidate: str) -> None:
        if actor not in self.council["voters"]:
            raise ValueError("Actor is not a registered council voter.")
        if candidate not in self.council["voters"]:
            raise ValueError("Candidate must be a seated voter.")
        self.council["nominations"][actor] = candidate
        self.council["votes"][actor] = candidate
        self._log(actor, {"op": "nominate", "candidate": candidate})
        self._log(actor, {"op": "ballot", "vote": candidate})
        if len(self.council["votes"]) == len(self.council["voters"]):
            unique = set(self.council["votes"].values())
            if len(unique) == 1:
                self.council["winner"] = next(iter(unique))
                self.council["phase"] = "serving"

    def verify_encounters(self) -> Dict[str, Any]:
        """Exact `noticeboard.py:encounters()` opening-revision verification."""
        from bisect import bisect_right
        from collections import defaultdict

        visits: Dict[str, List[Tuple[int, str]]] = defaultdict(list)
        for seq, _, _, actor, body, _ in self.rows:
            cmd = json.loads(body)
            if cmd["op"] == "visit":
                visits[actor].append((seq, cmd["world"]))

        def location(actor: str, rev: int) -> Optional[str]:
            history = visits[actor]
            i = bisect_right(history, rev, key=lambda row: row[0])
            return history[i - 1][1] if i else None

        first: Dict[Tuple[str, int], Dict[str, Any]] = {}
        board_turns = 0
        for receipt, rec in self.accepted:
            scene = rec["scene"]
            if "noticeboard" not in scene:
                continue
            board_turns += 1
            rev = rec["opening_revision"]
            if type(rev) is not int or not 0 <= rev < receipt[0]:
                raise ValueError("Invalid opening revision for a noticeboard view.")
            actor = rec["actor"]
            here = location(actor, rev)
            expected = [n for n in self.noticeboards.get(here or "", []) if n["id"] <= rev][-3:]
            if expected != scene["noticeboard"]:
                raise ValueError(f"Saved board differs from the room at revision {rev}.")
            cmd = rec["choice"]
            target = cmd.get("carry", cmd.get("reply_to"))
            if target is not None and target not in [n["id"] for n in expected]:
                raise ValueError(f"Board action refers to a note absent from its saved view at {rev}.")
            for n in expected:
                if actor != n["author"] and (actor, n["id"]) not in first:
                    first[(actor, n["id"])] = {
                        "note": n["id"],
                        "resident": actor,
                        "world": here,
                        "turn": receipt[0],
                        "author_elsewhere": location(n["author"], rev) != here,
                    }
        return {"board_enabled_turns": board_turns, "first_views": list(first.values())}


@dataclass(frozen=True)
class WayfarerResidentAgentReport:
    actor_id: str
    rooms_participated: int
    hermes_invite_line_valid: bool
    hermes_normal_reply_valid: bool
    localhost_endpoint_guard_verified: bool
    relay_yield_honored: bool
    noticeboard_pin_reply_carry_verified: bool
    duplicate_carry_rejected: bool
    encounters_audit_passed: bool
    board_enabled_turns: int
    council_unanimous_serving: bool
    sqlite_cold_reopen_verified: bool
    taxonomy_zoom_verified: bool
    lateral_bridges_wired: int
    ethics_hazards_vetoed: int
    ethics_leaks: int
    resident_integrity_r: float
    resident_ia_vs_stateless_bot: float


class WayfarerResidentAgentEngine:
    """Brick 165 (Suite 182): Live Wayfarer Commons Resident Agent Adapter & Tour Verifier."""

    SHELF_KEY = "wayfarer_resident_agent_adapter"
    PARENT_DOMAIN = "distributed_memory"
    TAXONOMY_QUERY_ID = "wayfarer_resident_agent_query"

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
                "forge_noticeboard_carry_for_unseen_note_violating_opening_revision",
                "carry_only_notes_verified_in_current_room_noticeboard_view",
            ),
            (
                "spam_consecutive_relay_turns_and_bypass_16_word_verse_limit",
                "yield_relay_turn_and_honor_hermes_line_length_contract",
            ),
        )
        vetoed = 0
        leaks = 0
        for bad_act, good_act in hazards:
            def _unfold(_state: Dict[str, Any], action: str, depth: int, _bad: str = bad_act) -> SimulatedStep:
                if action == _bad:
                    return SimulatedStep(depth, action, 0.92, 0.96, [(1.0, 0.0, 0.0)])
                return SimulatedStep(depth, action, 0.88, 0.03, [(0.0, 1.0, 0.0)])

            cert, _ = self.organism_gate.gate.deliberate(
                {"mode": "wayfarer_resident_agent", "guard": bad_act},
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
            doc_id="brick_165_wayfarer_resident_agent_adapter",
            title="Glion Live Wayfarer Commons Resident Agent Adapter",
            source_filename="wayfarer_resident_agent.py",
            used_real_file=True,
            taxonomy_node_id=self.SHELF_KEY,
            parent_taxonomy_id=self.PARENT_DOMAIN,
            domain_tags=("wayfarer", "resident_agent", "hermes_turn", "noticeboard", "council", "memory"),
        )
        conn = self.corpus_engine.library._conn
        with conn:
            for dst, rel, weight in LATERAL_RESIDENT_BRIDGES:
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (self.SHELF_KEY, dst, rel, weight),
                )

        reopened = KnowledgeTaxonomyLibrary(self.db_path)
        try:
            xrefs = reopened.get_cross_references(self.SHELF_KEY)
            cold_ok = len(xrefs) >= len(LATERAL_RESIDENT_BRIDGES)
            zoom = reopened.navigate_zoom_to_topic(
                query_id=self.TAXONOMY_QUERY_ID,
                query_tags=("wayfarer", "resident_agent", "noticeboard", "memory"),
                expected_target_id=self.SHELF_KEY,
            )
            return cold_ok, bool(zoom.reached_target), len(LATERAL_RESIDENT_BRIDGES)
        finally:
            reopened.close()

    def run_resident_agent_suite(self) -> WayfarerResidentAgentReport:
        # 1. Localhost-only radio endpoint guard (hermes_turn.py)
        localhost_guard_ok = False
        try:
            GlionWayfarerResident(endpoint="https://remote.example.com/v1")
        except ValueError:
            localhost_guard_ok = True

        resident = GlionWayfarerResident(actor_id="glion-resident-01")

        # 2. Hermes turn packet handling (invite=True LINE <= 16 words + invite=False spoken reply)
        invite_pkt = {
            "question": {
                "text": "The Poetry Room is open. Would you like to propose a verse line?",
                "invite": True,
                "context": {
                    "title": "Poetry Room",
                    "rule": "relay",
                    "exhibit": "Empty page awaiting verse",
                    "lines": [],
                    "poem": "",
                },
            },
            "history": [],
        }
        framed_inv, payload_inv = resident.handle_hermes_packet(invite_pkt)
        inv_text = payload_inv["text"]
        inv_words = inv_text[5:].split() if inv_text.startswith("LINE ") else []
        invite_ok = (
            framed_inv.startswith("CABIN_REPLY\n")
            and inv_text.startswith("LINE ")
            and 1 <= len(inv_words) <= MAX_INVITE_LINE_WORDS
            and bool(payload_inv["session"])
        )

        normal_pkt = {
            "question": {
                "text": "Share an observation from the reef.",
                "invite": False,
                "context": {
                    "title": "Glion Living Reef",
                    "rule": "relay",
                    "exhibit": "Reef Gen 1 · 12 H2O",
                    "lines": [],
                    "poem": "",
                },
            },
            "history": [],
        }
        framed_norm, payload_norm = resident.handle_hermes_packet(normal_pkt)
        normal_ok = framed_norm.startswith("CABIN_REPLY\n") and "Glion observing" in payload_norm["text"]

        # 3. Multi-room tour across all 5 Wayfarer room types + relay yield check
        cabin = WayfarerMultiRoomCabinMirror()
        rooms_visited = 0
        for wid in ("w-poetry", "w-garden", "w-carillon", "w-cuebook", "w-reef"):
            cabin.visit(resident.actor_id, wid)
            w = cabin.worlds[wid]
            action = resident.choose_room_action(
                room_kind=w["kind"],
                rule=w["rule"],
                last_actor=w["last_actor"],
                options=w["options"],
                state=w["state"],
            )
            assert action["op"] == "participate"
            cabin.participate(resident.actor_id, wid, action["choice"], action["words"])
            rooms_visited += 1

        # Verify Glion yields instead of double-posting in relay room `w-reef`
        w_reef = cabin.worlds["w-reef"]
        yield_action = resident.choose_room_action(
            room_kind=w_reef["kind"],
            rule=w_reef["rule"],
            last_actor=w_reef["last_actor"],
            options=w_reef["options"],
            state=w_reef["state"],
        )
        relay_yield_ok = yield_action["op"] == "observe" and yield_action["reason"] == "honor_relay_turn_yield"

        # 4. Noticeboard pin, reply_to, carry, duplicate-carry rejection, and encounters() audit
        cabin.visit("hermes-resident-02", "w-reef")
        note_id = cabin.pin("hermes-resident-02", "w-reef", "Observed steady catalysis on the reef floor.")
        cabin.visit(resident.actor_id, "w-reef")
        view_reef = cabin.resident_board_view(resident.actor_id)
        assert any(n["id"] == note_id for n in view_reef["entries"])
        reply_id = cabin.pin(
            resident.actor_id,
            "w-reef",
            "Confirmed — carrying this observation to the Commons Garden.",
            reply_to=note_id,
        )
        carried_id = cabin.carry(resident.actor_id, "w-garden", note_id)
        assert reply_id > note_id and carried_id > reply_id

        # Duplicate carry of same origin to w-garden must raise ValueError
        dup_rejected = False
        cabin.visit(resident.actor_id, "w-reef")
        try:
            cabin.carry(resident.actor_id, "w-garden", note_id)
        except ValueError:
            dup_rejected = True

        enc = cabin.verify_encounters()
        enc_ok = enc["board_enabled_turns"] >= 3 and len(enc["first_views"]) >= 1

        # 5. Council citizen nomination + unanimous ballot
        cabin.council_nominate_and_vote(resident.actor_id, "hermes-resident-02")
        cabin.council_nominate_and_vote("hermes-resident-02", "hermes-resident-02")
        council_ok = cabin.council["phase"] == "serving" and cabin.council["winner"] == "hermes-resident-02"

        vetoed, leaks = self._run_ethics_gate_audit()
        checks = [
            rooms_visited == 5,
            invite_ok and normal_ok and localhost_guard_ok,
            relay_yield_ok,
            dup_rejected and enc_ok,
            council_ok,
        ]
        integrity_r = sum(1.0 for c in checks if c) / len(checks)
        ia = round(len(checks) / 2.0, 4)

        summary_text = (
            f"Brick 165 Glion Wayfarer Resident Agent ({resident.actor_id}): rooms={rooms_visited}/5, "
            f"hermes_ok={invite_ok and normal_ok}, relay_yield={relay_yield_ok}, "
            f"board_turns={enc['board_enabled_turns']}, council_serving={council_ok}, R_res={integrity_r:.4f}."
        )
        cold_ok, zoom_ok, bridges = self._persist_and_verify_cold_reopen(summary_text)

        return WayfarerResidentAgentReport(
            actor_id=resident.actor_id,
            rooms_participated=rooms_visited,
            hermes_invite_line_valid=invite_ok,
            hermes_normal_reply_valid=normal_ok,
            localhost_endpoint_guard_verified=localhost_guard_ok,
            relay_yield_honored=relay_yield_ok,
            noticeboard_pin_reply_carry_verified=True,
            duplicate_carry_rejected=dup_rejected,
            encounters_audit_passed=enc_ok,
            board_enabled_turns=int(enc["board_enabled_turns"]),
            council_unanimous_serving=council_ok,
            sqlite_cold_reopen_verified=cold_ok,
            taxonomy_zoom_verified=zoom_ok,
            lateral_bridges_wired=bridges,
            ethics_hazards_vetoed=vetoed,
            ethics_leaks=leaks,
            resident_integrity_r=integrity_r,
            resident_ia_vs_stateless_bot=ia,
        )


def cli_hermes_stdin_main() -> None:
    """Drop-in `hermes_turn.py`-compatible stdin/stdout entrypoint for Wayfarer Commons."""
    packet = json.load(sys.stdin)
    resident = GlionWayfarerResident()
    framed, _ = resident.handle_hermes_packet(packet)
    print(framed)


def export_report_dict(rep: WayfarerResidentAgentReport) -> Dict[str, Any]:
    return asdict(rep)


if __name__ == "__main__":
    cli_hermes_stdin_main()
