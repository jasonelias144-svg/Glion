"""Cumulative Block Registry for Glion v8.4.0+.

Tracks every document-derived, guild-implemented architectural Block sequentially
(`BLOCK-001`, `BLOCK-002`, ...) with exact origin document, part/chapter/line
provenance, implementing Brick number, author organism, AST compression stats,
crucible verification status, and live simulation lift so all Blocks can be
audited and evaluated together across documents and generations.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class BlockRecord:
    block_num: int
    block_id: str
    brick_name: str
    origin_document: str
    origin_part: str
    origin_chapter: int
    origin_line: int
    provenance_sha256: str
    built_in_brick: int
    author_coder: str
    target_layer: str
    entry_function: str
    ast_nodes_raw: int
    ast_nodes_mdl: int
    code_sha256: str
    crucible_passed: bool
    live_lift: float


class BlockRegistry:
    """Append-only, provenance-gated cumulative registry of Glion Blocks."""

    def __init__(self) -> None:
        self._records: List[BlockRecord] = []
        self._by_id: Dict[str, BlockRecord] = {}
        self._by_name: Dict[str, BlockRecord] = {}

    @property
    def count(self) -> int:
        return len(self._records)

    @property
    def records(self) -> Tuple[BlockRecord, ...]:
        return tuple(self._records)

    def register(
        self,
        *,
        brick_name: str,
        origin_document: str,
        origin_part: str,
        origin_chapter: int,
        origin_line: int,
        provenance_sha256: str,
        built_in_brick: int,
        author_coder: str,
        target_layer: str,
        entry_function: str,
        ast_nodes_raw: int,
        ast_nodes_mdl: int,
        code_sha256: str,
        crucible_passed: bool,
        live_lift: float,
    ) -> BlockRecord:
        if not crucible_passed:
            raise ValueError(f"REFUSE: cannot register unverified Block '{brick_name}'")
        if not provenance_sha256 or len(provenance_sha256) < 8:
            raise ValueError(f"REFUSE: missing provenance_sha256 for Block '{brick_name}'")
        if not origin_document or origin_line <= 0:
            raise ValueError(f"REFUSE: missing origin document/line anchor for Block '{brick_name}'")
        if brick_name in self._by_name:
            raise ValueError(f"REFUSE: duplicate Block name '{brick_name}'")

        next_num = len(self._records) + 1
        block_id = f"BLOCK-{next_num:03d}"
        rec = BlockRecord(
            block_num=next_num,
            block_id=block_id,
            brick_name=brick_name,
            origin_document=origin_document,
            origin_part=origin_part,
            origin_chapter=origin_chapter,
            origin_line=origin_line,
            provenance_sha256=provenance_sha256,
            built_in_brick=built_in_brick,
            author_coder=author_coder,
            target_layer=target_layer,
            entry_function=entry_function,
            ast_nodes_raw=ast_nodes_raw,
            ast_nodes_mdl=ast_nodes_mdl,
            code_sha256=code_sha256,
            crucible_passed=crucible_passed,
            live_lift=round(float(live_lift), 4),
        )
        self._records.append(rec)
        self._by_id[block_id] = rec
        self._by_name[brick_name] = rec
        return rec

    def get(self, block_id: str) -> Optional[BlockRecord]:
        return self._by_id.get(block_id)

    def by_origin(self, origin_document: str) -> Tuple[BlockRecord, ...]:
        return tuple(r for r in self._records if r.origin_document == origin_document)

    def by_brick(self, built_in_brick: int) -> Tuple[BlockRecord, ...]:
        return tuple(r for r in self._records if r.built_in_brick == built_in_brick)

    def registry_sha256(self) -> str:
        payload = [asdict(r) for r in self._records]
        return hashlib.sha256(
            json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()[:16]

    def format_evaluation_summary(self) -> str:
        lines = [
            "BLOCK_ID  | BRICK_NAME                     | ORIGIN (DOC / PART / LINE)               | BUILT_IN  | LIFT",
        ]
        for r in self._records:
            origin = f"{r.origin_document} P.{r.origin_part} L{r.origin_line}"
            lines.append(
                f"{r.block_id:<9} | {r.brick_name:<30} | {origin:<40} | Brick {r.built_in_brick:<3} | +{r.live_lift:.4f}"
            )
        return "\n".join(lines)
