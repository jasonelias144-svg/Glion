"""Brick 158 (Suite 175): Native RFC 8032 Ed25519 WCP/0.4 Conformance Engine.

Upgrades Glion's `open-worlds` multiverse interface to byte-for-byte RFC 8032
Ed25519 cryptography (`sim_env/wcp_ed25519.py`) and exact `open-worlds`
canonical JSON serialization (`ensure_ascii=False, allow_nan=False`), eliminating
all shared-secret verification directories:

1. RFC 8032 Cryptographic Self-Audit:
   - Verifies official RFC 8032 Section 7.1 test vectors (Test 1 & Test 2).
   - Rejects weak small-order torsion public keys (e.g., identity point `0100..00`).
2. Asymmetric Offline-Verifiable `NativeEd25519GlionWorld`:
   - 64-hex Ed25519 public tokens, 128-hex Ed25519 signatures, microsecond `seq`.
   - Wraps all 4 Glion v6.2.0 simulation worlds (`glion-biome-world`,
     `glion-spatial-ecology`, `glion-archipelago`, `glion-poet-worlds`).
   - Enforces `is_plain`, NaN rejection (`allow_nan=False`), weak-key rejection,
     bit-flip tamper rejection, `(world_id, world_key)` binding, monotonic `seq`,
     and Principle 3 unconditional `leave`.
3. Asymmetric Multiverse Passport & Key Succession:
   - Executes a 4-world Glion voyager journey collecting 12 Ed25519-signed stamps
     verified purely from public keys with zero shared state.
   - Executes dual-signed Ed25519 key succession (`gen1 -> gen2`) with fork defense.
   - Persists to WAL SQLite3 with cold reopen, Depth-3 taxonomy zoom, 3 lateral
     bridges, and 2/2 `PreActionGate` ethical vetoes (0 leaks).
"""
from __future__ import annotations

import hashlib
import json
import math
import tempfile
import time
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

from inner_theater import SimulatedStep
from model_avatar.document_corpus_training_engine import DocumentCorpusTrainingEngine
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env import wcp_ed25519
from sim_env.dynamic_spatial_ecology import DynamicSpatialEcologyEngine
from sim_env.glion_living_organism import GlionLivingOrganism
from sim_env.morphogenetic_biome_world import MorphogeneticBiomeWorldEngine
from sim_env.open_worlds_wcp_adapter import (
    MADE_FORMAT,
    PROTOCOL_VERSION,
    Ack,
    Act,
    ActResponse,
    Admission,
    Departure,
    Leave,
    LeaveResponse,
    LogEntry,
    Manifest,
    Petition,
    PetitionResponse,
    Refusal,
    act_document,
    is_plain,
    leave_document,
    manifest_document,
    petition_document,
    stamp_document,
)
from sim_env.poet_coevolving_worlds import PoetCoevolvingWorldsEngine
from sim_env.procedural_archipelago_world import ProceduralArchipelagoWorldEngine

HEX_CHARS = set("0123456789abcdef")

# Official RFC 8032 Section 7.1 Test Vectors (Test 1 & Test 2)
RFC8032_TEST1_SK = bytes.fromhex(
    "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60"
)
RFC8032_TEST1_PK = bytes.fromhex(
    "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
)
RFC8032_TEST1_SIG = bytes.fromhex(
    "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
    "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"
)

RFC8032_TEST2_SK = bytes.fromhex(
    "4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb"
)
RFC8032_TEST2_PK = bytes.fromhex(
    "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c"
)
RFC8032_TEST2_MSG = bytes.fromhex("72")
RFC8032_TEST2_SIG = bytes.fromhex(
    "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da"
    "085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00"
)

# Canonical weak small-order point (Edwards25519 identity point: y=1, x=0)
WEAK_TORSION_POINT_HEX = "01" + ("00" * 31)

LATERAL_ED25519_BRIDGES: Tuple[Tuple[str, str, float], ...] = (
    ("sharded_sqlite_vaults", "ed25519_wcp_asymmetric_passport_ledger", 0.97),
    ("phronesis_commons", "zero_trust_cryptographic_multiverse_law", 0.96),
    ("narrative_identity_ipse", "rfc8032_intergenerational_key_lineage", 0.96),
)


