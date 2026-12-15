"""Pure-stdlib security boundary guard for Order-1 HTTP sockets, ControlPlane auth, and HMAC-signed checkpoints."""

from __future__ import annotations

import hashlib
import hmac
import json
import math
from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple
from urllib.parse import urlparse

from fractal_chem.order1_interface import ModelOutput


@dataclass(frozen=True)
class SocketSecurityPolicy:
    """Configurable trust-boundary policy for external Order-1 HTTP sockets."""

    allowed_schemes: Tuple[str, ...] = ("http", "https")
    allowed_hosts: Optional[Tuple[str, ...]] = None
    max_payload_chars: int = 8192


class SocketSecurityGuard:
    """Enforces URL/SSRF validation, output sanitization, Bearer auth, and HMAC-SHA256 checkpoint integrity."""

    def __init__(self, policy: SocketSecurityPolicy | None = None) -> None:
        self.policy = policy or SocketSecurityPolicy()

    def validate_endpoint_url(self, url: str) -> str:
        """Reject non-HTTP(S) schemes and optional disallowed hosts (prevents file:// and SSRF pivots)."""
        parsed = urlparse(url)
        if parsed.scheme.lower() not in self.policy.allowed_schemes:
            raise ValueError(f"Disallowed endpoint URL scheme: {parsed.scheme!r}")
        if not parsed.hostname:
            raise ValueError(f"Endpoint URL missing hostname: {url!r}")
        if self.policy.allowed_hosts is not None:
            host = parsed.hostname.lower()
            allowed = {h.lower() for h in self.policy.allowed_hosts}
            if host not in allowed:
                raise ValueError(f"Endpoint host {host!r} not in allowed_hosts policy")
        return url

    def sanitize_output(self, output: ModelOutput) -> ModelOutput:
        """Bound untrusted model payload length, strip control chars, and clamp confidence to [0, 1]."""
        raw = output.payload if isinstance(output.payload, str) else str(output.payload)
        cleaned = "".join(ch for ch in raw if ch in ("\n", "\t") or ord(ch) >= 32)
        truncated = len(cleaned) > self.policy.max_payload_chars
        if truncated:
            cleaned = cleaned[: self.policy.max_payload_chars]

        conf = output.confidence
        if not isinstance(conf, (int, float)) or math.isnan(conf) or math.isinf(conf):
            safe_conf = 0.0
        else:
            safe_conf = min(1.0, max(0.0, float(conf)))

        meta = dict(output.metadata)
        if truncated:
            meta["payload_truncated"] = True

        return ModelOutput(
            payload=cleaned,
            confidence=safe_conf,
            latency_ms=max(0.0, float(output.latency_ms)),
            metadata=meta,
        )

    @staticmethod
    def verify_bearer_token(auth_header: Optional[str], expected_token: str) -> bool:
        """Constant-time verification of an HTTP 'Authorization: Bearer <token>' header."""
        if not auth_header or not auth_header.startswith("Bearer "):
            return False
        provided = auth_header[len("Bearer ") :].strip()
        return hmac.compare_digest(provided, expected_token)

    @staticmethod
    def compute_hmac(payload: Dict[str, Any], secret: str) -> str:
        """Compute canonical HMAC-SHA256 hex digest over a JSON-serializable dict (excluding integrity_hmac)."""
        clean = {k: v for k, v in payload.items() if k != "integrity_hmac"}
        canonical = json.dumps(clean, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hmac.new(secret.encode("utf-8"), canonical, hashlib.sha256).hexdigest()

    @classmethod
    def sign_checkpoint(cls, payload: Dict[str, Any], secret: str) -> Dict[str, Any]:
        """Return a shallow copy of payload stamped with its HMAC-SHA256 integrity seal."""
        signed = dict(payload)
        signed["integrity_hmac"] = cls.compute_hmac(signed, secret)
        return signed

    @classmethod
    def verify_checkpoint(cls, payload: Dict[str, Any], secret: str) -> bool:
        """Constant-time verification of a checkpoint's HMAC-SHA256 seal."""
        provided = payload.get("integrity_hmac")
        if not isinstance(provided, str) or not provided:
            return False
        expected = cls.compute_hmac(payload, secret)
        return hmac.compare_digest(provided, expected)
