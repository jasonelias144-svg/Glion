"""Verification Suite 52: Glion v1.3.0 CLI --mode mesh-demo & Standalone Peer Node Smoke Check."""

from __future__ import annotations

import json
import urllib.request

from sim_env import HttpGlionPeerNode
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    rc = ArenaCliRunner.run_cli(["--mode", "mesh-demo"])
    assert rc == 0

    node = HttpGlionPeerNode("glion_cli_peer", "code", shared_secret="cli-secret")
    url = node.start()
    try:
        with urllib.request.urlopen(f"{url}/peer/status", timeout=5) as resp:
            status = json.loads(resp.read().decode("utf-8"))
        assert status["peer_id"] == "glion_cli_peer"
        assert status["niche"] == "code"
    finally:
        node.stop()

    print(f"[PASS] Glion v1.3.0 CLI Mesh & Peer Node: mesh_demo_rc={rc} | peer_status={status['peer_id']} ({status['niche']})")
    print("All Glion v1.3.0 CLI Mesh checks passed.")


if __name__ == "__main__":
    main()
