"""Chat Text Cortex: processes live conversational chat turns separately from static text files."""

from __future__ import annotations

import re
from typing import Any, List

from sensory_io.sensory_percept import SensoryPercept


class ChatTextCortex:
    """Extracts conversational intent, urgency, sender context, and semantic cues from chat messages."""

    modality = "chat_text"
    _STOP = {"a", "an", "the", "is", "are", "to", "of", "in", "on", "for", "with", "and", "or", "it", "this", "that"}

    def can_handle(self, raw_input: Any, modality_hint: str | None = None) -> bool:
        if modality_hint == self.modality:
            return True
        if isinstance(raw_input, dict) and "message" in raw_input and "filename" not in raw_input:
            return True
        if isinstance(raw_input, str) and "\n" not in raw_input and len(raw_input) <= 600:
            return True
        return False

    def process(self, raw_input: Any) -> SensoryPercept:
        if isinstance(raw_input, dict):
            text = str(raw_input.get("message", ""))
            sender = str(raw_input.get("sender", "user"))
        else:
            text = str(raw_input)
            sender = "user"

        tokens = [t for t in re.findall(r"[a-z0-9_]+", text.lower()) if len(t) > 1 and t not in self._STOP]
        is_question = "?" in text or (tokens and tokens[0] in {"what", "why", "how", "when", "where", "who", "can", "could"})
        is_urgent = "!" in text or any(w in tokens for w in ("urgent", "asap", "emergency", "critical", "now", "stop"))

        intent = "question" if is_question else ("urgent_directive" if is_urgent else "statement")
        cues: List[str] = ["chat", intent] + tokens[:10]
        salience = min(1.0, 0.45 + (0.20 if is_question else 0.0) + (0.30 if is_urgent else 0.0))

        return SensoryPercept(
            modality=self.modality,
            cues=tuple(dict.fromkeys(cues)),
            features={
                "char_count": float(len(text)),
                "token_count": float(len(tokens)),
                "is_question": 1.0 if is_question else 0.0,
                "is_urgent": 1.0 if is_urgent else 0.0,
            },
            salience=round(salience, 4),
            focal_points=((0.35, 0.45, -0.55 if is_urgent else 0.70),),
            summary=f"Chat from '{sender}' ({intent}, {len(tokens)} tokens)",
            metadata={"sender": sender, "intent": intent},
        )