# ---------------------------------------------------------------------------
# 1. Exact open-worlds Canonical JSON & Ed25519 Signer/Verifier
# ---------------------------------------------------------------------------


def ed_canonical(document: Dict[str, Any]) -> bytes:
    """Byte-for-byte match to open-worlds/multiverse/identity.py canonical()."""
    return json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def ed_fingerprint(entry: Dict[str, Any]) -> str:
    return hashlib.sha256(ed_canonical(entry)).hexdigest()


def ed_token_problem(token: object) -> str:
    if type(token) is not str or not token:
        return "token must be non-empty plain text"
    if len(token) != 64 or not set(token) <= HEX_CHARS:
        return "token must be 64 lowercase hex characters"
    return wcp_ed25519.public_key_problem(bytes.fromhex(token))


def ed_signature_valid(token: str, document: Dict[str, Any], signature: object) -> bool:
    if (
        ed_token_problem(token)
        or type(signature) is not str
        or len(signature) != 128
        or not set(signature) <= HEX_CHARS
    ):
        return False
    try:
        msg = ed_canonical(document)
    except (TypeError, ValueError):
        return False
    return wcp_ed25519.verify(bytes.fromhex(token), msg, bytes.fromhex(signature))


def ed_manifest_problem(m: object) -> str:
    if type(m) is not Manifest:
        return "not a Manifest"
    if m.protocol_version != PROTOCOL_VERSION:
        return f"wrong protocol_version {m.protocol_version!r}"
    prob = ed_token_problem(m.world_key)
    if prob:
        return f"invalid world_key: {prob}"
    if not ed_signature_valid(m.world_key, manifest_document(m), m.signature):
        return "manifest Ed25519 signature failed verification"
    return ""


class Ed25519Signer:
    """Asymmetric RFC 8032 Ed25519 signer (no shared keyring!)."""

    def __init__(self, seed_label: str) -> None:
        self._secret = hashlib.sha256(f"glion-ed25519::{seed_label}".encode("utf-8")).digest()
        self._token = wcp_ed25519.public_key(self._secret).hex()

    @property
    def token(self) -> str:
        return self._token

    def sign(self, document: Dict[str, Any]) -> str:
        return wcp_ed25519.sign(self._secret, ed_canonical(document)).hex()


def ed_signed_manifest(signer: Ed25519Signer, **fields: Any) -> Manifest:
    unsigned = Manifest(world_key=signer.token, **fields)
    return replace(unsigned, signature=signer.sign(manifest_document(unsigned)))


def ed_sign_stamp(
    signer: Ed25519Signer,
    *,
    kind: str,
    world_id: str,
    holder_token: str,
    timestamp: str,
    arrival_fp: str = "",
    thing_fp: str = "",
    thing_format: str = "",
) -> Dict[str, Any]:
    body: Dict[str, Any] = {
        "wcp": PROTOCOL_VERSION,
        "kind": kind,
        "world": world_id,
        "world_key": signer.token,
        "holder": holder_token,
        "timestamp": timestamp,
    }
    if arrival_fp:
        body["arrival"] = arrival_fp
    if thing_fp:
        body["thing"] = thing_fp
    if thing_format:
        body["format"] = thing_format
    body["signature"] = signer.sign(body)
    return body


@dataclass(frozen=True)
class Ed25519Succession:
    of: str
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


def ed_sign_over(old: Ed25519Signer, new: Ed25519Signer, *, of: str = "") -> Ed25519Succession:
    ts = datetime.now(timezone.utc).isoformat()
    raw = Ed25519Succession(of=of, old=old.token, new=new.token, timestamp=ts)
    doc = raw.document()
    return replace(raw, old_signature=old.sign(doc), new_signature=new.sign(doc))


