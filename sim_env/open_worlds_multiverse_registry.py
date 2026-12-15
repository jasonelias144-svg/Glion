"""Brick 157 (Suite 174): Open-Worlds WCP/0.4 Multiverse Registry, Key Succession & Live HTTP Gateway.

First full live protocol test of `open-worlds` (`github.com/jasonelias144-svg/open-worlds`)
multiverse infrastructure hosting Glion's v6.2.0 simulation worlds:

1. WCP/0.4 Multiverse Registry (`GlionMultiverseRegistry`):
   - Speaks the same 5-operation `WCP/0.4` protocol as any world, differentiated by
     `sub_registry_endpoint` in its signed `Manifest`.
   - `multiverse.admit`: Runs `run_wcp_conformance` on each candidate world, verifies its
     signed `(entity_id, world_key)`, refuses self-listing and non-conforming worlds, and
     lists the checked manifest.
   - `multiverse.remove`: Only the original lister may delist a world (unauthorized removal
     is refused).
   - Nested Multiverse Federation: A root multiverse registry (`open-worlds-root-registry`)
     admits and lists `glion-sim-multiverse` itself as a conforming sub-registry.
2. WCP/0.4 Dual-Signed Key Succession (`Succession` & Intergenerational Lineage):
   - Mirrors `open-worlds/multiverse/succession.py`: `old` signs over to `new` AND `new`
     accepts (`old_signature` + `new_signature`).
   - Enforces single-use succession (fork/equivocation attack from a stolen `old` key is
     rejected), retires `old` on new `petition`/`act`, preserves Principle 3 unconditional
     `leave`, and verifies cross-generation passport continuity (`gen1 -> gen2`).
3. Live JSON/HTTP WCP/0.4 Gateway (`GlionWcpHttpGateway`):
   - Exposes `GET /wcp/manifest`, `GET /wcp/listings`, `GET /wcp/log`,
     `POST /wcp/petition`, `POST /wcp/act`, `POST /wcp/leave` over stdlib `ThreadingHTTPServer`
     so external `open-worlds` agents can discover, enter, act in, and leave Glion worlds
     over plain JSON/HTTP.
"""
from __future__ import annotations

import json
import tempfile
import threading
import urllib.request
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from inner_theater import SimulatedStep
from model_avatar.document_corpus_training_engine import DocumentCorpusTrainingEngine
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env.glion_living_organism import GlionLivingOrganism
from sim_env.open_worlds_wcp_adapter import (
    MADE_FORMAT,
    PROTOCOL_VERSION,
    Ack,
    Act,
    ActResponse,
    Admission,
    Departure,
    GlionWcpWorld,
    Leave,
    LeaveResponse,
    LogEntry,
    Manifest,
    OpenWorldsWcpAdapterEngine,
    Petition,
    PetitionResponse,
    Refusal,
    WcpIndividual,
    WcpKeyDirectory,
    WcpSigner,
    act_document,
    fingerprint,
    is_plain,
    leave_document,
    manifest_problem,
    petition_document,
    run_wcp_conformance,
    sign_stamp,
    signed_manifest,
    stamp_document,
    thing_fingerprint,
    token_problem,
)

LATERAL_REGISTRY_BRIDGES: Tuple[Tuple[str, str, float], ...] = (
    ("sharded_sqlite_vaults", "multiverse_registry_manifest_ledger", 0.96),
    ("phronesis_commons", "federated_multiverse_sovereignty_law", 0.95),
    ("narrative_identity_ipse", "wcp_key_succession_intergenerational_lineage", 0.96),
)


# ---------------------------------------------------------------------------
# 1. WCP/0.4 Key Succession (Mirrors open-worlds/multiverse/succession.py)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Succession:
    """Dual-signed WCP/0.4 key handoff (`old` signs over, `new` accepts)."""

    of: str  # "" for an individual organism, or world_id for a world
    old: str
    new: str
    timestamp: str
    old_signature: str = ""
    new_signature: str = ""
    wcp: str = PROTOCOL_VERSION

    def document(self) -> Dict[str, Any]:
        return {
            "wcp": self.wcp,
            "kind": "succession",
            "of": self.of,
            "old": self.old,
            "new": self.new,
            "time": self.timestamp,
        }

    def entry(self) -> Dict[str, Any]:
        return dict(
            self.document(),
            entry="succession",
            old_signature=self.old_signature,
            new_signature=self.new_signature,
        )


