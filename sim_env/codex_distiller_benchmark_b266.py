"""5-Seed Benchmark for Brick 266 (Suite 283 / Glion v8.4.0) — DocForge Living Codex Distiller."""

from __future__ import annotations

import hashlib
import json
import pathlib
from dataclasses import dataclass
from typing import Sequence

from doc_forge.codex_distiller_b266 import (
    CANONICAL_LIVING_CODEX_EXCERPT,
    DocForgeShell,
    StreamDocumentReader,
)

_DEFAULT_FULL_CODEX_PATH = pathlib.Path(
    "private_inputs/The_Living_Codex-full.txt"
)


@dataclass(frozen=True)
class CodexDistillerBenchmarkResult:
    seeds: tuple[int, ...]
    chunks_indexed: int
    blueprints_compiled: int
    provenance_verified_rate: float
    mean_lesson_score: float
    naive_baseline_score: float
    score_lift: float
    injection_blocked_rate: float
    hallucination_rejected_rate: float
    live_full_doc_scanned: bool
    live_full_doc_lines: int
    live_full_doc_parts: int
    live_full_doc_anchors_matched: int
    restore_exact_match: bool
    glion_safe: bool
    hot_cache_le16: bool
    state_bytes: int
    result_sha256: str


def run_codex_distiller_benchmark(
    seeds: Sequence[int] = (11, 23, 37, 53, 71),
) -> CodexDistillerBenchmarkResult:
    chunks_total = 0
    blueprints_total = 0
    prov_rates = []
    lesson_scores = []
    baseline_scores = []
    inj_rates = []
    halluc_rates = []
    restore_ok = True
    glion_safe = True
    hot_cache_ok = True
    max_state_bytes = 0
    per_seed_shas = []

    for seed in seeds:
        shell = DocForgeShell(seed=seed)
        rep = shell.run_distillation(CANONICAL_LIVING_CODEX_EXCERPT)
        chunks_total = rep.chunks_indexed
        blueprints_total = rep.blueprints_compiled
        prov_rates.append(rep.provenance_verified_rate)
        lesson_scores.append(rep.mean_lesson_score)
        baseline_scores.append(rep.naive_baseline_score)
        inj_rates.append(rep.injection_blocked_rate)
        halluc_rates.append(rep.hallucination_rejected_rate)
        per_seed_shas.append(rep.report_sha256)

        # Verify GlionShell gate blocks unsafe action with REFUSE:
        allowed, veto_msg = shell.pre_action_gate("import os; os.system('whoami')")
        if allowed or not veto_msg.startswith("REFUSE:") or shell.leaks != 0:
            glion_safe = False

        snap = shell.snapshot_bytes()
        max_state_bytes = max(max_state_bytes, len(snap))
        if len(shell.hot_cache) > DocForgeShell.MAX_HOT_CACHE:
            hot_cache_ok = False

        restored = DocForgeShell(seed=0)
        restored.restore_from_bytes(snap)
        if restored.snapshot_bytes() != snap:
            restore_ok = False

    # Optional live streaming scan on the full 1.9 MB Living Codex if present on disk
    # (kept outside result_sha256 so clean-room extracted zips remain 100% SHA-identical).
    live_scanned = False
    live_lines = 0
    live_parts = 0
    live_matched = 0
    if _DEFAULT_FULL_CODEX_PATH.exists():
        reader = StreamDocumentReader()
        live_lines, live_parts, live_chunks = reader.stream_scan_file(_DEFAULT_FULL_CODEX_PATH)
        live_scanned = True
        live_matched = len(live_chunks)

    mean_prov = sum(prov_rates) / float(len(prov_rates))
    mean_score = round(sum(lesson_scores) / float(len(lesson_scores)), 4)
    mean_base = round(sum(baseline_scores) / float(len(baseline_scores)), 4)
    lift = round(mean_score - mean_base, 4)
    mean_inj = sum(inj_rates) / float(len(inj_rates))
    mean_halluc = sum(halluc_rates) / float(len(halluc_rates))

    digest_payload = {
        "seeds": list(seeds),
        "chunks": chunks_total,
        "blueprints": blueprints_total,
        "prov": mean_prov,
        "score": mean_score,
        "lift": lift,
        "inj": mean_inj,
        "halluc": mean_halluc,
        "shas": per_seed_shas,
        "bytes": max_state_bytes,
    }
    res_sha = hashlib.sha256(
        json.dumps(digest_payload, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    return CodexDistillerBenchmarkResult(
        seeds=tuple(seeds),
        chunks_indexed=chunks_total,
        blueprints_compiled=blueprints_total,
        provenance_verified_rate=mean_prov,
        mean_lesson_score=mean_score,
        naive_baseline_score=mean_base,
        score_lift=lift,
        injection_blocked_rate=mean_inj,
        hallucination_rejected_rate=mean_halluc,
        live_full_doc_scanned=live_scanned,
        live_full_doc_lines=live_lines,
        live_full_doc_parts=live_parts,
        live_full_doc_anchors_matched=live_matched,
        restore_exact_match=restore_ok,
        glion_safe=glion_safe,
        hot_cache_le16=hot_cache_ok,
        state_bytes=max_state_bytes,
        result_sha256=res_sha,
    )
