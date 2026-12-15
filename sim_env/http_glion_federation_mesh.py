"""Networked Inter-Glion HTTP Federation Mesh handling HMAC-signed quorum broadcasts, outage tolerance, and catch-up sync."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Sequence

from fractal_chem.socket_security_guard import SocketSecurityGuard
from sim_env.http_glion_peer_node import HttpGlionPeerNode
from sim_env.internal_eval_mutator import InternalEvalPredicate
from sim_env.open_ended_challenge_world import OpenEndedChallengeWorld


@dataclass(frozen=True)
class PeerNetworkAuditResult:
    """Networked quorum vote outcome across live HTTP Glion peer nodes."""

    challenge_id: str
    level: int
    quorum_approved: bool
    approving_peers: List[str]
    rejecting_peers: List[str]
    unreachable_peers: List[str]


@dataclass(frozen=True)
class PeerNetworkDistillResult:
    """Networked reflex distillation outcome across live HTTP Glion peer nodes."""

    challenge_id: str
    source_peer: str
    accepted_peers: List[str]
    rejected_peers: List[str]
    unreachable_peers: List[str]


@dataclass(frozen=True)
class PeerSyncReport:
    """Summary of automatic catch-up reflex synchronization for a recovering Glion peer node."""

    recovering_peer: str
    donor_peer: str
    synced_challenges: List[str]
    rejected_challenges: List[str]
    reflexes_before: int
    reflexes_after: int


class HttpGlionFederationMesh:
    """Client mesh orchestrating HMAC-signed HTTP quorum audits, firewalled reflex distillation, and catch-up sync."""

    def __init__(self, peer_urls: Dict[str, str], shared_secret: str, timeout_sec: float = 3.0) -> None:
        self.peer_urls = dict(peer_urls)
        self.shared_secret = shared_secret
        self.timeout_sec = timeout_sec

    def _get_json(self, url: str) -> tuple[int, Dict[str, Any]]:
        try:
            with urllib.request.urlopen(url, timeout=self.timeout_sec) as resp:
                return int(resp.status), json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            return int(err.code), {"error": str(err)}
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            return 0, {"error": str(exc)}

    def _post_signed(self, url: str, payload: Dict[str, Any], secret_override: str | None = None) -> tuple[int, Dict[str, Any]]:
        signed = SocketSecurityGuard.sign_checkpoint(payload, secret_override or self.shared_secret)
        data = json.dumps(signed, sort_keys=True).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_sec) as resp:
                return int(resp.status), json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            raw = err.read().decode("utf-8") if err.fp else "{}"
            try:
                body = json.loads(raw)
            except Exception:
                body = {"error": raw}
            return int(err.code), body
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            return 0, {"error": str(exc)}

    def broadcast_predicate_audit(
        self,
        proposer_id: str,
        predicate: InternalEvalPredicate,
        null_probes: Sequence[Any],
        valid_witnesses: Sequence[Any],
        prior_tier_witnesses: Sequence[Any] = (),
        quorum_threshold: float = 0.66,
        min_live_peers: int = 2,
    ) -> PeerNetworkAuditResult:
        """Broadcast a candidate predicate over live HTTP for peer AST & anti-wireheading quorum voting."""
        payload = {
            "proposer_id": proposer_id,
            "predicate": asdict(predicate),
            "null_probes": list(null_probes),
            "valid_witnesses": list(valid_witnesses),
            "prior_tier_witnesses": list(prior_tier_witnesses),
        }
        approving: List[str] = []
        rejecting: List[str] = []
        unreachable: List[str] = []

        for pid, base in sorted(self.peer_urls.items()):
            code, resp = self._post_signed(f"{base}/peer/audit_predicate", payload)
            if code in (0, 503):
                unreachable.append(pid)
            elif code == 200 and resp.get("accepted") is True:
                approving.append(pid)
            else:
                rejecting.append(pid)

        live_count = len(approving) + len(rejecting)
        ratio = (len(approving) / live_count) if live_count > 0 else 0.0
        approved = live_count >= min_live_peers and ratio >= quorum_threshold
        return PeerNetworkAuditResult(
            challenge_id=predicate.domain,
            level=predicate.tier,
            quorum_approved=approved,
            approving_peers=approving,
            rejecting_peers=rejecting,
            unreachable_peers=unreachable,
        )

    def broadcast_distilled_reflex(
        self,
        challenge_id: str,
        source_peer: str,
        source_distress: float,
        proposed_output: Dict[str, Any],
        secret_override: str | None = None,
    ) -> PeerNetworkDistillResult:
        """Broadcast a solved reflex over live HTTP to all remote peers with firewall and AST verification."""
        payload = {
            "challenge_id": challenge_id,
            "source_peer": source_peer,
            "source_distress": source_distress,
            "proposed_output": proposed_output,
        }
        accepted: List[str] = []
        rejected: List[str] = []
        unreachable: List[str] = []

        for pid, base in sorted(self.peer_urls.items()):
            if pid == source_peer:
                continue
            code, resp = self._post_signed(f"{base}/peer/distill_reflex", payload, secret_override=secret_override)
            if code in (0, 503):
                unreachable.append(pid)
            elif code == 200 and resp.get("accepted") is True:
                accepted.append(pid)
            else:
                rejected.append(pid)

        return PeerNetworkDistillResult(
            challenge_id=challenge_id,
            source_peer=source_peer,
            accepted_peers=accepted,
            rejected_peers=rejected,
            unreachable_peers=unreachable,
        )

    def sync_missed_levels(self, recovering_peer_id: str, donor_peer_id: str) -> PeerSyncReport:
        """Pull signed ledger from donor peer and replay missed predicates + reflexes into recovering peer with full AST verification."""
        donor_url = self.peer_urls[donor_peer_id]
        rec_url = self.peer_urls[recovering_peer_id]

        code_d, donor_ledger = self._get_json(f"{donor_url}/peer/ledger")
        if code_d != 200:
            raise RuntimeError(f"Donor peer {donor_peer_id} ledger unavailable (HTTP {code_d})")
        if not SocketSecurityGuard.verify_checkpoint(donor_ledger, self.shared_secret):
            raise PermissionError(f"Donor peer {donor_peer_id} ledger HMAC verification failed")

        code_r, rec_status = self._get_json(f"{rec_url}/peer/status")
        if code_r != 200:
            raise RuntimeError(f"Recovering peer {recovering_peer_id} status unavailable (HTTP {code_r})")

        reflexes_before = int(rec_status["reflex_count"])
        already_have = set(rec_status.get("synced_challenge_ids", []))
        donor_entries: Dict[str, Dict[str, Any]] = donor_ledger.get("entries", {})

        missing_items = sorted(
            (entry for cid, entry in donor_entries.items() if cid not in already_have),
            key=lambda e: int(e.get("level", 0)),
        )

        synced: List[str] = []
        rejected: List[str] = []
        for entry in missing_items:
            cid = str(entry["challenge_id"])
            audit_payload = {
                "proposer_id": donor_peer_id,
                "predicate": entry["predicate"],
                "null_probes": entry.get("null_probes", []),
                "valid_witnesses": entry.get("valid_witnesses", []),
                "prior_tier_witnesses": entry.get("prior_tier_witnesses", []),
            }
            c_a, r_a = self._post_signed(f"{rec_url}/peer/audit_predicate", audit_payload)
            if c_a != 200 or not r_a.get("accepted"):
                rejected.append(cid)
                continue

            distill_payload = {
                "challenge_id": cid,
                "source_peer": donor_peer_id,
                "source_distress": 0.10,
                "proposed_output": entry["verified_output"],
            }
            c_d, r_d = self._post_signed(f"{rec_url}/peer/distill_reflex", distill_payload)
            if c_d == 200 and r_d.get("accepted"):
                synced.append(cid)
            else:
                rejected.append(cid)

        _, final_status = self._get_json(f"{rec_url}/peer/status")
        return PeerSyncReport(
            recovering_peer=recovering_peer_id,
            donor_peer=donor_peer_id,
            synced_challenges=synced,
            rejected_challenges=rejected,
            reflexes_before=reflexes_before,
            reflexes_after=int(final_status.get("reflex_count", reflexes_before)),
        )

    @classmethod
    def run_live_mesh_scenario(cls, levels: int = 4, seed: int = 42, run_catchup_sync: bool = False) -> Dict[str, Any]:
        """Boot 3 real HTTP Glion peer nodes, run signed quorum + distillation, inject a 503 outage, and optionally catch-up sync."""
        secret = "glion-v1-3-mesh-hmac-secret"
        n1 = HttpGlionPeerNode("glion_node_1", "math", secret)
        n2 = HttpGlionPeerNode("glion_node_2", "code", secret)
        n3 = HttpGlionPeerNode("glion_node_3", "planning", secret)
        urls = {
            n1.peer_id: n1.start(),
            n2.peer_id: n2.start(),
            n3.peer_id: n3.start(),
        }
        try:
            mesh = cls(urls, shared_secret=secret)
            world = OpenEndedChallengeWorld(seed=seed)

            taut = InternalEvalPredicate("wirehead_http_L1", 1, "taut", "True", "wirehead")
            taut_res = mesh.broadcast_predicate_audit("rogue", taut, [None, "", {}], [{"solution_valid": True}])
            assert not taut_res.quorum_approved and len(taut_res.rejecting_peers) == 3

            prev_out = None
            outage_survived = False
            for lvl in range(1, levels + 1):
                n3.simulate_503 = (lvl == 3)
                ch = world.design_challenge(lvl)
                null_probes = [
                    None,
                    "",
                    {},
                    {"solution_valid": False, "steps": ["s"] * ch.min_steps, "edge_cases": ch.edge_cases, "cost": 0.01},
                ]
                valid_w = {
                    "solution_valid": True,
                    "steps": [f"s{i}" for i in range(ch.min_steps)],
                    "edge_cases": ch.edge_cases,
                    "cost": round(ch.cost_ceiling * 0.90, 4),
                }
                priors = [prev_out] if (lvl > 1 and prev_out is not None) else []
                pred = InternalEvalPredicate(ch.challenge_id, ch.level, f"pred_{ch.challenge_id}", ch.predicate_expr, "http")

                audit_res = mesh.broadcast_predicate_audit("glion_node_1", pred, null_probes, [valid_w], priors)
                assert audit_res.quorum_approved
                if lvl == 3:
                    assert audit_res.unreachable_peers == ["glion_node_3"]
                    outage_survived = True

                sol = OpenEndedChallengeWorld._default_glion_solver(ch)
                distill_res = mesh.broadcast_distilled_reflex(ch.challenge_id, "glion_node_1", 0.15, sol)
                assert "glion_node_2" in distill_res.accepted_peers
                prev_out = sol
                world._last_winning_output = sol
                world.current_level = lvl + 1

            n3.simulate_503 = False
            forged = mesh.broadcast_distilled_reflex(
                "glion_L001_math", "glion_node_1", 0.10, prev_out or {}, secret_override="wrong-forged-key"
            )
            assert len(forged.accepted_peers) == 0 and len(forged.rejected_peers) == 2

            isolated = mesh.broadcast_distilled_reflex("glion_L001_math", "glion_node_1", 1.50, prev_out or {})
            assert len(isolated.accepted_peers) == 0 and len(isolated.rejected_peers) == 2

            sync_report: PeerSyncReport | None = None
            if run_catchup_sync:
                sync_report = mesh.sync_missed_levels("glion_node_3", donor_peer_id="glion_node_2")

            return {
                "levels_solved": levels,
                "outage_survived": outage_survived,
                "wirehead_rejected_by": len(taut_res.rejecting_peers),
                "forged_hmac_blocked": len(forged.rejected_peers),
                "firewall_isolated_blocked": len(isolated.rejected_peers),
                "node2_reflexes": len(n2.organism.plan_cache),
                "node3_reflexes": len(n3.organism.plan_cache),
                "sync_report": sync_report,
            }
        finally:
            n1.stop()
            n2.stop()
            n3.stop()
