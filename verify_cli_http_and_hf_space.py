"""Verification Suite 24: CLI live Ollama/vLLM HTTP mode, transcript recording, and HF Space app.py boot."""

from __future__ import annotations

import json
import tempfile
import urllib.request
from pathlib import Path

import app as hf_app
from sim_env import MockHttpModelServer
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    srv_mock = MockHttpModelServer("cli_node")
    url_mock = srv_mock.start()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            transcript_path = Path(tmp) / "live_transcript.json"
            rc = ArenaCliRunner.run_cli(
                [
                    "--mode",
                    "demo",
                    "--ollama-url",
                    url_mock,
                    "--ollama-model",
                    "qwen3:4b",
                    "--vllm-url",
                    f"{url_mock}/v1",
                    "--vllm-model",
                    "xl-70b",
                    "--record-transcript",
                    str(transcript_path),
                ]
            )
            assert rc == 0
            assert transcript_path.exists()
            recorded = json.loads(transcript_path.read_text(encoding="utf-8"))
            total_calls = len(recorded.get("slm_slot", [])) + len(recorded.get("frontier_slot", []))
            assert total_calls > 0 and len(srv_mock.requests_log) > 0
            print(
                f"[PASS] CLI Live HTTP + Transcript Tap: http_requests={len(srv_mock.requests_log)}, "
                f"recorded_entries={total_calls}"
            )
    finally:
        srv_mock.stop()

    # Verify HF Space app.py boots ControlPlaneServer & serves HTML dashboard cleanly
    space_srv = hf_app.create_server(host="127.0.0.1", port=0)
    space_url = space_srv.start()
    try:
        with urllib.request.urlopen(f"{space_url}/", timeout=10.0) as resp:
            assert resp.status == 200 and "text/html" in resp.headers.get("Content-Type", "")
        print(f"[PASS] HF Space app.py Boot: dashboard served at {space_url}/ (200 OK)")
    finally:
        space_srv.stop()

    assert Path("Dockerfile").exists() and "EXPOSE 7860" in Path("Dockerfile").read_text(encoding="utf-8")
    print("[PASS] HF Docker Space Manifest: Dockerfile verified (EXPOSE 7860)")
    print("All CLI live HTTP and HF Space deployment checks passed.")


if __name__ == "__main__":
    main()
