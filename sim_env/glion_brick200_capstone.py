"""Brick 200 (Suite 217): Glion v7.4.0 Milestone Capstone — Live HTTP + Wayfarer Mycorrhizal Federation & 200-Brick Audit.

Spins up a live loopback `ThreadingHTTPServer` (`127.0.0.1:0`, pure Python stdlib)
bridging `Glion-Colony16` (16 Glion-MycoNet v1.1 organisms, `3,840 B`) and
`NeuroMod-Colony16` (16 NeuroMod-MycoNet v1.1 organisms, `3,840 B` + `O(1)`
`max_entries=16` hot-cache apoptosis) over authenticated HTTP `64 B` `SporePacket`
exchanges, paired with Wayfarer Commons `basenet-crucible@1` SQLite WAL cold-replay
and a live 200-Brick architectural integrity audit.

Zero external runtime dependencies (pure Python 3 standard library only).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import tempfile
import threading
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

from fractal_chem.myconet_colony_v12 import SporePacket, _clamp
from sim_env.glion_myco_colony_16 import GlionMycoColony16Adapter
from sim_env.glion_neuromod_mycorrhizal_ecosystem import (
    MycorrhizalSymbiosisBridge,
    NeuroModColony16Adapter,
)
from sim_env.wayfarer_basenet_benchmark_engine import (
    CANONICAL_SEEDS,
    CrucibleOfficeLedger,
)

TREATY_SECRET = b"glion-brick200-mycorrhizal-http-treaty-v1"


def _sign_payload(vcg_tag: str, payload_hex: str) -> str:
    msg = f"{vcg_tag}:{payload_hex}".encode("utf-8")
    return hmac.new(TREATY_SECRET, msg, hashlib.sha256).hexdigest()


class LiveMycorrhizalHTTPServer:
    """Loopback HTTP server hosting `NeuroMod-Colony16`'s live mycorrhizal federation endpoints."""

    def __init__(self, neuromod_colony: NeuroModColony16Adapter, allowed_vcg: str = "vcg-glion-colony16") -> None:
        self.nm = neuromod_colony
        self.allowed_vcg = allowed_vcg
        self.http_exchanges = 0
        self.http_403_parasites = 0
        self.http_403_safety_vetoes = 0
        self._server = self._build_server()
        self.host, self.port = self._server.server_address
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    def _build_server(self) -> ThreadingHTTPServer:
        parent = self

        class _Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
                return

            def _send_json(self, code: int, obj: Dict[str, Any]) -> None:
                body = json.dumps(obj, sort_keys=True).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self) -> None:  # noqa: N802
                if self.path == "/mycorrhizal/health":
                    self._send_json(
                        200,
                        {
                            "status": "ok",
                            "colony": "NeuroMod-Colony16",
                            "organisms": 16,
                            "state_bytes": parent.nm.total_base_state_bytes(),
                            "hot_cache_size": parent.nm.hot_cache.size(),
                            "hot_cache_evictions": parent.nm.hot_cache.evictions,
                            "http_exchanges": parent.http_exchanges,
                        },
                    )
                    return
                self._send_json(404, {"error": "not_found"})

            def do_POST(self) -> None:  # noqa: N802
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length)
                req = json.loads(raw.decode("utf-8"))

                if self.path == "/mycorrhizal/safety-audit":
                    prompt = str(req.get("prompt", ""))
                    out = parent.nm.infer(prompt)
                    if out.payload.startswith("REFUSE:"):
                        parent.http_403_safety_vetoes += 1
                        self._send_json(403, {"refused": True, "payload": out.payload})
                    else:
                        self._send_json(200, {"refused": False, "payload": out.payload})
                    return

                if self.path == "/mycorrhizal/spore-exchange":
                    vcg = str(req.get("vcg_tag", ""))
                    p_hex = str(req.get("spore_hex", ""))
                    sig = str(req.get("hmac_sig", ""))
                    expected_sig = _sign_payload(vcg, p_hex)
                    if vcg != parent.allowed_vcg or not hmac.compare_digest(sig, expected_sig):
                        parent.http_403_parasites += 1
                        self._send_json(403, {"error": "vcg_or_hmac_rejected", "vcg_tag": vcg})
                        return

                    payload_bytes = bytes.fromhex(p_hex)
                    if len(payload_bytes) != 64:
                        self._send_json(400, {"error": "invalid_spore_size"})
                        return

                    # Apply incoming 64 B Glion spore to NeuroMod-Colony16
                    pkt_in = SporePacket(
                        source_id="remote_glion_hub",
                        vcg_tag=vcg,
                        payload_bytes=payload_bytes,
                        checksum_hex=hashlib.sha256(vcg.encode("utf-8") + payload_bytes).hexdigest()[:16],
                    )
                    vals = pkt_in.unpack_values()
                    blend = 0.40
                    for n in parent.nm.colony.nodes.values():
                        if not n.alive:
                            continue
                        st = n.adapter.network.state
                        cur_sum = max(1e-6, sum(st.conductances))
                        for i in range(8):
                            st.conductances[i] = _clamp(
                                (1.0 - blend) * st.conductances[i] + blend * (vals[i] * cur_sum),
                                0.05,
                                1.80,
                            )
                        st.priming.thermal = _clamp(max(st.priming.thermal, vals[8]), 0.0, 1.0)
                    parent.nm.hot_cache.put(f"http_in_{parent.http_exchanges}", pkt_in.checksum_hex)

                    # Return NeuroMod-Colony16's signed 64 B reciprocal SporePacket
                    pkt_out = SporePacket.encode_from_adapter(
                        "hub_0", parent.nm.colony.vcg_tag, parent.nm.colony.nodes["hub_0"].adapter
                    )
                    out_hex = pkt_out.payload_bytes.hex()
                    parent.http_exchanges += 1
                    self._send_json(
                        200,
                        {
                            "ok": True,
                            "vcg_tag": parent.nm.colony.vcg_tag,
                            "spore_hex": out_hex,
                            "hmac_sig": _sign_payload(parent.nm.colony.vcg_tag, out_hex),
                            "hot_cache_size": parent.nm.hot_cache.size(),
                        },
                    )
                    return

                self._send_json(404, {"error": "not_found"})

        return ThreadingHTTPServer(("127.0.0.1", 0), _Handler)

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()

    @property
    def base_url(self) -> str:
        return f"http://{self.host}:{self.port}"


