"""Unit tests for CLI live HTTP endpoint flags, transcript recording, and HF Space app.py."""

from __future__ import annotations

import json
import tempfile
import unittest
import urllib.request
from pathlib import Path

import app as hf_app
from sim_env import MockHttpModelServer
from sim_env.cli_runner import ArenaCliRunner


class TestCliHttpAndHfSpace(unittest.TestCase):
    def test_cli_demo_with_live_http_endpoints_and_transcript(self) -> None:
        srv = MockHttpModelServer("unit_node")
        url = srv.start()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                tpath = Path(tmp) / "t.json"
                rc = ArenaCliRunner.run_cli(
                    [
                        "--mode",
                        "demo",
                        "--ollama-url",
                        url,
                        "--vllm-url",
                        f"{url}/v1",
                        "--record-transcript",
                        str(tpath),
                    ]
                )
                self.assertEqual(rc, 0)
                data = json.loads(tpath.read_text(encoding="utf-8"))
                self.assertGreater(len(data["slm_slot"]) + len(data["frontier_slot"]), 0)
                self.assertGreater(len(srv.requests_log), 0)
        finally:
            srv.stop()

    def test_hf_space_app_create_server(self) -> None:
        srv = hf_app.create_server(host="127.0.0.1", port=0)
        url = srv.start()
        try:
            with urllib.request.urlopen(f"{url}/health", timeout=10.0) as resp:
                self.assertEqual(resp.status, 200)
                body = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(body["status"], "ok")
        finally:
            srv.stop()


if __name__ == "__main__":
    unittest.main()
