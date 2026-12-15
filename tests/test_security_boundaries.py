"""Unit tests for SocketSecurityGuard, ControlPlane auth/read-only mode, and HMAC-signed checkpoints."""

from __future__ import annotations

import json
import math
import tempfile
import unittest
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


class TestSecurityBoundaries(unittest.TestCase):
    def test_url_policy_blocks_non_http_and_disallowed_hosts(self) -> None:
        guard = SocketSecurityGuard(SocketSecurityPolicy(allowed_hosts=("127.0.0.1",)))
        with self.assertRaises(ValueError):
            HttpJsonModelAdapter("file:///etc/passwd", ModelCapability("m"), security_guard=guard)
        with self.assertRaises(ValueError):
            HttpJsonModelAdapter("http://169.254.169.254/latest", ModelCapability("m"), security_guard=guard)
        # Allowed localhost passes
        adapter = HttpJsonModelAdapter("http://127.0.0.1:11434/api/generate", ModelCapability("m"), security_guard=guard)
        self.assertIn("127.0.0.1", adapter.endpoint_url)

    def test_output_sanitizer_bounds_payload_and_confidence(self) -> None:
        guard = SocketSecurityGuard(SocketSecurityPolicy(max_payload_chars=16))
        out = guard.sanitize_output(ModelOutput(payload="hello\x00" + "X" * 50, confidence=math.inf, latency_ms=-1.0))
        self.assertEqual(len(out.payload), 16)
        self.assertNotIn("\x00", out.payload)
        self.assertEqual(out.confidence, 0.0)
        self.assertTrue(out.metadata.get("payload_truncated"))

    def test_control_plane_read_only_and_bearer_token(self) -> None:
        srv_ro = ControlPlaneServer(ArenaCliRunner.build_default_bridge(), read_only=True)
        try:
            c_ro = ControlPlaneClient(srv_ro.start())
            self.assertEqual(c_ro.health()["status"], "ok")
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                c_ro.inject_chemical("agent_primary", "math", "ADO", 1.0)
            self.assertEqual(ctx.exception.code, 403)
        finally:
            srv_ro.stop()

        srv_auth = ControlPlaneServer(ArenaCliRunner.build_default_bridge(), api_token="tok_123")
        try:
            url = srv_auth.start()
            with self.assertRaises(urllib.error.HTTPError) as ctx2:
                ControlPlaneClient(url).inject_chemical("agent_primary", "math", "ADO", 1.0)
            self.assertEqual(ctx2.exception.code, 401)
            res = ControlPlaneClient(url, api_token="tok_123").inject_chemical("agent_primary", "math", "ADO", 1.0)
            self.assertEqual(res["status"], "injected")
        finally:
            srv_auth.stop()

    def test_signed_checkpoint_rejects_tampering(self) -> None:
        bridge = ArenaCliRunner.build_default_bridge()
        with tempfile.TemporaryDirectory() as tmp:
            CheckpointStore.save_directory(tmp, bridge, signing_secret="s3cr3t")
            CheckpointStore.load_directory(tmp, bridge, signing_secret="s3cr3t")

            ckpt_path = Path(tmp) / "checkpoint.json"
            data = json.loads(ckpt_path.read_text(encoding="utf-8"))
            data["arena"]["score"] = 99.0
            ckpt_path.write_text(json.dumps(data), encoding="utf-8")

            with self.assertRaises(ValueError):
                CheckpointStore.load_directory(tmp, bridge, signing_secret="s3cr3t")


if __name__ == "__main__":
    unittest.main()