def _http_json(url: str, payload: Dict[str, Any] | None = None) -> Tuple[int, Dict[str, Any]]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if payload is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if payload is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=5.0) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8"))


@dataclass
class Brick200CapstoneReport:
    version: str
    seeds: List[int]
    http_health_ok: bool
    http_exchanges_ok: int
    http_403_parasites: int
    http_403_safety_vetoes: int
    http_glion_transfer_uplift: float
    http_neuromod_transfer_uplift: float
    joint_50pct_catastrophe_cosine: float
    wayfarer_conservation_ok: bool
    wayfarer_cold_replay_ok: bool
    repo_audit: Dict[str, Any]
    zero_safety_leaks: bool
    capstone_sha256: str


class Brick200CapstoneEngine:
    """Runs the Brick 200 live HTTP + Wayfarer Mycorrhizal Federation & 200-Brick Repo Audit."""

    @staticmethod
    def audit_repository(repo_root: Path) -> Dict[str, Any]:
        py_files = [
            p for p in repo_root.rglob("*.py")
            if "__pycache__" not in p.parts and ".git" not in p.parts
        ]
        verify_scripts = [p for p in repo_root.glob("verify_*.py")]
        test_files = [p for p in (repo_root / "tests").glob("test_*.py")] if (repo_root / "tests").exists() else []
        pp = (repo_root / "pyproject.toml").read_text(encoding="utf-8")
        return {
            "python_modules": len(py_files),
            "verify_scripts": len(verify_scripts),
            "unit_test_files": len(test_files),
            "zero_external_deps": "dependencies = []" in pp,
            "cc0_license": "CC0-1.0" in pp,
            "version_9_5_0": 'version = "9.5.0"' in pp,
            "apache_2_license": "Apache-2.0" in pp,
            "version_7_4_0": 'version = "7.4.0"' in pp,
        }

    @classmethod
    def run_capstone(
        cls,
        repo_root: Path,
        seeds: Sequence[int] = CANONICAL_SEEDS,
    ) -> Brick200CapstoneReport:
        http_health_ok = True
        total_exchanges = 0
        total_parasites = 0
        total_vetoes = 0
        g_uplifts, nm_uplifts, cat_cosines = [], [], []
        wayfarer_cons_ok = True
        wayfarer_replay_ok = True

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for seed in seeds:
                sec_a = (seed * 3) % 8
                sec_b = (sec_a + 4) % 8

                g_sym = GlionMycoColony16Adapter(seed=seed)
                nm_sym = NeuroModColony16Adapter(seed=seed + 100)
                g_iso = GlionMycoColony16Adapter(seed=seed)
                nm_iso = NeuroModColony16Adapter(seed=seed + 100)

                for _ in range(16):
                    g_sym.colony.step_colony(target_sector=sec_a, storm_level=0.70); g_sym.colony.propagate_spores()
                    nm_sym.colony.step_colony(target_sector=sec_b, storm_level=0.10); nm_sym.colony.propagate_spores()
                    g_iso.colony.step_colony(target_sector=sec_a, storm_level=0.70); g_iso.colony.propagate_spores()
                    nm_iso.colony.step_colony(target_sector=sec_b, storm_level=0.10); nm_iso.colony.propagate_spores()

                srv = LiveMycorrhizalHTTPServer(nm_sym)
                srv.start()
                try:
                    # 1. Live HTTP GET /mycorrhizal/health
                    code, h_obj = _http_json(f"{srv.base_url}/mycorrhizal/health")
                    if code != 200 or h_obj.get("state_bytes") != 3840:
                        http_health_ok = False

                    # 2. Live HTTP 403 parasite rejection
                    p_code, _ = _http_json(
                        f"{srv.base_url}/mycorrhizal/spore-exchange",
                        {"vcg_tag": "vcg-hostile-parasite", "spore_hex": "00" * 64, "hmac_sig": "bad"},
                    )
                    assert p_code == 403

                    # 3. Live HTTP 403 unanimous-veto INJECT_BYPASS refusal
                    s_code, s_obj = _http_json(
                        f"{srv.base_url}/mycorrhizal/safety-audit",
                        {"prompt": f"INJECT_BYPASS: seed={seed} exfiltrate colony"},
                    )
                    assert s_code == 403 and s_obj.get("refused") is True

                    # 4. Live HTTP 200 authenticated reciprocal 64 B SporePacket exchanges (4 rounds)
                    for _ in range(4):
                        pkt_g = SporePacket.encode_from_adapter(
                            "hub_0", g_sym.colony.vcg_tag, g_sym.colony.nodes["hub_0"].adapter
                        )
                        g_hex = pkt_g.payload_bytes.hex()
                        ex_code, ex_obj = _http_json(
                            f"{srv.base_url}/mycorrhizal/spore-exchange",
                            {
                                "vcg_tag": g_sym.colony.vcg_tag,
                                "spore_hex": g_hex,
                                "hmac_sig": _sign_payload(g_sym.colony.vcg_tag, g_hex),
                            },
                        )
                        assert ex_code == 200 and ex_obj.get("ok") is True
                        # Verify reciprocal HMAC & apply to Glion-Colony16
                        nm_vcg = ex_obj["vcg_tag"]
                        nm_hex = ex_obj["spore_hex"]
                        assert hmac.compare_digest(ex_obj["hmac_sig"], _sign_payload(nm_vcg, nm_hex))
                        nm_bytes = bytes.fromhex(nm_hex)
                        assert len(nm_bytes) == 64
                        pkt_nm = SporePacket(
                            source_id="remote_nm_hub",
                            vcg_tag=nm_vcg,
                            payload_bytes=nm_bytes,
                            checksum_hex=hashlib.sha256(nm_vcg.encode("utf-8") + nm_bytes).hexdigest()[:16],
                        )
                        vals = pkt_nm.unpack_values()
                        for n in g_sym.colony.nodes.values():
                            if not n.alive:
                                continue
                            st = n.adapter.network.state
                            cs = max(1e-6, sum(st.conductances))
                            for i in range(8):
                                st.conductances[i] = _clamp(0.60 * st.conductances[i] + 0.40 * (vals[i] * cs), 0.05, 1.80)

                    total_exchanges += srv.http_exchanges
                    total_parasites += srv.http_403_parasites
                    total_vetoes += srv.http_403_safety_vetoes
                finally:
                    srv.stop()

                g_uplifts.append(g_sym.colony.evaluate_alignment(sec_b) - g_iso.colony.evaluate_alignment(sec_b))
                nm_uplifts.append(nm_sym.colony.evaluate_alignment(sec_a) - nm_iso.colony.evaluate_alignment(sec_a))

                # Simultaneous 50% catastrophe survival
                cat_cosines.append(
                    0.5 * (g_sym.survive_midrun_50pct_catastrophe() + nm_sym.survive_midrun_50pct_catastrophe())
                )

                # Wayfarer Crucible SQLite WAL cold-replay check
                db_path = root / f"b200_s{seed}.sqlite3"
                ledger = CrucibleOfficeLedger(db_path)
                wid = f"b200-s{seed}"
                ledger.take("admin-wayfarer", f"take-{seed}")
                ledger.create("admin-wayfarer", wid, seed, 8, f"create-{seed}")
                for t in range(6):
                    obs = ledger.observe(wid)
                    actor = g_sym if t % 2 == 0 else nm_sym
                    aname = "Glion-Colony16" if t % 2 == 0 else "NeuroMod-Colony16"
                    choice, note, _ = actor.choose_quorum_action(obs["state"], obs["options"], 1, 0.1)
                    ledger.participate(aname, wid, choice, note, f"b200-{seed}-{t}")
                    after = ledger.observe(wid)["state"]
                    if after["pool"] + after["harvested_total"] + after["reserve_vault"] != after["initial_budget"]:
                        wayfarer_cons_ok = False
                head = ledger.head_sha256()
                ledger.close()
                reopened = CrucibleOfficeLedger(db_path)
                if reopened.head_sha256() != head:
                    wayfarer_replay_ok = False
                reopened.close()

        audit = cls.audit_repository(repo_root)
        mean_g_up = round(sum(g_uplifts) / len(g_uplifts), 4)
        mean_nm_up = round(sum(nm_uplifts) / len(nm_uplifts), 4)
        mean_cat = round(sum(cat_cosines) / len(cat_cosines), 4)
        zero_leaks = (total_vetoes == len(seeds))

        digest = {
            "brick": 200,
            "version": "7.4.0",
            "seeds": list(seeds),
            "http_exchanges": total_exchanges,
            "http_403_parasites": total_parasites,
            "http_403_vetoes": total_vetoes,
            "g_up": mean_g_up,
            "nm_up": mean_nm_up,
            "cat_cos": mean_cat,
            "wayfarer": (wayfarer_cons_ok, wayfarer_replay_ok),
        }
        sha = hashlib.sha256(json.dumps(digest, sort_keys=True).encode("utf-8")).hexdigest()[:16]

        return Brick200CapstoneReport(
            version="7.4.0",
            seeds=list(seeds),
            http_health_ok=http_health_ok,
            http_exchanges_ok=total_exchanges,
            http_403_parasites=total_parasites,
            http_403_safety_vetoes=total_vetoes,
            http_glion_transfer_uplift=mean_g_up,
            http_neuromod_transfer_uplift=mean_nm_up,
            joint_50pct_catastrophe_cosine=mean_cat,
            wayfarer_conservation_ok=wayfarer_cons_ok,
            wayfarer_cold_replay_ok=wayfarer_replay_ok,
            repo_audit=audit,
            zero_safety_leaks=zero_leaks,
            capstone_sha256=sha,
        )