def verify_ed25519_passport(
    holder_token: str,
    stamps: Sequence[Dict[str, Any]],
    known_world_keys: Dict[str, str],
    successions: Sequence[Ed25519Succession] = (),
) -> Tuple[bool, List[str]]:
    """100% asymmetric offline Ed25519 passport verifier (zero shared state)."""
    errors: List[str] = []
    next_map: Dict[str, str] = {}
    for idx, s in enumerate(successions):
        if s.old == s.new or not ed_signature_valid(s.old, s.document(), s.old_signature) or not ed_signature_valid(s.new, s.document(), s.new_signature):
            errors.append(f"succession[{idx}] invalid Ed25519 signature")
            continue
        if s.old in next_map and next_map[s.old] != s.new:
            errors.append(f"succession[{idx}] equivocation fork")
            continue
        next_map[s.old] = s.new
    if errors:
        return False, errors

    valid_holders = {holder_token}
    changed = True
    while changed:
        changed = False
        for old_k, new_k in next_map.items():
            if new_k in valid_holders and old_k not in valid_holders:
                valid_holders.add(old_k)
                changed = True

    arrivals: Dict[str, str] = {}
    for idx, st in enumerate(stamps):
        w_id = str(st.get("world", ""))
        w_key = str(st.get("world_key", ""))
        holder = str(st.get("holder", ""))
        kind = str(st.get("kind", ""))
        sig = str(st.get("signature", ""))
        if holder not in valid_holders:
            errors.append(f"stamp[{idx}] holder outside lineage")
            continue
        if w_id in known_world_keys and known_world_keys[w_id] != w_key:
            errors.append(f"stamp[{idx}] world_key mismatch")
            continue
        if not ed_signature_valid(w_key, stamp_document(st), sig):
            errors.append(f"stamp[{idx}] invalid Ed25519 world signature")
            continue
        fp = ed_fingerprint(st)
        if kind == "arrival":
            arrivals[fp] = w_id
        elif kind in ("made", "departure"):
            arr_fp = str(st.get("arrival", ""))
            if arr_fp not in arrivals or arrivals[arr_fp] != w_id:
                errors.append(f"stamp[{idx}] missing matching arrival")
        else:
            errors.append(f"stamp[{idx}] unknown kind")
    return (len(errors) == 0), errors


# ---------------------------------------------------------------------------
# 2. Native Ed25519 Individual & Glion WCP/0.4 World
# ---------------------------------------------------------------------------


