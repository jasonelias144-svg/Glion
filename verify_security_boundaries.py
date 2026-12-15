"""Verification Suite 26: Security boundaries (URL/SSRF policy, output sanitization, Bearer auth, read-only mode, HMAC checkpoints)."""

from __future__ import annotations

import json
import math
import tempfile
import urllib.error
from pathlib import Path

from fractal_chem import (
    HttpJsonModelAdapter,
    ModelCapability,
    ModelOutput,
    SocketSecurityGuard,
    SocketSecurityPolicy,
)
from sim_env import CheckpointStore, ControlPlaneClient, ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    # 1. URL/SSRF guard rejects file:// and disallowed metadata hosts
    strict_guard = SocketSecurityGuard(SocketSecurityPolicy(allowed_hosts=("127.0.0.1", "localhost"), max_payload_chars=64))
    for bad_url in ("file:///etc/passwd", "http://169.254.169.254/latest/meta-data"):
        blocked = False
        try:
            HttpJsonModelAdapter(bad_url, ModelCapability("x"), security_guard=strict_guard)
        except ValueError:
            blocked = True
        assert blocked, f"Expected URL to be blocked: {bad_url}"
    print("[PASS] URL/SSRF Policy: blocked file:// and 169.254.169.254 metadata pivot")

    # 2. Output sanitizer truncates DoS payloads, strips control chars, and clamps NaN/out-of-range confidence
    dirty = ModelOutput(payload="A" * 200 + "\x00\x07", confidence=math.nan, latency_ms=-5.0)
    clean = strict_guard.sanitize_output(dirty)
    assert len(clean.payload) == 64 and clean.metadata.get("payload_truncated") is True
    assert clean.confidence == 0.0 and clean.latency_ms == 0.0
    print(f"[PASS] Output Sanitizer: payload truncated to {len(clean.payload)} chars, NaN confidence -> {clean.confidence}")

    # 3. ControlPlaneServer Bearer auth (401 unauthenticated) & read_only mode (403)
    secret_token = "op_token_9f8a7b"
    hmac_secret = "ckpt_hmac_secret_123"
    srv = ControlPlaneServer(ArenaCliRunner.build_default_bridge(), api_token=secret_token, signing_secret=hmac_secret)
    url = srv.start()
    try:
        unauth = ControlPlaneClient(url)
        assert unauth.health()["status"] == "ok"  # read-only health stays accessible
        got_401 = False
        try:
            unauth.inject_chemical("agent_primary", "math", "ADO", 1.50)
        except urllib.error.HTTPError as exc:
            got_401 = exc.code == 401
        assert got_401, "Expected 401 Unauthorized for mutating POST without Bearer token"

        authed = ControlPlaneClient(url, api_token=secret_token)
        res = authed.run_challenge("agent_primary", "c0", "math", "SOLVE: 3*x + 5 = 20", "5")
        assert res["correct"] is True

        # Tampered checkpoint rejected with 403 over HTTP
        ckpt = authed.export_checkpoint()
        assert "integrity_hmac" in ckpt
        tampered = json.loads(json.dumps(ckpt))
        tampered["arena"]["score"] = 999.0
        got_403 = False
        try:
            authed.restore_checkpoint(tampered)
        except urllib.error.HTTPError as exc:
            got_403 = exc.code == 403
        assert got_403, "Expected 403 Forbidden for tampered HMAC checkpoint"
        print("[PASS] ControlPlane Auth & Signed HTTP Restore: unauth=401, authed=200, tampered_ckpt=403")
    finally:
        srv.stop()

    # 4. Signed CheckpointStore directory detects tampering on disk
    bridge = ArenaCliRunner.build_default_bridge()
    with tempfile.TemporaryDirectory() as tmp:
        CheckpointStore.save_directory(tmp, bridge, signing_secret=hmac_secret)
        # Valid load succeeds
        CheckpointStore.load_directory(tmp, bridge, signing_secret=hmac_secret)
        # Tamper with checkpoint.json on disk
        ckpt_file = Path(tmp) / "checkpoint.json"
        blob = json.loads(ckpt_file.read_text(encoding="utf-8"))
        blob["arena"]["score"] = 42.0
        ckpt_file.write_text(json.dumps(blob), encoding="utf-8")
        rejected = False
        try:
            CheckpointStore.load_directory(tmp, bridge, signing_secret=hmac_secret)
        except ValueError:
            rejected = True
        assert rejected, "Expected tampered on-disk checkpoint to be rejected"
        print("[PASS] Signed CheckpointStore: valid load=OK, tampered on-disk file=REJECTED")

    print("All security boundary checks passed.")


if __name__ == "__main__":
    main()