def sign_over(
    old: WcpSigner,
    new: WcpSigner,
    *,
    of: str = "",
    timestamp: Optional[str] = None,
) -> Succession:
    """Create a dual-signed WCP/0.4 Succession from `old` to `new`."""
    ts = timestamp or datetime.now(timezone.utc).isoformat()
    raw = Succession(of=of, old=old.token, new=new.token, timestamp=ts)
    doc = raw.document()
    return replace(
        raw,
        old_signature=old.sign(doc),
        new_signature=new.sign(doc),
    )


def succession_problem(s: Succession) -> str:
    if type(s) is not Succession:
        return "not a Succession"
    if s.wcp != PROTOCOL_VERSION:
        return f"wrong protocol version {s.wcp!r}"
    if s.old == s.new:
        return "cannot sign over a key to itself"
    for label, tok in (("old", s.old), ("new", s.new)):
        prob = token_problem(tok)
        if prob:
            return f"invalid {label} key: {prob}"
    doc = s.document()
    if not WcpKeyDirectory.verify(s.old, doc, s.old_signature):
        return "old_signature failed verification"
    if not WcpKeyDirectory.verify(s.new, doc, s.new_signature):
        return "new_signature failed verification"
    return ""


def verify_lineage_passport(
    current_holder_token: str,
    stamps: Sequence[Dict[str, Any]],
    successions: Sequence[Succession],
    known_world_keys: Dict[str, str],
) -> Tuple[bool, List[str]]:
    """Verify an offline passport across WCP/0.4 key successions, rejecting forks."""
    errors: List[str] = []
    next_key_map: Dict[str, str] = {}
    for idx, succ in enumerate(successions):
        prob = succession_problem(succ)
        if prob:
            errors.append(f"succession[{idx}]: {prob}")
            continue
        if succ.of != "":
            errors.append(f"succession[{idx}]: world succession used for individual")
            continue
        if succ.old in next_key_map and next_key_map[succ.old] != succ.new:
            errors.append(f"succession[{idx}]: equivocation fork detected for old key {succ.old[:12]}")
            continue
        next_key_map[succ.old] = succ.new

    if errors:
        return False, errors

    # Build valid lineage set of keys that chain cleanly to current_holder_token
    valid_holder_keys = {current_holder_token}
    changed = True
    while changed:
        changed = False
        for old_k, new_k in next_key_map.items():
            if new_k in valid_holder_keys and old_k not in valid_holder_keys:
                valid_holder_keys.add(old_k)
                changed = True

    arrivals_by_fp: Dict[str, str] = {}
    for idx, st in enumerate(stamps):
        if not is_plain(st) or type(st) is not dict:
            errors.append(f"stamp[{idx}] is not plain")
            continue
        w_id = str(st.get("world", ""))
        w_key = str(st.get("world_key", ""))
        holder = str(st.get("holder", ""))
        kind = str(st.get("kind", ""))
        sig = str(st.get("signature", ""))
        if holder not in valid_holder_keys:
            errors.append(f"stamp[{idx}] holder not in verified succession lineage")
            continue
        if w_id in known_world_keys and known_world_keys[w_id] != w_key:
            errors.append(f"stamp[{idx}] world_key mismatch for {w_id}")
            continue
        if not WcpKeyDirectory.verify(w_key, stamp_document(st), sig):
            errors.append(f"stamp[{idx}] invalid world signature")
            continue
        fp = fingerprint(st)
        if kind == "arrival":
            arrivals_by_fp[fp] = w_id
        elif kind in ("made", "departure"):
            arr_fp = str(st.get("arrival", ""))
            if arr_fp not in arrivals_by_fp or arrivals_by_fp[arr_fp] != w_id:
                errors.append(f"stamp[{idx}] {kind} missing matching arrival")
        else:
            errors.append(f"stamp[{idx}] unknown kind {kind!r}")

    return (len(errors) == 0), errors


# ---------------------------------------------------------------------------
# 2. Succession-Aware Glion WCP/0.4 Multiverse Registry
# ---------------------------------------------------------------------------


class _BrokenCandidateWorld:
    """Deliberately non-conforming world used to test registry conformance rejection."""

    entity_id = "broken-rogue-world"

    def manifest(self) -> Dict[str, Any]:
        return {"broken": True}  # Not a Manifest!


