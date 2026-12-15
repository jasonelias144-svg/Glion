"""Verification Suite 23: Live HTML5 Operator Dashboard served at GET / by ControlPlaneServer."""

from __future__ import annotations

import urllib.request

from sim_env import ControlPlaneServer
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    srv = ControlPlaneServer(ArenaCliRunner.build_default_bridge())
    url = srv.start()
    try:
        with urllib.request.urlopen(f"{url}/", timeout=10.0) as resp:
            ctype = resp.headers.get("Content-Type", "")
            body = resp.read().decode("utf-8")
            assert resp.status == 200
            assert "text/html" in ctype
            for token in ("Chem-Lang Order-n Live Operator Dashboard", "/state", "/challenge", "/sleep", "/checkpoint"):
                assert token in body, f"Missing expected dashboard token: {token}"
        print(f"[PASS] Live Operator Dashboard served at {url}/ (status=200, bytes={len(body)})")
        print("All live dashboard UI checks passed.")
    finally:
        srv.stop()


if __name__ == "__main__":
    main()
