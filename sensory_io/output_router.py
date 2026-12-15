"""Output Router: symmetric motor/output modules translating deliberated intents into modality-specific packets."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from inner_theater.pre_action_gate import DeliberationCertificate


@dataclass(frozen=True)
class OutputPacket:
    """Typed exterior output emitted by a Glion output modality."""

    channel: str  # chat_reply | file_artifact | numeric_signal | visual_frame | audio_cue | generic_payload
    payload: Any
    formatted_preview: str
    verified_deliberated: bool
    metadata: Dict[str, Any] = field(default_factory=dict)


class OutputRouter:
    """Formats Glion's exterior decisions into clean modality-specific output packets.

    When `require_certificate=True`, enforces that every exterior output is backed
    by a PreActionGate DeliberationCertificate (interior before exterior).
    """

    def __init__(self, require_certificate: bool = True) -> None:
        self.require_certificate = require_certificate
        self._emitted: List[OutputPacket] = []

    @property
    def emitted_packets(self) -> List[OutputPacket]:
        return list(self._emitted)

    def emit(
        self,
        channel: str,
        content: Any,
        certificate: Optional[DeliberationCertificate] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> OutputPacket:
        """Format and emit an exterior output packet on the requested modality channel."""
        if self.require_certificate and certificate is None:
            raise PermissionError(
                f"Blocked un-deliberated output on channel '{channel}': "
                "DeliberationCertificate required before exterior output."
            )

        meta = dict(metadata) if metadata else {}
        if channel == "chat_reply":
            payload = str(content)
            preview = payload[:120]
        elif channel == "file_artifact":
            if isinstance(content, dict) and "filename" in content and "content" in content:
                payload = {"filename": str(content["filename"]), "content": str(content["content"])}
            else:
                payload = {"filename": meta.get("filename", "glion_output.txt"), "content": str(content)}
            preview = f"file:{payload['filename']} ({len(payload['content'])} chars)"
        elif channel == "numeric_signal":
            payload = [float(x) for x in content] if isinstance(content, (list, tuple)) else [float(content)]
            preview = f"numeric:{payload[:5]}"
        elif channel == "visual_frame":
            payload = str(content)
            preview = payload.splitlines()[0] if payload else "empty_frame"
        elif channel == "audio_cue":
            payload = (
                dict(content)
                if isinstance(content, dict)
                else {"freq_hz": 440.0, "duration_ms": 200, "label": str(content)}
            )
            preview = f"audio:{payload.get('freq_hz', 440)}Hz/{payload.get('duration_ms', 200)}ms"
        else:
            channel = "generic_payload"
            payload = content
            preview = json.dumps(content, default=str)[:120]

        pkt = OutputPacket(
            channel=channel,
            payload=payload,
            formatted_preview=preview,
            verified_deliberated=certificate is not None,
            metadata=meta,
        )
        self._emitted.append(pkt)
        return pkt
