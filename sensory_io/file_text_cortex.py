"""File Text Cortex: processes structured multi-line text files & documents separately from chat messages."""

from __future__ import annotations

import re
from collections import Counter
from typing import Any, List

from sensory_io.sensory_percept import SensoryPercept


class FileTextCortex:
    """Extracts document structure, headings, code/table density, and top keywords from text files."""

    modality = "file_text"
    _STOP = {"the", "and", "for", "with", "that", "this", "from", "are", "was", "were", "have", "has", "not", "but"}

    def can_handle(self, raw_input: Any, modality_hint: str | None = None) -> bool:
        if modality_hint == self.modality:
            return True
        if isinstance(raw_input, dict) and "filename" in raw_input and "content" in raw_input:
            return True
        if isinstance(raw_input, str) and ("\n" in raw_input or len(raw_input) > 600):
            return True
        return False

    def process(self, raw_input: Any) -> SensoryPercept:
        if isinstance(raw_input, dict):
            filename = str(raw_input.get("filename", "document.txt"))
            content = str(raw_input.get("content", ""))
        else:
            filename = "inline_document.txt"
            content = str(raw_input)

        lines = content.splitlines() or [""]
        headings = sum(1 for ln in lines if ln.lstrip().startswith("#"))
        code_lines = sum(1 for ln in lines if ln.lstrip().startswith(("def ", "class ", "import ", "return ")))
        tokens = [t for t in re.findall(r"[a-z0-9_]+", content.lower()) if len(t) > 2 and t not in self._STOP]
        top_terms = [w for w, _ in Counter(tokens).most_common(8)]

        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "txt"
        cues: List[str] = ["document", f"ext_{ext}"]
        if headings > 0:
            cues.append("structured_headings")
        if code_lines > 0:
            cues.append("source_code")
        cues.extend(top_terms)

        salience = min(1.0, 0.40 + min(0.30, len(lines) * 0.01) + (0.15 if headings > 0 else 0.0))
        return SensoryPercept(
            modality=self.modality,
            cues=tuple(dict.fromkeys(cues)),
            features={
                "line_count": float(len(lines)),
                "word_count": float(len(tokens)),
                "heading_count": float(headings),
                "code_line_count": float(code_lines),
            },
            salience=round(salience, 4),
            focal_points=((0.65, 0.40, 0.75),),
            summary=f"File '{filename}': {len(lines)} lines, {len(tokens)} words, {headings} headings",
            metadata={"filename": filename, "extension": ext},
        )