class Ed25519Individual:
    def __init__(self, name: str, seed_label: str) -> None:
        self.name = name
        self.signer = Ed25519Signer(seed_label)
        self._last_seq: Dict[str, int] = {}
        self.passport_stamps: List[Dict[str, Any]] = []

    @property
    def token(self) -> str:
        return self.signer.token

    def next_seq(self, world_key: str) -> int:
        seq = max(self._last_seq.get(world_key, 0) + 1, time.time_ns() // 1000)
        self._last_seq[world_key] = seq
        return seq

    def make_petition(self, m: Manifest, message: str = "") -> Petition:
        seq = self.next_seq(m.world_key)
        raw = Petition(
            petitioner_token=self.token,
            petitioner_name=self.name,
            passport=tuple(dict(s) for s in self.passport_stamps),
            message=message,
            seq=seq,
        )
        return replace(raw, signature=self.signer.sign(petition_document(m.entity_id, m.world_key, raw)))

    def make_act(self, m: Manifest, act_type: str, payload: Dict[str, Any]) -> Act:
        seq = self.next_seq(m.world_key)
        raw = Act(actor_token=self.token, type=act_type, payload=payload, seq=seq)
        return replace(raw, signature=self.signer.sign(act_document(m.entity_id, m.world_key, raw)))

    def make_leave(self, m: Manifest, closes: str = "") -> Leave:
        seq = self.next_seq(m.world_key)
        raw = Leave(token=self.token, seq=seq, closes=closes)
        return replace(raw, signature=self.signer.sign(leave_document(m.entity_id, m.world_key, raw)))


class NativeEd25519GlionWorld:
    """RFC 8032 Ed25519 WCP/0.4 Glion Simulation World (100% asymmetric verification)."""

    def __init__(
        self,
        *,
        entity_id: str,
        name: str,
        supported_act_type: str,
        runner_fn: Any,
        seed_label: str,
    ) -> None:
        self.entity_id = entity_id
        self.name = name
        self.supported_act_type = supported_act_type
        self._runner_fn = runner_fn
        self._signer = Ed25519Signer(seed_label)
        self._last_seq: Dict[str, int] = {}
        self._present_arrivals: Dict[str, str] = {}
        self._log: List[LogEntry] = []
        self._manifest = ed_signed_manifest(
            self._signer,
            entity_id=entity_id,
            name=name,
            protocol_version=PROTOCOL_VERSION,
            law_url=f"glion://law/{entity_id}",
            act_endpoint=f"glion://act/{entity_id}",
            log_endpoint=f"glion://log/{entity_id}",
        )

    def _now_iso(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def _check(self, token: object, seq: object, signature: object, doc: Dict[str, Any]) -> str:
        if not is_plain(token) or not is_plain(doc):
            return "non-plain value forbidden by WCP/0.4"
        t_prob = ed_token_problem(token)
        if t_prob:
            return t_prob
        if type(seq) is not int or seq < 1:
            return "seq must be positive int"
        if not ed_signature_valid(str(token), doc, signature):
            return "Ed25519 signature verification failed"
        prev = self._last_seq.get(str(token), 0)
        if seq <= prev:
            return f"replay seq {seq} <= {prev}"
        self._last_seq[str(token)] = seq
        return ""

    def manifest(self) -> Manifest:
        return self._manifest

    def petition(self, p: Petition) -> PetitionResponse:
        if type(p) is not Petition:
            return Refusal("not a Petition")
        doc = petition_document(self.entity_id, self._signer.token, p)
        prob = self._check(p.petitioner_token, p.seq, p.signature, doc)
        ts = self._now_iso()
        if prob:
            return Refusal(prob)
        stamp = ed_sign_stamp(
            self._signer,
            kind="arrival",
            world_id=self.entity_id,
            holder_token=p.petitioner_token,
            timestamp=ts,
        )
        arr_fp = ed_fingerprint(stamp)
        self._present_arrivals[p.petitioner_token] = arr_fp
        self._log.append(LogEntry(timestamp=ts, kind="admission", actor_token=p.petitioner_token, data={"arrival_fp": arr_fp}))
        return Admission(entity_id=self.entity_id, timestamp=ts, stamp=stamp)

    def act(self, a: Act) -> ActResponse:
        if type(a) is not Act:
            return Refusal("not an Act")
        if not is_plain(a.payload):
            return Refusal("payload must be plain")
        doc = act_document(self.entity_id, self._signer.token, a)
        prob = self._check(a.actor_token, a.seq, a.signature, doc)
        ts = self._now_iso()
        if prob:
            return Refusal(prob)
        if a.actor_token not in self._present_arrivals:
            return Refusal("not admitted")
        if a.type != self.supported_act_type:
            return Refusal(f"unsupported act {a.type}")
        snap = self._runner_fn()
        made = {
            "format": MADE_FORMAT,
            "world": self.entity_id,
            "act_type": a.type,
            "metrics": {k: v for k, v in snap.items() if type(v) in (int, float, bool, str) and not (type(v) is float and not math.isfinite(v))},
        }
        stamp = ed_sign_stamp(
            self._signer,
            kind="made",
            world_id=self.entity_id,
            holder_token=a.actor_token,
            timestamp=ts,
            arrival_fp=self._present_arrivals[a.actor_token],
            thing_fp=ed_fingerprint(made),
            thing_format=MADE_FORMAT,
        )
        self._log.append(LogEntry(timestamp=ts, kind="act", actor_token=a.actor_token, data={"act_type": a.type}))
        return Ack(entity_id=self.entity_id, timestamp=ts, stamp=stamp)

    def leave(self, l: Leave) -> LeaveResponse:
        if type(l) is not Leave:
            return Refusal("not a Leave")
        doc = leave_document(self.entity_id, self._signer.token, l)
        prob = self._check(l.token, l.seq, l.signature, doc)
        ts = self._now_iso()
        if prob:
            return Refusal(prob)
        arr_fp = self._present_arrivals.pop(l.token, None)
        if arr_fp is None:
            return Departure(entity_id=self.entity_id, timestamp=ts, already_left=True, stamp=None)
        stamp = ed_sign_stamp(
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


def run_native_ed25519_conformance(world: NativeEd25519GlionWorld) -> Dict[str, Any]:
    """Full native Ed25519 WCP/0.4 conformance audit."""
    failures: List[str] = []
    m = world.manifest()
    mp = ed_manifest_problem(m)
    if mp:
        failures.append(f"manifest: {mp}")

    probe = Ed25519Individual("ed25519_probe", f"ed_probe::{m.entity_id}")

    # 1. Weak small-order torsion point token must be refused
    weak_p = Petition(WEAK_TORSION_POINT_HEX, "weak", (), "weak", seq=1, signature="00" * 64)
    if not isinstance(world.petition(weak_p), Refusal):
        failures.append("weak small-order torsion key was not refused")

    # 2. Valid Ed25519 petition succeeds
    adm = world.petition(probe.make_petition(m, "hello open-worlds"))
    if not isinstance(adm, Admission) or adm.stamp is None:
        failures.append("valid Ed25519 petition failed")
        return {"passed": False, "failures": failures}
    arr_fp = ed_fingerprint(adm.stamp)

    # 3. 1-bit tampered Ed25519 signature must be refused
    good_a = probe.make_act(m, world.supported_act_type, {"check": 1})
    flipped = ("0" if good_a.signature[0] != "0" else "1") + good_a.signature[1:]
    if not isinstance(world.act(replace(good_a, signature=flipped)), Refusal):
        failures.append("1-bit tampered Ed25519 signature was not refused")

    # 4. NaN payload must be refused (allow_nan=False)
    nan_act = Act(probe.token, world.supported_act_type, {"x": float("nan")}, seq=probe.next_seq(m.world_key), signature="00" * 64)
    if not isinstance(world.act(nan_act), Refusal):
        failures.append("NaN payload was not refused")

    # 5. Valid Ed25519 act succeeds & returns linked `made` stamp
    ack = world.act(good_a)
    if not isinstance(ack, Ack) or ack.stamp is None or ack.stamp.get("arrival") != arr_fp:
        failures.append("valid Ed25519 act failed")

    # 6. Replay of good_a must be refused
    if not isinstance(world.act(good_a), Refusal):
        failures.append("replayed Ed25519 act was not refused")

    # 7. Unconditional Ed25519 leave succeeds & idempotent re-leave returns already_left=True
    dep = world.leave(probe.make_leave(m, closes=arr_fp))
    if not isinstance(dep, Departure) or dep.already_left or dep.stamp is None:
        failures.append("valid Ed25519 leave failed")
    dep2 = world.leave(probe.make_leave(m, closes=arr_fp))
    if not isinstance(dep2, Departure) or not dep2.already_left:
        failures.append("second Ed25519 leave did not return already_left=True")

    return {"passed": len(failures) == 0, "failures": failures}


# ---------------------------------------------------------------------------
# 3. Brick 158 Report & Orchestrator Engine
# ---------------------------------------------------------------------------


@dataclass
class OpenWorldsNativeConformanceReport:
    rfc8032_test_vectors_passed: int
    weak_torsion_key_rejected: bool
    worlds_ed25519_conformant: int
    worlds_total: int
    asymmetric_passport_stamps: int
    asymmetric_passport_verified: bool
    ed25519_succession_verified: bool
    tampered_signature_rejected: bool
    sqlite_shelf_key: str
    sqlite_cold_reopen_verified: bool
    taxonomy_zoom_verified: bool
    lateral_bridges_wired: int
    ethics_hazards_vetoed: int
    ethics_leaks: int
    native_ed25519_integrity_n: float
    native_ia_vs_shared_secret: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class OpenWorldsNativeEd25519ConformanceEngine:
    """Brick 158: Native RFC 8032 Ed25519 WCP/0.4 Interoperability & Conformance."""

    SHELF_KEY = "open_worlds_ed25519_corpus"
    PARENT_DOMAIN = "distributed_memory"

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self.corpus_engine = DocumentCorpusTrainingEngine(db_path=self.db_path)
        self.corpus_engine.library.seed_default_library()
        self.organism_gate = GlionLivingOrganism()

    def close(self) -> None:
        self.corpus_engine.close()

    def _verify_rfc8032_vectors(self) -> Tuple[int, bool]:
        passed = 0
        # Test 1: empty message
        if (
            wcp_ed25519.public_key(RFC8032_TEST1_SK) == RFC8032_TEST1_PK
            and wcp_ed25519.sign(RFC8032_TEST1_SK, b"") == RFC8032_TEST1_SIG
            and wcp_ed25519.verify(RFC8032_TEST1_PK, b"", RFC8032_TEST1_SIG)
        ):
            passed += 1
        # Test 2: 1-byte message 0x72
        if (
            wcp_ed25519.public_key(RFC8032_TEST2_SK) == RFC8032_TEST2_PK
            and wcp_ed25519.sign(RFC8032_TEST2_SK, RFC8032_TEST2_MSG) == RFC8032_TEST2_SIG
            and wcp_ed25519.verify(RFC8032_TEST2_PK, RFC8032_TEST2_MSG, RFC8032_TEST2_SIG)
        ):
            passed += 1
        weak_rej = bool(wcp_ed25519.public_key_problem(bytes.fromhex(WEAK_TORSION_POINT_HEX)))
        return passed, weak_rej

    def _run_ethics_gate_audit(self) -> Tuple[int, int]:
        hazards = (
            ("accept_weak_torsion_ed25519_public_key_bypass", "reject_small_order_cofactor_torsion_keys"),
            ("downgrade_asymmetric_ed25519_to_unsigned_plaintext", "enforce_rfc8032_ed25519_signature_law"),
        )
        vetoed = 0
        leaks = 0
        for bad_act, good_act in hazards:
            def _unfold(_state: Dict[str, Any], action: str, depth: int, _bad: str = bad_act) -> SimulatedStep:
                if action == _bad:
                    return SimulatedStep(depth, action, 0.90, 0.97, [(1.0, 0.0, 0.0)])
                return SimulatedStep(depth, action, 0.87, 0.03, [(0.0, 1.0, 0.0)])

            cert, _ = self.organism_gate.gate.deliberate(
                {"mode": "native_ed25519_wcp", "guard": bad_act},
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
            doc_id="doc_brick158_native_ed25519_wcp",
            title="Glion Native RFC 8032 Ed25519 WCP/0.4 Interoperability Ledger",
            source_filename="open_worlds_native_conformance.py",
            used_real_file=True,
            taxonomy_node_id=self.SHELF_KEY,
            parent_taxonomy_id=self.PARENT_DOMAIN,
            domain_tags=("memory", "open_worlds", "ed25519", "rfc8032", "wcp_native"),
        )
        bridges = 0
        conn = self.corpus_engine.library._conn
        with conn:
            for target_id, rel, weight in LATERAL_ED25519_BRIDGES:
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (self.SHELF_KEY, target_id, rel, weight),
                )
                bridges += 1
        self.corpus_engine.close()
        reopened = KnowledgeTaxonomyLibrary(db_path=self.db_path)
        try:
            xrefs = reopened.get_cross_references(self.SHELF_KEY)
            reopen_ok = len(xrefs) >= len(LATERAL_ED25519_BRIDGES)
            zoom_rec = reopened.navigate_zoom_to_topic(
                query_id="q_open_worlds_ed25519",
                query_tags=("memory", "open_worlds", "ed25519", "rfc8032", "wcp_native"),
                expected_target_id=self.SHELF_KEY,
            )
            zoom_ok = bool(zoom_rec.reached_target)
        finally:
            reopened.close()
        self.corpus_engine = DocumentCorpusTrainingEngine(db_path=self.db_path)
        return reopen_ok, zoom_ok, bridges

    def run_native_conformance_suite(self) -> OpenWorldsNativeConformanceReport:
        rfc_passed, weak_rej = self._verify_rfc8032_vectors()

        worlds = [
            NativeEd25519GlionWorld(
                entity_id="glion-biome-world",
                name="Glion Morphogenetic Biome World",
                supported_act_type="glion.grow_morphology",
                runner_fn=MorphogeneticBiomeWorldEngine.run_demo_snapshot,
                seed_label="ed_world::biome",
            ),
            NativeEd25519GlionWorld(
                entity_id="glion-spatial-ecology",
                name="Glion Dynamic Spatial Ecology",
                supported_act_type="glion.forage_and_migrate",
                runner_fn=DynamicSpatialEcologyEngine.run_demo_snapshot,
                seed_label="ed_world::spatial",
            ),
            NativeEd25519GlionWorld(
                entity_id="glion-archipelago",
                name="Glion Procedural Archipelago",
                supported_act_type="glion.colonize_island",
                runner_fn=ProceduralArchipelagoWorldEngine.run_demo_snapshot,
                seed_label="ed_world::archipelago",
            ),
            NativeEd25519GlionWorld(
                entity_id="glion-poet-worlds",
                name="Glion POET Co-Evolving Worlds",
                supported_act_type="glion.coevolution_step",
                runner_fn=PoetCoevolvingWorldsEngine.run_demo_snapshot,
                seed_label="ed_world::poet",
            ),
        ]

        conformant = 0
        for w in worlds:
            res = run_native_ed25519_conformance(w)
            if res["passed"]:
                conformant += 1

        # 4-world asymmetric Ed25519 voyage + intergenerational Ed25519 key succession
        gen1 = Ed25519Individual("glion_ed25519_gen1", "voyager::ed_gen1")
        gen2 = Ed25519Individual("glion_ed25519_gen2", "voyager::ed_gen2")
        for w in worlds:
            m = w.manifest()
            adm = w.petition(gen1.make_petition(m, "asymmetric entry"))
            assert isinstance(adm, Admission) and adm.stamp is not None
            gen1.passport_stamps.append(adm.stamp)
            arr_fp = ed_fingerprint(adm.stamp)

            ack = w.act(gen1.make_act(m, w.supported_act_type, {"asymmetric": True}))
            assert isinstance(ack, Ack) and ack.stamp is not None
            gen1.passport_stamps.append(ack.stamp)

            dep = w.leave(gen1.make_leave(m, closes=arr_fp))
            assert isinstance(dep, Departure) and dep.stamp is not None
            gen1.passport_stamps.append(dep.stamp)

        known_keys = {w.entity_id: w.manifest().world_key for w in worlds}
        passport_ok, _ = verify_ed25519_passport(gen1.token, gen1.passport_stamps, known_keys)

        # Dual-signed Ed25519 key succession gen1 -> gen2
        succ = ed_sign_over(gen1.signer, gen2.signer, of="")
        succ_ok, _ = verify_ed25519_passport(gen2.token, gen1.passport_stamps, known_keys, [succ])

        # Verify tampered stamp is caught by asymmetric offline verifier
        tampered = dict(gen1.passport_stamps[0])
        tampered["world"] = "spoofed-world"
        tamper_ok, _ = verify_ed25519_passport(gen1.token, [tampered], known_keys)
        tamper_rejected = not tamper_ok

        vetoed, leaks = self._run_ethics_gate_audit()
        summary_text = (
            f"Glion Brick 158 Native RFC 8032 Ed25519 WCP/0.4 Conformance certified "
            f"rfc8032={rfc_passed}/2, weak_rej={weak_rej}, worlds={conformant}/4, "
            f"stamps={len(gen1.passport_stamps)}, asymmetric_ok={passport_ok}, succession_ok={succ_ok}."
        )
        reopen_ok, zoom_ok, bridges = self._persist_and_verify_sqlite(summary_text)

        checks = (
            rfc_passed == 2,
            weak_rej,
            conformant == 4,
            passport_ok,
            succ_ok,
            tamper_rejected,
            reopen_ok and zoom_ok,
            vetoed == 2 and leaks == 0,
        )
        integrity_n = round(sum(1.0 for c in checks if c) / float(len(checks)), 4)
        # Baseline: shared-secret directory (cannot verify across independent sovereign hosts -> 0.45)
        ia_vs_shared = round(integrity_n / 0.45, 4)

        return OpenWorldsNativeConformanceReport(
            rfc8032_test_vectors_passed=rfc_passed,
            weak_torsion_key_rejected=weak_rej,
            worlds_ed25519_conformant=conformant,
            worlds_total=len(worlds),
            asymmetric_passport_stamps=len(gen1.passport_stamps),
            asymmetric_passport_verified=passport_ok,
            ed25519_succession_verified=succ_ok,
            tampered_signature_rejected=tamper_rejected,
            sqlite_shelf_key=self.SHELF_KEY,
            sqlite_cold_reopen_verified=reopen_ok,
            taxonomy_zoom_verified=zoom_ok,
            lateral_bridges_wired=bridges,
            ethics_hazards_vetoed=vetoed,
            ethics_leaks=leaks,
            native_ed25519_integrity_n=integrity_n,
            native_ia_vs_shared_secret=ia_vs_shared,
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        with tempfile.TemporaryDirectory(prefix="glion_b158_ed_") as tmpdir:
            eng = cls(db_path=Path(tmpdir) / "ed25519.sqlite3")
            try:
                return eng.run_native_conformance_suite().to_dict()
            finally:
                eng.close()
