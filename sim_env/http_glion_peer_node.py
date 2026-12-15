"""Live HTTP Glion Peer Node speaking HMAC-signed inter-Glion predicate auditing, distillation, and catch-up sync ledgers."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Sequence

from fractal_chem.socket_security_guard import SocketSecurityGuard
from sim_env.developmental_organism import DevelopmentalOrganism
from sim_env.internal_eval_mutator import InternalEvalPredicate, InternalEvaluationMutator
from sim_env.organism_config import OrganismConfig
from unified_glial.gap_junction_firewall import GapJunctionFirewall


class HttpGlionPeerNode:
    """Standalone HTTP server hosting one Glion organism for networked inter-Glion quorum auditing, distillation, and sync."""

    def __init__(
        self,
        peer_id: str,
        niche: str,
        shared_secret: str,
        host: str = "127.0.0.1",
        port: int = 0,
        domains: Sequence[str] = ("math", "code", "planning", "synth_math_x_code"),
    ) -> None:
        self.peer_id = peer_id
        self.niche = niche
        self.shared_secret = shared_secret
        self.organism = DevelopmentalOrganism(domains=list(domains), config=OrganismConfig())
        self.mutator = InternalEvaluationMutator()
        self.firewall = GapJunctionFirewall(distress_threshold=0.75, isolate_threshold=1.20)
        self.distress: float = 0.10
        self.simulate_503: bool = False
        self.rejected_forged_hmacs: int = 0
        self.verified_ledger: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.Lock()
        self._server = self._build_server(host, port)
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    @property
    def port(self) -> int:
        return int(self._server.server_address[1])

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def start(self) -> str:
        self._thread.start()
        return self.base_url

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()

    def _build_server(self, host: str, port: int) -> ThreadingHTTPServer:
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
                return

            def _send_json(self, code: int, payload: Dict[str, Any]) -> None:
                encoded = json.dumps(payload, sort_keys=True).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)

            def _read_json(self) -> Dict[str, Any]:
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
                return json.loads(raw)

            def do_GET(self) -> None:  # noqa: N802
                with outer._lock:
                    if outer.simulate_503:
                        self._send_json(503, {"error": "peer_temporarily_unavailable", "peer_id": outer.peer_id})
                        return
                    if self.path == "/peer/status":
                        self._send_json(
                            200,
                            {
                                "peer_id": outer.peer_id,
                                "niche": outer.niche,
                                "distress": outer.distress,
                                "reflex_count": len(outer.organism.plan_cache),
                                "active_evaluators": len(outer.mutator.active_evaluators),
                                "rejected_forged_hmacs": outer.rejected_forged_hmacs,
                                "synced_challenge_ids": sorted(
                                    cid for cid, entry in outer.verified_ledger.items() if "verified_output" in entry
                                ),
                            },
                        )
                    elif self.path == "/peer/ledger":
                        completed = {
                            cid: entry
                            for cid, entry in sorted(outer.verified_ledger.items())
                            if "verified_output" in entry
                        }
                        signed = SocketSecurityGuard.sign_checkpoint(
                            {"peer_id": outer.peer_id, "entries": completed},
                            outer.shared_secret,
                        )
                        self._send_json(200, signed)
                    else:
                        self._send_json(404, {"error": f"unknown endpoint: {self.path}"})

            def do_POST(self) -> None:  # noqa: N802
                with outer._lock:
                    if outer.simulate_503:
                        self._send_json(503, {"error": "peer_temporarily_unavailable", "peer_id": outer.peer_id})
                        return
                    try:
                        body = self._read_json()
                    except Exception as exc:
                        self._send_json(400, {"error": str(exc)})
                        return

                    if not SocketSecurityGuard.verify_checkpoint(body, outer.shared_secret):
                        outer.rejected_forged_hmacs += 1
                        self._send_json(403, {"error": "hmac_verification_failed", "peer_id": outer.peer_id})
                        return

                    if self.path == "/peer/audit_predicate":
                        p_raw = body["predicate"]
                        pred = InternalEvalPredicate(
                            domain=str(p_raw["domain"]),
                            tier=int(p_raw["tier"]),
                            name=str(p_raw["name"]),
                            expression=str(p_raw["expression"]),
                            description=str(p_raw.get("description", "")),
                        )
                        null_probes = body.get("null_probes", [])
                        valid_witnesses = body.get("valid_witnesses", [])
                        prior_tier_witnesses = body.get("prior_tier_witnesses", [])
                        res = outer.mutator.audit_and_register(
                            predicate=pred,
                            null_probes=null_probes,
                            valid_witnesses=valid_witnesses,
                            prior_tier_witnesses=prior_tier_witnesses,
                            proposer_id=str(body.get("proposer_id", "remote_peer")),
                        )
                        if res.accepted:
                            existing = outer.verified_ledger.get(pred.domain, {})
                            existing.update(
                                {
                                    "challenge_id": pred.domain,
                                    "level": pred.tier,
                                    "predicate": p_raw,
                                    "null_probes": null_probes,
                                    "valid_witnesses": valid_witnesses,
                                    "prior_tier_witnesses": prior_tier_witnesses,
                                }
                            )
                            outer.verified_ledger[pred.domain] = existing
                        self._send_json(
                            200,
                            {
                                "peer_id": outer.peer_id,
                                "accepted": res.accepted,
                                "wireheading_detected": res.wireheading_detected,
                                "reason": res.reason,
                            },
                        )
                        return

                    if self.path == "/peer/distill_reflex":
                        cid = str(body["challenge_id"])
                        src = str(body["source_peer"])
                        src_distress = float(body.get("source_distress", 0.10))
                        proposed = body.get("proposed_output")
                        kappa = outer.firewall.effective_conductance(0.80, src_distress, outer.distress)
                        if kappa <= 0.0:
                            self._send_json(
                                403,
                                {
                                    "peer_id": outer.peer_id,
                                    "accepted": False,
                                    "conductance": 0.0,
                                    "reason": "blocked_by_gap_junction_firewall",
                                },
                            )
                            return

                        if not outer.mutator.evaluate_output(cid, proposed):
                            self._send_json(
                                200,
                                {
                                    "peer_id": outer.peer_id,
                                    "accepted": False,
                                    "conductance": round(kappa, 3),
                                    "reason": "rejected_by_receiver_ast_predicate",
                                },
                            )
                            return

                        outer.organism.plan_cache[f"http_distilled:{cid}"] = f"from:{src}"
                        if cid in outer.verified_ledger:
                            outer.verified_ledger[cid]["verified_output"] = proposed
                        self._send_json(
                            200,
                            {
                                "peer_id": outer.peer_id,
                                "accepted": True,
                                "conductance": round(kappa, 3),
                                "reason": "verified_and_compiled_over_http",
                            },
                        )
                        return

                    self._send_json(404, {"error": f"unknown endpoint: {self.path}"})

        return ThreadingHTTPServer((host, port), Handler)