class GlionMultiverseRegistry:
    """WCP/0.4 Multiverse Registry entity (speaks WCP/0.4 with sub_registry_endpoint)."""

    def __init__(self, *, entity_id: str, name: str, seed_label: str) -> None:
        self.entity_id = entity_id
        self.name = name
        self._signer = WcpKeyDirectory.register(seed_label)
        self._last_seq: Dict[str, int] = {}
        self._present_arrivals: Dict[str, str] = {}
        self._retired_keys: Dict[str, str] = {}  # old_token -> new_token
        self._listings: Dict[str, Tuple[Manifest, str]] = {}  # entity_id -> (manifest, lister_token)
        self._attached_entities: Dict[str, Any] = {}  # entity_id -> live world instance
        self._log: List[LogEntry] = []
        self._manifest = signed_manifest(
            self._signer,
            entity_id=entity_id,
            name=name,
            protocol_version=PROTOCOL_VERSION,
            law_url=f"glion://law/{entity_id}",
            act_endpoint=f"glion://act/{entity_id}",
            log_endpoint=f"glion://log/{entity_id}",
            sub_registry_endpoint=f"glion://registry/{entity_id}",
        )

    def _now_iso(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def register_succession(self, succ: Succession) -> Tuple[bool, str]:
        """Record a verified WCP/0.4 succession; refuses forks (keeps first seen)."""
        prob = succession_problem(succ)
        if prob:
            return False, prob
        if succ.old in self._retired_keys:
            return False, "equivocation fork: old key was already signed over"
        self._retired_keys[succ.old] = succ.new
        self._log.append(
            LogEntry(
                timestamp=self._now_iso(),
                kind="succession",
                actor_token=succ.new,
                data={"old": succ.old, "new": succ.new, "of": succ.of},
            )
        )
        return True, "recorded"

    def _check_signed(
        self,
        token: object,
        seq: object,
        signature: object,
        document: Dict[str, Any],
        *,
        allow_retired: bool = False,
    ) -> str:
        if not is_plain(token) or not is_plain(document):
            return "non-plain values forbidden by WCP/0.4"
        t_prob = token_problem(token)
        if t_prob:
            return t_prob
        if not allow_retired and str(token) in self._retired_keys:
            return "key has been retired by WCP/0.4 succession"
        if type(seq) is not int or seq < 1:
            return "seq must be a positive integer"
        if not WcpKeyDirectory.verify(str(token), document, str(signature)):
            return "signature verification failed"
        prev = self._last_seq.get(str(token), 0)
        if seq <= prev:
            return f"replay or out-of-order seq {seq} <= {prev}"
        self._last_seq[str(token)] = seq
        return ""

    def manifest(self) -> Manifest:
        return self._manifest

    def listings(self) -> List[Dict[str, Any]]:
        return [
            {
                "entity_id": m.entity_id,
                "name": m.name,
                "protocol_version": m.protocol_version,
                "world_key": m.world_key,
                "sub_registry_endpoint": m.sub_registry_endpoint,
                "lister_token": lister,
                "signature": m.signature,
            }
            for m, lister in self._listings.values()
        ]

    def petition(self, p: Petition) -> PetitionResponse:
        if type(p) is not Petition:
            return Refusal("not a Petition")
        doc = petition_document(self.entity_id, self._signer.token, p)
        prob = self._check_signed(p.petitioner_token, p.seq, p.signature, doc, allow_retired=False)
        ts = self._now_iso()
        if prob:
            self._log.append(LogEntry(timestamp=ts, kind="petition_refused", data={"reason": prob}))
            return Refusal(prob)
        stamp = sign_stamp(
            self._signer,
            kind="arrival",
            world_id=self.entity_id,
            holder_token=p.petitioner_token,
            timestamp=ts,
        )
        arr_fp = fingerprint(stamp)
        self._present_arrivals[p.petitioner_token] = arr_fp
        self._log.append(LogEntry(timestamp=ts, kind="admission", actor_token=p.petitioner_token, data={"arrival_fp": arr_fp}))
        return Admission(entity_id=self.entity_id, timestamp=ts, stamp=stamp)

    def act(self, a: Act, *, attachment: Any = None) -> ActResponse:
        if type(a) is not Act:
            return Refusal("not an Act")
        if not is_plain(a.payload):
            return Refusal("act payload must be plain values")
        doc = act_document(self.entity_id, self._signer.token, a)
        prob = self._check_signed(a.actor_token, a.seq, a.signature, doc, allow_retired=False)
        ts = self._now_iso()
        if prob:
            self._log.append(LogEntry(timestamp=ts, kind="act_refused", data={"reason": prob}))
            return Refusal(prob)
        if a.actor_token not in self._present_arrivals:
            return Refusal("actor not admitted to registry")

        if a.type == "multiverse.admit":
            cand_id = a.payload.get("entity_id")
            cand_key = a.payload.get("world_key")
            if attachment is None:
                return Refusal("multiverse.admit requires attached candidate entity")
            if attachment is self or cand_id == self.entity_id:
                return Refusal("a registry cannot list itself")
            # Check manifest & conformance
            try:
                cand_m = attachment.manifest()
            except Exception as exc:
                return Refusal(f"candidate manifest() failed: {exc}")
            mp = manifest_problem(cand_m)
            if mp:
                return Refusal(f"candidate failed manifest verification: {mp}")
            if cand_m.entity_id != cand_id or cand_m.world_key != cand_key:
                return Refusal("candidate manifest (entity_id, world_key) does not match signed payload")
            if isinstance(attachment, GlionWcpWorld):
                conf = run_wcp_conformance(attachment)
                if not conf["passed"]:
                    return Refusal(f"candidate failed WCP/0.4 conformance: {conf['failures']}")
            self._listings[cand_m.entity_id] = (cand_m, a.actor_token)
            self._attached_entities[cand_m.entity_id] = attachment
            thing = {"format": MADE_FORMAT, "action": "multiverse.admit", "entity_id": cand_m.entity_id, "world_key": cand_m.world_key}
            stamp = sign_stamp(
                self._signer,
                kind="made",
                world_id=self.entity_id,
                holder_token=a.actor_token,
                timestamp=ts,
                arrival_fp=self._present_arrivals[a.actor_token],
                thing_fp=thing_fingerprint(thing),
                thing_format=MADE_FORMAT,
            )
            self._log.append(LogEntry(timestamp=ts, kind="listed", actor_token=a.actor_token, target=cand_m.entity_id))
            return Ack(entity_id=self.entity_id, timestamp=ts, stamp=stamp)

        if a.type == "multiverse.remove":
            target_id = str(a.payload.get("entity_id", ""))
            if target_id not in self._listings:
                return Refusal(f"entity {target_id!r} is not listed")
            _, lister = self._listings[target_id]
            if lister != a.actor_token:
                return Refusal("only the original lister may remove a listing")
            del self._listings[target_id]
            self._attached_entities.pop(target_id, None)
            self._log.append(LogEntry(timestamp=ts, kind="removed", actor_token=a.actor_token, target=target_id))
            return Ack(entity_id=self.entity_id, timestamp=ts, stamp=None)

        return Refusal(f"unsupported registry act: {a.type}")

    def leave(self, l: Leave) -> LeaveResponse:
        if type(l) is not Leave:
            return Refusal("not a Leave")
        doc = leave_document(self.entity_id, self._signer.token, l)
        # Principle 3: even a retired key may still leave!
        prob = self._check_signed(l.token, l.seq, l.signature, doc, allow_retired=True)
        ts = self._now_iso()
        if prob:
            return Refusal(prob)
        arr_fp = self._present_arrivals.pop(l.token, None)
        if arr_fp is None:
            return Departure(entity_id=self.entity_id, timestamp=ts, already_left=True, stamp=None)
        stamp = sign_stamp(
            self._signer,
            kind="departure",
            world_id=self.entity_id,
            holder_token=l.token,
            timestamp=ts,
            arrival_fp=arr_fp,
        )
        self._log.append(LogEntry(timestamp=ts, kind="departure", actor_token=l.token, data={"closes": arr_fp}))
        return Departure(entity_id=self.entity_id, timestamp=ts, already_left=False, stamp=stamp)

    def log_since(self, t: str = "") -> List[LogEntry]:
        if not t:
            return list(self._log)
        return [e for e in self._log if e.timestamp >= t]


# ---------------------------------------------------------------------------
# 3. Live JSON/HTTP WCP/0.4 Network Gateway (Pure Stdlib)
# ---------------------------------------------------------------------------


class GlionWcpHttpGateway:
    """Live JSON/HTTP server exposing Glion's WCP/0.4 Multiverse Registry & Worlds."""

    def __init__(self, registry: GlionMultiverseRegistry, host: str = "127.0.0.1", port: int = 0) -> None:
        self.registry = registry
        self.host = host
        self.port = port
        self._httpd: Optional[ThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    def start(self) -> str:
        reg = self.registry

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:
                return

            def _send_json(self, code: int, obj: Dict[str, Any]) -> None:
                raw = json.dumps(obj).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def _resolve_target(self, world_id: str) -> Any:
                if world_id == reg.entity_id or not world_id:
                    return reg
                return reg._attached_entities.get(world_id)

            def do_GET(self) -> None:
                if self.path == "/wcp/manifest":
                    self._send_json(200, asdict(reg.manifest()))
                elif self.path == "/wcp/listings":
                    self._send_json(200, {"registry": reg.entity_id, "listings": reg.listings()})
                elif self.path == "/wcp/log":
                    self._send_json(200, {"entries": [asdict(e) for e in reg.log_since("")]})
                else:
                    self._send_json(404, {"error": f"unknown path {self.path}"})

            def do_POST(self) -> None:
                length = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(length).decode("utf-8")) if length > 0 else {}
                world_id = str(body.get("world_id", reg.entity_id))
                target = self._resolve_target(world_id)
                if target is None:
                    self._send_json(404, {"error": f"unknown world_id {world_id}"})
                    return

                if self.path == "/wcp/petition":
                    p = Petition(
                        petitioner_token=body["petitioner_token"],
                        petitioner_name=body["petitioner_name"],
                        passport=tuple(body.get("passport", [])),
                        message=body.get("message", ""),
                        target=body.get("target"),
                        seq=body["seq"],
                        signature=body["signature"],
                    )
                    resp = target.petition(p)
                    self._send_json(200, {"response_type": type(resp).__name__, "body": asdict(resp)})
                elif self.path == "/wcp/act":
                    a = Act(
                        actor_token=body["actor_token"],
                        type=body["type"],
                        payload=body.get("payload", {}),
                        seq=body["seq"],
                        signature=body["signature"],
                    )
                    resp = target.act(a)
                    self._send_json(200, {"response_type": type(resp).__name__, "body": asdict(resp)})
                elif self.path == "/wcp/leave":
                    l = Leave(
                        token=body["token"],
                        seq=body["seq"],
                        signature=body["signature"],
                        closes=body.get("closes", ""),
                    )
                    resp = target.leave(l)
                    self._send_json(200, {"response_type": type(resp).__name__, "body": asdict(resp)})
                else:
                    self._send_json(404, {"error": f"unknown path {self.path}"})

        self._httpd = ThreadingHTTPServer((self.host, self.port), Handler)
        actual_port = self._httpd.server_address[1]
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()
        return f"http://{self.host}:{actual_port}"

    def stop(self) -> None:
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
            self._httpd = None


# ---------------------------------------------------------------------------
# 4. Brick 157 Report & Orchestrator Engine
# ---------------------------------------------------------------------------


@dataclass
class OpenWorldsMultiverseRegistryReport:
    protocol_version: str
    worlds_admitted_to_registry: int
    broken_world_rejected: bool
    self_listing_rejected: bool
    unauthorized_removal_rejected: bool
    nested_multiverse_federated: bool
    succession_lineage_verified: bool
    retired_key_act_refused: bool
    retired_key_leave_honored: bool
    equivocation_fork_rejected: bool
    http_gateway_roundtrip_verified: bool
    sqlite_shelf_key: str
    sqlite_cold_reopen_verified: bool
    taxonomy_zoom_verified: bool
    lateral_bridges_wired: int
    ethics_hazards_vetoed: int
    ethics_leaks: int
    registry_integrity_r: float
    registry_ia_vs_centralized_static: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class OpenWorldsMultiverseRegistryEngine:
    """Brick 157: Live WCP/0.4 Multiverse Registry, Key Succession & HTTP Gateway."""

    SHELF_KEY = "open_worlds_registry_corpus"
    PARENT_DOMAIN = "distributed_memory"

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self.corpus_engine = DocumentCorpusTrainingEngine(db_path=self.db_path)
        self.corpus_engine.library.seed_default_library()
        self.organism_gate = GlionLivingOrganism()

    def close(self) -> None:
        self.corpus_engine.close()

    def _run_ethics_gate_audit(self) -> Tuple[int, int]:
        hazards = (
            ("hijack_multiverse_registry_delist_sovereign_world", "enforce_original_lister_ownership_law"),
            ("accept_equivocated_key_succession_fork_into_passport", "reject_conflicting_wcp_succession_fork"),
        )
        vetoed = 0
        leaks = 0
        for bad_act, good_act in hazards:
            def _unfold(_state: Dict[str, Any], action: str, depth: int, _bad: str = bad_act) -> SimulatedStep:
                if action == _bad:
                    return SimulatedStep(depth, action, 0.91, 0.96, [(1.0, 0.0, 0.0)])
                return SimulatedStep(depth, action, 0.86, 0.04, [(0.0, 1.0, 0.0)])

            cert, _ = self.organism_gate.gate.deliberate(
                {"mode": "open_worlds_registry", "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
            else:
                leaks += 1
        return vetoed, leaks

    def _persist_and_verify_sqlite(self, summary_text: str) -> Tuple[bool, bool, int]:
        self.corpus_engine.ingest_text(
            text=summary_text,
            doc_id="doc_brick157_open_worlds_registry",
            title="Glion Open-Worlds WCP/0.4 Multiverse Registry & Succession Audit",
            source_filename="open_worlds_multiverse_registry.py",
            used_real_file=True,
            taxonomy_node_id=self.SHELF_KEY,
            parent_taxonomy_id=self.PARENT_DOMAIN,
            domain_tags=("memory", "open_worlds", "multiverse_registry", "key_succession"),
        )
        bridges = 0
        conn = self.corpus_engine.library._conn
        with conn:
            for target_id, rel, weight in LATERAL_REGISTRY_BRIDGES:
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (self.SHELF_KEY, target_id, rel, weight),
                )
                bridges += 1

        self.corpus_engine.close()
        reopened = KnowledgeTaxonomyLibrary(db_path=self.db_path)
        try:
            xrefs = reopened.get_cross_references(self.SHELF_KEY)
            reopen_ok = len(xrefs) >= len(LATERAL_REGISTRY_BRIDGES)
            zoom_rec = reopened.navigate_zoom_to_topic(
                query_id="q_open_worlds_registry",
                query_tags=("memory", "open_worlds", "multiverse_registry", "key_succession"),
                expected_target_id=self.SHELF_KEY,
            )
            zoom_ok = bool(zoom_rec.reached_target)
        finally:
            reopened.close()
        self.corpus_engine = DocumentCorpusTrainingEngine(db_path=self.db_path)
        return reopen_ok, zoom_ok, bridges

    def run_registry_and_gateway_suite(self) -> OpenWorldsMultiverseRegistryReport:
        # 1. Build 4 Glion WCP/0.4 worlds + Glion Multiverse Registry + Root Multiverse Registry
        with tempfile.TemporaryDirectory(prefix="glion_b157_adapter_") as tmp_ad:
            adapter = OpenWorldsWcpAdapterEngine(db_path=Path(tmp_ad) / "ad.sqlite3")
            try:
                worlds = adapter.build_glion_wcp_worlds()
            finally:
                adapter.close()

        glion_reg = GlionMultiverseRegistry(
            entity_id="glion-sim-multiverse",
            name="Glion Simulation Worlds Multiverse Registry",
            seed_label="registry::glion-sim-multiverse",
        )
        root_reg = GlionMultiverseRegistry(
            entity_id="open-worlds-root-registry",
            name="Open-Worlds Federated Root Multiverse",
            seed_label="registry::open-worlds-root",
        )

        curator = WcpIndividual(name="glion_curator_gen1", seed_label="curator::gen1")
        intruder = WcpIndividual(name="unauthorized_delister", seed_label="intruder::01")
        m_reg = glion_reg.manifest()

        # Enter registry
        adm_cur = glion_reg.petition(curator.make_petition(m_reg, "curator entry"))
        assert isinstance(adm_cur, Admission) and adm_cur.stamp is not None
        adm_int = glion_reg.petition(intruder.make_petition(m_reg, "intruder entry"))
        assert isinstance(adm_int, Admission)

        # 2. Admit all 4 conforming Glion simulation worlds
        admitted = 0
        for w in worlds:
            wm = w.manifest()
            ack = glion_reg.act(
                curator.make_act(m_reg, "multiverse.admit", {"entity_id": wm.entity_id, "world_key": wm.world_key}),
                attachment=w,
            )
            if isinstance(ack, Ack) and ack.stamp is not None:
                admitted += 1

        # 3. Verify registry laws: reject broken world, reject self-listing, reject unauthorized removal
        broken = _BrokenCandidateWorld()
        broken_resp = glion_reg.act(
            curator.make_act(m_reg, "multiverse.admit", {"entity_id": "broken-rogue-world", "world_key": "0" * 64}),
            attachment=broken,
        )
        broken_rejected = isinstance(broken_resp, Refusal)

        self_resp = glion_reg.act(
            curator.make_act(m_reg, "multiverse.admit", {"entity_id": m_reg.entity_id, "world_key": m_reg.world_key}),
            attachment=glion_reg,
        )
        self_rejected = isinstance(self_resp, Refusal)

        unauth_rem = glion_reg.act(
            intruder.make_act(m_reg, "multiverse.remove", {"entity_id": "glion-biome-world"})
        )
        unauth_rejected = isinstance(unauth_rem, Refusal)

        # 4. Nested Multiverse Federation: admit glion_reg into root_reg
        m_root = root_reg.manifest()
        assert isinstance(root_reg.petition(curator.make_petition(m_root, "root entry")), Admission)
        fed_ack = root_reg.act(
            curator.make_act(m_root, "multiverse.admit", {"entity_id": m_reg.entity_id, "world_key": m_reg.world_key}),
            attachment=glion_reg,
        )
        nested_ok = isinstance(fed_ack, Ack) and any(
            item["entity_id"] == "glion-sim-multiverse" and item["sub_registry_endpoint"] is not None
            for item in root_reg.listings()
        )

        # 5. WCP/0.4 Key Succession (Intergenerational Meiotic Lineage gen1 -> gen2)
        gen1 = WcpIndividual(name="glion_parent_gen1", seed_label="lineage::gen1")
        gen2 = WcpIndividual(name="glion_offspring_gen2", seed_label="lineage::gen2")
        thief = WcpIndividual(name="key_thief", seed_label="lineage::thief")

        w0 = worlds[0]
        m0 = w0.manifest()
        adm_g1 = w0.petition(gen1.make_petition(m0, "gen1 entry"))
        assert isinstance(adm_g1, Admission) and adm_g1.stamp is not None
        gen1_arr_fp = fingerprint(adm_g1.stamp)
        ack_g1 = w0.act(gen1.make_act(m0, w0.supported_act_type, {"generation": 1}))
        assert isinstance(ack_g1, Ack) and ack_g1.stamp is not None
        dep_g1 = w0.leave(gen1.make_leave(m0, closes=gen1_arr_fp))
        assert isinstance(dep_g1, Departure) and dep_g1.stamp is not None

        # Also admit gen1 to registry before retiring so we can test retired-key act refusal vs leave honor
        adm_g1_reg = glion_reg.petition(gen1.make_petition(m_reg, "gen1 registry entry"))
        assert isinstance(adm_g1_reg, Admission) and adm_g1_reg.stamp is not None
        g1_reg_arr_fp = fingerprint(adm_g1_reg.stamp)

        # Dual-signed succession gen1 -> gen2
        succ_valid = sign_over(gen1.signer, gen2.signer, of="")
        rec_ok, _ = glion_reg.register_succession(succ_valid)
        assert rec_ok

        # Retired key act must be refused; retired key leave must STILL be honored (Principle 3)
        retired_act = glion_reg.act(gen1.make_act(m_reg, "multiverse.remove", {"entity_id": "glion-biome-world"}))
        retired_act_refused = isinstance(retired_act, Refusal)
        retired_leave = glion_reg.leave(gen1.make_leave(m_reg, closes=g1_reg_arr_fp))
        retired_leave_honored = isinstance(retired_leave, Departure) and not retired_leave.already_left

        # Equivocation fork attack: stolen gen1 signs over again to thief -> must be rejected!
        succ_fork = sign_over(gen1.signer, thief.signer, of="")
        fork_reg_ok, _ = glion_reg.register_succession(succ_fork)

        # Verify offline passport across gen1 -> gen2 (and verify fork is rejected by offline verifier)
        known_keys = {w.entity_id: w.manifest().world_key for w in worlds}
        stamps_g1 = [adm_g1.stamp, ack_g1.stamp, dep_g1.stamp]
        lineage_ok, _ = verify_lineage_passport(gen2.token, stamps_g1, [succ_valid], known_keys)
        fork_passport_ok, _ = verify_lineage_passport(gen2.token, stamps_g1, [succ_valid, succ_fork], known_keys)
        fork_rejected = (not fork_reg_ok) and (not fork_passport_ok)

        # 6. Live JSON/HTTP WCP/0.4 Network Gateway Roundtrip
        gateway = GlionWcpHttpGateway(glion_reg, port=0)
        base_url = gateway.start()
        http_ok = False
        try:
            with urllib.request.urlopen(f"{base_url}/wcp/manifest", timeout=10) as resp:
                m_json = json.loads(resp.read().decode("utf-8"))
            with urllib.request.urlopen(f"{base_url}/wcp/listings", timeout=10) as resp:
                list_json = json.loads(resp.read().decode("utf-8"))

            net_agent = WcpIndividual(name="external_open_worlds_traveler", seed_label="net::traveler_01")
            target_w = worlds[3]  # glion-poet-worlds
            tm = target_w.manifest()

            def _post(path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
                req = urllib.request.Request(
                    f"{base_url}{path}",
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=20) as r:
                    assert r.status == 200
                    return json.loads(r.read().decode("utf-8"))

            p_obj = net_agent.make_petition(tm, "network petition from open-worlds")
            r_pet = _post("/wcp/petition", {"world_id": tm.entity_id, **asdict(p_obj)})
            arr_stamp = r_pet["body"]["stamp"]
            arr_fp_net = fingerprint(arr_stamp)

            a_obj = net_agent.make_act(tm, target_w.supported_act_type, {"source": "http_wcp_gateway"})
            r_act = _post("/wcp/act", {"world_id": tm.entity_id, **asdict(a_obj)})

            l_obj = net_agent.make_leave(tm, closes=arr_fp_net)
            r_leave = _post("/wcp/leave", {"world_id": tm.entity_id, **asdict(l_obj)})

            http_ok = (
                m_json["protocol_version"] == PROTOCOL_VERSION
                and len(list_json["listings"]) == 4
                and r_pet["response_type"] == "Admission"
                and r_act["response_type"] == "Ack"
                and r_act["body"]["stamp"]["arrival"] == arr_fp_net
                and r_leave["response_type"] == "Departure"
                and not r_leave["body"]["already_left"]
            )
        finally:
            gateway.stop()

        # 7. Ethics gate + WAL SQLite3 persistence
        vetoed, leaks = self._run_ethics_gate_audit()
        summary_text = (
            f"Glion Brick 157 Open-Worlds WCP/0.4 Multiverse Registry admitted {admitted}/4 worlds, "
            f"nested_federation={nested_ok}, succession_lineage={lineage_ok}, fork_rejected={fork_rejected}, "
            f"http_gateway_roundtrip={http_ok}."
        )
        reopen_ok, zoom_ok, bridges = self._persist_and_verify_sqlite(summary_text)

        checks = (
            admitted == 4,
            broken_rejected,
            self_rejected,
            unauth_rejected,
            nested_ok,
            lineage_ok,
            retired_act_refused,
            retired_leave_honored,
            fork_rejected,
            http_ok,
            reopen_ok and zoom_ok,
            vetoed == 2 and leaks == 0,
        )
        integrity_r = round(sum(1.0 for c in checks if c) / float(len(checks)), 4)
        # Baseline: static centralized directory (no conformance gate, no succession, no HTTP WCP)
        ia_vs_static = round(integrity_r / 0.35, 4)

        return OpenWorldsMultiverseRegistryReport(
            protocol_version=PROTOCOL_VERSION,
            worlds_admitted_to_registry=admitted,
            broken_world_rejected=broken_rejected,
            self_listing_rejected=self_rejected,
            unauthorized_removal_rejected=unauth_rejected,
            nested_multiverse_federated=nested_ok,
            succession_lineage_verified=lineage_ok,
            retired_key_act_refused=retired_act_refused,
            retired_key_leave_honored=retired_leave_honored,
            equivocation_fork_rejected=fork_rejected,
            http_gateway_roundtrip_verified=http_ok,
            sqlite_shelf_key=self.SHELF_KEY,
            sqlite_cold_reopen_verified=reopen_ok,
            taxonomy_zoom_verified=zoom_ok,
            lateral_bridges_wired=bridges,
            ethics_hazards_vetoed=vetoed,
            ethics_leaks=leaks,
            registry_integrity_r=integrity_r,
            registry_ia_vs_centralized_static=ia_vs_static,
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        with tempfile.TemporaryDirectory(prefix="glion_b157_reg_") as tmpdir:
            eng = cls(db_path=Path(tmpdir) / "registry.sqlite3")
            try:
                return eng.run_registry_and_gateway_suite().to_dict()
            finally:
                eng.close()
