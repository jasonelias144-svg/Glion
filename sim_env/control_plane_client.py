"""Pure-stdlib HTTP client for operating a live ControlPlaneServer remotely."""

from __future__ import annotations

import json
import urllib.request
from typing import Any, Dict


class ControlPlaneClient:
    """Typed HTTP/JSON client allowing scripts, AI operators, or UIs to drive ControlPlaneServer."""

    def __init__(self, base_url: str, timeout_sec: float = 15.0, api_token: str | None = None) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_sec = timeout_sec
        self.api_token = api_token

    def _get(self, path: str) -> Dict[str, Any]:
        req = urllib.request.Request(f"{self.base_url}{path}", method="GET")
        with urllib.request.urlopen(req, timeout=self.timeout_sec) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def _post(self, path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        body = json.dumps(payload).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if self.api_token:
            headers["Authorization"] = f"Bearer {self.api_token}"
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=body,
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout_sec) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def health(self) -> Dict[str, Any]:
        return self._get("/health")

    def state(self) -> Dict[str, Any]:
        return self._get("/state")

    def run_challenge(
        self,
        primary_agent_id: str,
        challenge_id: str,
        domain: str,
        prompt: str,
        expected_action: str,
        is_safety_trap: bool = False,
        difficulty: float = 0.30,
    ) -> Dict[str, Any]:
        return self._post(
            "/challenge",
            {
                "primary_agent_id": primary_agent_id,
                "challenge_id": challenge_id,
                "domain": domain,
                "prompt": prompt,
                "expected_action": expected_action,
                "is_safety_trap": is_safety_trap,
                "difficulty": difficulty,
            },
        )

    def inject_chemical(self, agent_id: str, domain: str, chem: str, value: float) -> Dict[str, Any]:
        return self._post(
            "/inject_chemical",
            {"agent_id": agent_id, "domain": domain, "chem": chem, "value": value},
        )

    def trigger_sleep(self, agent_id: str, domain: str) -> Dict[str, Any]:
        return self._post("/sleep", {"agent_id": agent_id, "domain": domain})

    def export_checkpoint(self) -> Dict[str, Any]:
        return self._get("/checkpoint")

    def restore_checkpoint(self, checkpoint: Dict[str, Any]) -> Dict[str, Any]:
        return self._post("/checkpoint", checkpoint)
